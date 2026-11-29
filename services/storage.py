import json
import os
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from threading import RLock
from typing import TypedDict

import gspread
import requests
from crewai.tools import BaseTool, tool
from google.auth.exceptions import GoogleAuthError, RefreshError

from config import ANSWERS_FILE, google_sheets_settings

SHEET_HEADERS = [
    "Enquiry ID",
    "Timestamp",
    "User Query",
    "Policy Answer",
    "Web Answer",
    "Policy Status",
    "Web Status",
]
SHEET_CELL_LIMIT = 45_000
_SAVE_LOCK = RLock()


class EnquiryRecord(TypedDict):
    enquiry_id: str
    timestamp: str
    user_query: str
    policy_answer: str
    web_answer: str
    policy_status: str
    web_status: str


@dataclass
class SaveOutcome:
    enquiry_id: str | None
    local_status: str
    sheets_status: str
    details: list[str]

    def summary(self) -> str:
        enquiry_id = self.enquiry_id or "not generated"
        detail_text = " ".join(self.details)
        return (
            f"Enquiry ID: {enquiry_id}. "
            f"Local record: {self.local_status}. "
            f"Google Sheets: {self.sheets_status}. "
            f"{detail_text}"
        ).strip()


def _next_enquiry_id(path: Path, timestamp: datetime) -> str:
    prefix = f"CLM-{timestamp:%Y%m%d}-"
    highest_number = 0

    if path.exists():
        with path.open("r", encoding="utf-8") as records_file:
            for line_number, line in enumerate(records_file, start=1):
                if not line.strip():
                    continue
                try:
                    saved_record = json.loads(line)
                except json.JSONDecodeError as exc:
                    raise ValueError(
                        f"{path.name} contains invalid JSON on line {line_number}."
                    ) from exc
                if not isinstance(saved_record, dict):
                    raise ValueError(
                        f"{path.name} line {line_number} is not a JSON object."
                    )

                saved_id = saved_record.get("enquiry_id", "")
                if isinstance(saved_id, str) and saved_id.startswith(prefix):
                    sequence = saved_id.removeprefix(prefix)
                    if sequence.isdigit():
                        highest_number = max(highest_number, int(sequence))

    return f"{prefix}{highest_number + 1:03d}"


def build_record(
    user_query: str,
    policy_answer: str,
    web_answer: str,
    policy_status: str,
    web_status: str,
    answers_file: Path = ANSWERS_FILE,
    timestamp: datetime | None = None,
) -> EnquiryRecord:
    created_at = timestamp or datetime.now().astimezone()
    with _SAVE_LOCK:
        enquiry_id = _next_enquiry_id(answers_file, created_at)

    return {
        "enquiry_id": enquiry_id,
        "timestamp": created_at.isoformat(),
        "user_query": user_query,
        "policy_answer": policy_answer,
        "web_answer": web_answer,
        "policy_status": policy_status,
        "web_status": web_status,
    }


def _verify_local_record(path: Path, record: EnquiryRecord) -> None:
    with path.open("r", encoding="utf-8") as records_file:
        for line_number, line in enumerate(records_file, start=1):
            if not line.strip():
                continue
            try:
                saved_record = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(
                    f"{path.name} contains invalid JSON on line {line_number}."
                ) from exc
            if saved_record.get("enquiry_id") == record["enquiry_id"]:
                if saved_record != record:
                    raise ValueError("The local record did not match the saved data.")
                return

    raise ValueError("The local record could not be verified after writing.")


def _save_local_record(
    record: EnquiryRecord,
    path: Path,
) -> tuple[str, str | None]:
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as records_file:
            records_file.write(
                json.dumps(record, ensure_ascii=False, separators=(",", ":")) + "\n"
            )
            records_file.flush()
            os.fsync(records_file.fileno())
        _verify_local_record(path, record)
    except (OSError, ValueError) as exc:
        return "failed", f"Local save failed: {exc}"

    return "saved", None


def _sheet_values(record: EnquiryRecord) -> list[str]:
    return [
        record["enquiry_id"],
        record["timestamp"],
        record["user_query"][:SHEET_CELL_LIMIT],
        record["policy_answer"][:SHEET_CELL_LIMIT],
        record["web_answer"][:SHEET_CELL_LIMIT],
        record["policy_status"],
        record["web_status"],
    ]


