# Python JobSpy Scraper

Small standalone repository for scraping job listings with `python-jobspy`, viewing them in a browser, and exporting them to CSV.

## What this repo does

- Uses `python-jobspy` to scrape jobs from stable sources.
- Accepts role, location, results count, and recency from a web form.
- Renders the returned jobs in a browser table.
- Exports each run to CSV for download.
- Keeps a CLI entry point for terminal use.

## Python version

Use Python `3.11` or `3.12`.

`python-jobspy` is not reliably compatible with Python `3.13`.

## Repository files

```text
python-jobspy-scraper/
  app.py
  job_scraper.py
  scraper.py
  requirements.txt
  pyproject.toml
  .gitignore
  README.md
  assets/
  templates/
  static/
  outputs/
```

## Screenshots

### Landing page

![Landing page](./assets/home.png)

### Results view

![Results view](./assets/results.png)

## Setup

### 1. Create a virtual environment

macOS / Linux:

```bash
python3.12 -m venv venv
source venv/bin/activate
```

Windows:

```powershell
py -3.12 -m venv venv
venv\Scripts\activate
```

Verify:

```bash
python --version
```

### 2. Upgrade pip

```bash
pip install --upgrade pip
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

Verify:

```bash
pip show python-jobspy
```

## Run the web app

Start the local server:

```bash
python -m uvicorn app:app --reload
```

If you do not want to activate the virtual environment first, you can run:

```bash
venv/bin/python -m uvicorn app:app --reload
```

Open:

```text
http://127.0.0.1:8000
```

The page lets you enter:

- role
- location
- results wanted
- hours old

Then it:

- runs the scrape
- displays the jobs in a table
- generates a downloadable CSV

Recency note:

- `hours old` is only approximate from some JobSpy sources because several sites expose a date or coarse time bucket rather than an exact posting timestamp.
- This repo now applies an extra local filter to remove clearly older rows before showing the table and generating the CSV.

CSV exports from the browser flow are stored in `outputs/`.

## Run the CLI scraper

Default run:

```bash
python job_scraper.py
```

This uses:

- search term: `software engineer`
- location: `Hyderabad, Telangana, India`
- sites: `indeed`, `linkedin`, `zip_recruiter`, `google`
- results wanted: `20`
- recency window: `72` hours

The script prints the result count, shows a preview, and writes `jobs.csv` in the current directory.

## Command examples

Custom search:

```bash
python job_scraper.py \
  --search-term "data engineer" \
  --location "Bengaluru, Karnataka, India" \
  --results-wanted 50 \
  --hours-old 24 \
  --output bengaluru_jobs.csv
```

Restrict sources:

```bash
python job_scraper.py \
  --site linkedin \
  --site indeed
```

Disable LinkedIn description fetch:

```bash
python job_scraper.py --no-linkedin-description
```

Override the Google Jobs query:

```bash
python job_scraper.py \
  --google-search-term "backend engineer jobs near Hyderabad since yesterday"
```

## Output

The generated CSV commonly includes fields such as:

- `title`
- `company`
- `location`
- `date_posted`
- `job_url`
- `description`
- `site`

## Common issues

### Python 3.13 errors

If installation fails with NumPy or wheel/build issues, switch to Python `3.12`.

### Import conflict

Do not rename the script to `jobspy.py`. That shadows the installed package.

### 403 or 400 responses

Some sites block scraping more aggressively than others. The default sources in this repo are the more stable ones:

- LinkedIn
- Indeed
- Google Jobs
- ZipRecruiter

## Suggested next steps

- Add structured logging instead of plain prints.
- Persist results to PostgreSQL or MongoDB.
- Schedule recurring runs with `cron`.
- Add resume-to-job matching on top of the scraped data.
