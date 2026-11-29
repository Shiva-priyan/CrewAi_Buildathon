import re
from urllib.parse import urlparse

import requests
from crewai.tools import tool

from config import ALLOWED_DOMAINS, SERPER_API_KEY

PUBLIC_TOPICS = (
    "health insurance reimbursement claim documents India",
    "health insurance cashless claim procedure India",
    "health insurance waiting period rules India",
    "health insurance exclusions and coverage India",
    "health insurance claim grievance India",
)

MAX_PUBLIC_PHRASE_LENGTH = 150

_EMAIL_PATTERN = re.compile(
    r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b",
    re.IGNORECASE,
)
_PAN_PATTERN = re.compile(r"\b[A-Z]{5}\d{4}[A-Z]\b", re.IGNORECASE)
_PHONE_PATTERN = re.compile(
    r"(?<!\d)(?:\+?91[\s().-]*)?[6-9](?:[\s().-]*\d){9}(?!\d)"
)
_LONG_NUMBER_PATTERN = re.compile(r"(?<!\d)\d{5,}(?!\d)")


def sanitize_public_phrase(public_phrase: str) -> str:
    phrase = _EMAIL_PATTERN.sub(" ", public_phrase)
    phrase = _PAN_PATTERN.sub(" ", phrase)
    phrase = _PHONE_PATTERN.sub(" ", phrase)
    phrase = _LONG_NUMBER_PATTERN.sub(" ", phrase)
    phrase = re.sub(r"\s+", " ", phrase).strip()

    if not phrase:
        raise ValueError("No safe public search terms remain after removing identifiers.")

    if len(phrase) > MAX_PUBLIC_PHRASE_LENGTH:
        shortened = phrase[:MAX_PUBLIC_PHRASE_LENGTH]
        phrase = shortened.rsplit(" ", 1)[0].strip() or shortened.strip()

    return phrase


def host_allowed(url: str) -> bool:
    parsed_url = urlparse(url)
    host = (parsed_url.hostname or "").lower().rstrip(".")
    if parsed_url.scheme not in {"http", "https"} or not host:
        return False

    return any(
        host == domain.lower().rstrip(".")
        or host.endswith("." + domain.lower().rstrip("."))
        for domain in ALLOWED_DOMAINS
    )


def serper_search(public_phrase: str) -> list[dict[str, str]]:
    if not SERPER_API_KEY:
        raise RuntimeError("SERPER_API_KEY is not configured.")

    safe_phrase = sanitize_public_phrase(public_phrase)
    results: list[dict[str, str]] = []
    seen_urls: set[str] = set()

    for domain in ALLOWED_DOMAINS:
        response = requests.post(
            "https://google.serper.dev/search",
            headers={
                "X-API-KEY": SERPER_API_KEY,
                "Content-Type": "application/json",
            },
            json={
                "q": f"{safe_phrase} site:{domain}",
                "gl": "in",
                "hl": "en",
                "num": 5,
            },
            timeout=30,
        )
        response.raise_for_status()

        for item in response.json().get("organic", [])[:5]:
            link = item.get("link", "")
            if not isinstance(link, str) or not host_allowed(link):
                continue

            parsed_link = urlparse(link)
            canonical_url = parsed_link._replace(fragment="").geturl().rstrip("/")
            if canonical_url in seen_urls:
                continue
            seen_urls.add(canonical_url)

            results.append(
                {
                    "title": str(item.get("title") or ""),
                    "url": link,
                    "snippet": str(item.get("snippet") or ""),
                }
            )

    return results


@tool("search_web")
def search_web(public_phrase: str) -> str:
    """Search approved official Indian health-insurance sources."""
    try:
        results = serper_search(public_phrase)
    except ValueError as exc:
        return f"WEB_SEARCH_NOT_RUN: {exc}"
    except RuntimeError as exc:
        return f"WEB_SEARCH_UNAVAILABLE: {exc}"
    except requests.RequestException as exc:
        return (
            "WEB_SEARCH_UNAVAILABLE: Serper request failed "
            f"({type(exc).__name__})."
        )

    if not results:
        return "No official search results were found for the public search phrase."

    return "\n\n".join(
        f"Title: {result['title']}\n"
        f"URL: {result['url']}\n"
        f"Snippet: {result['snippet']}"
        for result in results
    )