def _save_google_sheet(
    record: EnquiryRecord,
) -> tuple[str, str | None]:
    settings = google_sheets_settings()
    credentials_exist = settings.credentials.is_file()
    if not settings.spreadsheet_id and not credentials_exist:
        return "not_configured", "Google Sheets is not configured."
    if not settings.spreadsheet_id:
        return "failed", "GOOGLE_SHEET_ID is missing."
    if not credentials_exist:
        return "failed", (
            "Credentials file not found. Check GOOGLE_SERVICE_ACCOUNT_FILE in .env."
        )

    expected_row = _sheet_values(record)
    missing_fields = [
        header for header, value in zip(SHEET_HEADERS, expected_row) if not value.strip()
    ]
    if missing_fields:
        return "failed", (
            f"Google Sheets row has blank fields: {', '.join(missing_fields)}."
        )

    try:
        client = gspread.service_account(filename=str(settings.credentials))
        spreadsheet = client.open_by_key(settings.spreadsheet_id)
        try:
            worksheet = spreadsheet.worksheet(settings.worksheet)
        except gspread.exceptions.WorksheetNotFound:
            worksheet = spreadsheet.add_worksheet(
                title=settings.worksheet,
                rows=100,
                cols=len(SHEET_HEADERS),
            )

        if not worksheet.row_values(1):
            worksheet.append_row(SHEET_HEADERS, value_input_option="RAW")

        enquiry_id = record["enquiry_id"]
        cell = worksheet.find(enquiry_id, in_column=1)
        if cell is None:
            worksheet.append_row(expected_row, value_input_option="RAW")
            cell = worksheet.find(enquiry_id, in_column=1)
        if cell is None:
            raise RuntimeError("The enquiry ID could not be found after writing.")

        saved_row = worksheet.row_values(cell.row)[:len(expected_row)]
        if saved_row != expected_row:
            raise RuntimeError(
                "The Google Sheets row did not match the complete enquiry record."
            )
    except (
        GoogleAuthError,
        gspread.exceptions.GSpreadException,
        requests.RequestException,
        OSError,
        RuntimeError,
        ValueError,
    ) as exc:
        if isinstance(exc, RefreshError):
            details = next((arg for arg in exc.args if isinstance(arg, dict)), {})
            description = details.get("error_description", "")
            if details.get("error") == "invalid_grant" and "account not found" in description.lower():
                return "failed", (
                    "Google could not find the service account. Check that "
                    "GOOGLE_SERVICE_ACCOUNT_FILE in .env points to an active service account key."
                )

        api_error = exc.__cause__ if isinstance(exc, PermissionError) else exc
        if isinstance(api_error, gspread.exceptions.APIError) and api_error.code == 403:
            details = api_error.error.get("details") or []
            if any(detail.get("reason") == "SERVICE_DISABLED" for detail in details):
                return "failed", (
                    "Google Sheets API is disabled. Enable it in the Google Cloud "
                    "project listed as project_id in the service account JSON."
                )
            return "failed", (
                "Google denied access to the spreadsheet. Confirm the sheet ID and "
                "share the spreadsheet with the service account as Editor."
            )

        message = str(exc).strip() or type(exc).__name__
        return "failed", f"Google Sheets save failed: {message}"

    return "saved", None


@dataclass
class SaveAnswersContext:
    user_query: str
    policy_answer: str
    web_answer: str
    policy_status: str
    web_status: str
    answers_file: Path = ANSWERS_FILE
    outcome: SaveOutcome | None = None

    def save(self) -> SaveOutcome:
        with _SAVE_LOCK:
            if self.outcome is not None:
                return self.outcome

            try:
                record = build_record(
                    user_query=self.user_query,
                    policy_answer=self.policy_answer,
                    web_answer=self.web_answer,
                    policy_status=self.policy_status,
                    web_status=self.web_status,
                    answers_file=self.answers_file,
                )
            except (OSError, ValueError) as exc:
                self.outcome = SaveOutcome(
                    enquiry_id=None,
                    local_status="failed",
                    sheets_status="failed",
                    details=[f"Could not prepare the record: {exc}"],
                )
                return self.outcome

            local_status, local_detail = _save_local_record(
                record,
                self.answers_file,
            )
            sheets_status, sheets_detail = _save_google_sheet(record)
            self.outcome = SaveOutcome(
                enquiry_id=record["enquiry_id"],
                local_status=local_status,
                sheets_status=sheets_status,
                details=[
                    detail
                    for detail in (local_detail, sheets_detail)
                    if detail is not None
                ],
            )
            return self.outcome


def create_save_answers_tool(save: Callable[[], SaveOutcome]) -> BaseTool:
    """Expose the save routine as a CrewAI tool with no model-supplied arguments."""

    @tool("save_answers")
    def save_answers() -> str:
        """Save the enquiry and the exact captured Agent 1 and Agent 2 outputs."""
        return save().summary()

    return save_answers
