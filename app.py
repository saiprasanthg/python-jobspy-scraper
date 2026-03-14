from __future__ import annotations

from pathlib import Path

from fastapi.concurrency import run_in_threadpool
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

from scraper import DEFAULT_SITES, JobSearchParams, OUTPUT_DIR, scrape_and_export


BASE_DIR = Path(__file__).resolve().parent
app = FastAPI(title="Python JobSpy Scraper")
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))


class JobSearchRequest(BaseModel):
    search_term: str = "software engineer"
    location: str = "Hyderabad, Telangana, India"
    results_wanted: int = 20
    hours_old: int = 72


@app.get("/", response_class=HTMLResponse)
async def home(request: Request) -> HTMLResponse:
    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "defaults": {
                "search_term": "software engineer",
                "location": "Hyderabad, Telangana, India",
                "results_wanted": 20,
                "hours_old": 72,
                "sites": ", ".join(DEFAULT_SITES),
            },
        },
    )


@app.post("/api/jobs")
async def search_jobs(payload: JobSearchRequest) -> dict[str, object]:
    search_term = payload.search_term.strip() or "software engineer"
    location = payload.location.strip() or "Hyderabad, Telangana, India"

    if payload.results_wanted < 1 or payload.results_wanted > 100:
        raise HTTPException(status_code=422, detail="results_wanted must be between 1 and 100.")
    if payload.hours_old < 1 or payload.hours_old > 720:
        raise HTTPException(status_code=422, detail="hours_old must be between 1 and 720.")

    try:
        result = await run_in_threadpool(
            scrape_and_export,
            JobSearchParams(
                search_term=search_term,
                location=location,
                results_wanted=payload.results_wanted,
                hours_old=payload.hours_old,
                sites=DEFAULT_SITES.copy(),
            ),
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Job scraping failed: {exc}") from exc

    return {
        "jobs_count": result.jobs_found,
        "columns": result.columns,
        "jobs": result.records,
        "download_url": f"/downloads/{result.output_path.name}",
        "generated_at": result.generated_at,
        "sites": DEFAULT_SITES,
        "filter_note": result.filter_note,
    }


@app.get("/downloads/{filename}")
async def download_csv(filename: str) -> FileResponse:
    safe_name = Path(filename).name
    file_path = OUTPUT_DIR / safe_name
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="CSV file not found.")
    return FileResponse(file_path, filename=safe_name, media_type="text/csv")
