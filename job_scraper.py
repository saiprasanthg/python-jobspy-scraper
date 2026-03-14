import argparse
import sys
from pathlib import Path

from scraper import DEFAULT_SITES, JobSearchParams, scrape_and_export


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Scrape job listings with python-jobspy and export them to CSV."
    )
    parser.add_argument(
        "--search-term",
        default="software engineer",
        help="Role or keywords to search for.",
    )
    parser.add_argument(
        "--location",
        default="Hyderabad, Telangana, India",
        help="Human-readable location passed to supported sites.",
    )
    parser.add_argument(
        "--google-search-term",
        default="",
        help="Optional Google Jobs search phrase. Auto-generated if omitted.",
    )
    parser.add_argument(
        "--results-wanted",
        type=int,
        default=20,
        help="Approximate number of jobs to request.",
    )
    parser.add_argument(
        "--hours-old",
        type=int,
        default=72,
        help="Only include jobs posted within this many hours.",
    )
    parser.add_argument(
        "--country-indeed",
        default="INDIA",
        help="Indeed country code used by python-jobspy.",
    )
    parser.add_argument(
        "--site",
        dest="sites",
        action="append",
        default=[],
        help="Site to scrape. Repeat the flag to add multiple sites.",
    )
    parser.add_argument(
        "--no-linkedin-description",
        action="store_true",
        help="Skip LinkedIn description fetching for faster runs.",
    )
    parser.add_argument(
        "--output",
        default="jobs.csv",
        help="Path to the CSV file to create.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    params = JobSearchParams(
        search_term=args.search_term,
        location=args.location,
        google_search_term=args.google_search_term,
        results_wanted=args.results_wanted,
        hours_old=args.hours_old,
        country_indeed=args.country_indeed,
        sites=args.sites or DEFAULT_SITES.copy(),
        linkedin_fetch_description=not args.no_linkedin_description,
    )

    try:
        result = scrape_and_export(params, output_path=Path(args.output))
    except Exception as exc:
        print(f"Job scraping failed: {exc}", file=sys.stderr)
        return 1

    print(f"Found {result.jobs_found} jobs")
    if result.jobs_found:
        print(result.frame.head())
    else:
        print("No jobs matched the current filters.")

    print(f"Saved CSV to {result.output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

