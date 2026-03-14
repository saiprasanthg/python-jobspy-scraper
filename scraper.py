from __future__ import annotations

import csv
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

from jobspy import scrape_jobs as jobspy_scrape_jobs
import pandas as pd


BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "outputs"
DEFAULT_SITES = ["indeed", "linkedin", "zip_recruiter", "google"]


@dataclass(slots=True)
class JobSearchParams:
    search_term: str = "software engineer"
    location: str = "Hyderabad, Telangana, India"
    google_search_term: str = ""
    results_wanted: int = 20
    hours_old: int = 72
    country_indeed: str = "INDIA"
    sites: list[str] = field(default_factory=lambda: DEFAULT_SITES.copy())
    linkedin_fetch_description: bool = True


@dataclass(slots=True)
class JobSearchResult:
    jobs_found: int
    columns: list[str]
    records: list[dict[str, Any]]
    output_path: Path
    generated_at: str
    frame: Any
    filter_note: str | None = None


def build_google_search_term(search_term: str, location: str, hours_old: int) -> str:
    freshness = "since yesterday" if hours_old <= 24 else f"last {hours_old} hours"
    return f"{search_term} jobs near {location} {freshness}"


def default_output_path() -> Path:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now(UTC).strftime("%Y%m%d-%H%M%S-%f")
    return OUTPUT_DIR / f"jobs-{timestamp}.csv"


def normalize_value(value: Any) -> Any:
    if value is None:
        return None
    if isinstance(value, (str, int, float, bool)):
        return value
    if hasattr(value, "isoformat"):
        return value.isoformat()
    return str(value)


def serialize_records(frame: Any) -> list[dict[str, Any]]:
    cleaned_frame = frame.astype(object).where(frame.notna(), None)
    records: list[dict[str, Any]] = []
    for row in cleaned_frame.to_dict(orient="records"):
        records.append({key: normalize_value(value) for key, value in row.items()})
    return records


def apply_recency_filter(frame: Any, hours_old: int) -> tuple[Any, str | None]:
    if "date_posted" not in frame.columns:
        return frame, None

    dates = pd.to_datetime(frame["date_posted"], errors="coerce")
    if dates.notna().sum() == 0:
        return frame, (
            "JobSpy returned no parseable posting dates, so recency remains source-reported."
        )

    now = datetime.now()
    cutoff = now - timedelta(hours=hours_old)

    # Most JobSpy sources expose only a calendar date, not an exact posting timestamp.
    # We keep rows from the cutoff date forward and also keep rows where the source gave no date.
    keep_mask = dates.isna() | (dates.dt.date >= cutoff.date())
    filtered = frame.loc[keep_mask].reset_index(drop=True)

    dropped = len(frame) - len(filtered)
    if dropped <= 0:
        return filtered, None

    note = (
        f"Filtered out {dropped} job(s) older than the requested window based on source "
        "posting dates. Exact hour-level filtering is approximate when a source returns only "
        "a calendar date."
    )
    return filtered, note


def scrape_and_export(
    params: JobSearchParams,
    output_path: Path | None = None,
) -> JobSearchResult:
    sites = [site.strip() for site in params.sites if site.strip()] or DEFAULT_SITES.copy()
    google_search_term = params.google_search_term.strip() or build_google_search_term(
        params.search_term.strip(),
        params.location.strip(),
        params.hours_old,
    )

    jobs = jobspy_scrape_jobs(
        site_name=sites,
        search_term=params.search_term.strip(),
        google_search_term=google_search_term,
        location=params.location.strip(),
        results_wanted=params.results_wanted,
        hours_old=params.hours_old,
        country_indeed=params.country_indeed.strip(),
        linkedin_fetch_description=params.linkedin_fetch_description,
    )
    jobs, filter_note = apply_recency_filter(jobs, params.hours_old)

    target_path = output_path or default_output_path()
    target_path.parent.mkdir(parents=True, exist_ok=True)
    jobs.to_csv(
        target_path,
        quoting=csv.QUOTE_NONNUMERIC,
        escapechar="\\",
        index=False,
    )

    return JobSearchResult(
        jobs_found=len(jobs),
        columns=[str(column) for column in jobs.columns.tolist()],
        records=serialize_records(jobs),
        output_path=target_path.resolve(),
        generated_at=datetime.now(UTC).isoformat(),
        frame=jobs,
        filter_note=filter_note,
    )
