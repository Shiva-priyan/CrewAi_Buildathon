import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import dotenv_values

BASE_DIR = Path(__file__).resolve().parent
ENV_FILE = BASE_DIR / ".env"
GOOGLE_SHEETS_ENV_KEYS = {
    "GOOGLE_SHEET_ID", "GOOGLE_WORKSHEET", "GOOGLE_SERVICE_ACCOUNT_FILE"
}

for name, value in dotenv_values(ENV_FILE).items():
    if name not in GOOGLE_SHEETS_ENV_KEYS and value is not None:
        os.environ.setdefault(name, value)

KNOWLEDGE_DIR = BASE_DIR / "knowledge_base"
ASSETS_DIR = BASE_DIR / "assets"
ANSWERS_FILE = BASE_DIR / "answers.txt"

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
SERPER_API_KEY = os.getenv("SERPER_API_KEY")

MODEL = os.getenv(
    "MODEL", "openai/gpt-4o-mini"
)

EMBEDDING_MODEL = os.getenv(
    "EMBEDDING_MODEL", "text-embedding-3-small"
)

@dataclass(frozen=True)
class GoogleSheetsSettings:
    spreadsheet_id: str
    worksheet: str
    credentials: Path


def google_sheets_settings() -> GoogleSheetsSettings:
    local = dotenv_values(ENV_FILE)

    def setting(name: str, default: str = "") -> str:
        return os.environ.get(name, local.get(name) or "").strip() or default

    return GoogleSheetsSettings(
        spreadsheet_id=setting("GOOGLE_SHEET_ID"),
        worksheet=setting("GOOGLE_WORKSHEET", "Claim_Enquiry_Register"),
        credentials=BASE_DIR / Path(
            setting("GOOGLE_SERVICE_ACCOUNT_FILE", "service-account.json")
        ).expanduser(),
    )


MIN_SCORE = float(os.getenv("MIN_SCORE", "0.20"))
TOP_K = int(os.getenv("TOP_K", "6"))

ALLOWED_DOMAINS = [
    domain.strip().lower()
    for domain in os.getenv(
        "ALLOWED_SEARCH_DOMAINS",
        "irdai.gov.in,cioins.co.in"
    ).split(",")
    if domain.strip()
]
