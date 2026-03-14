const form = document.querySelector("#search-form");
const submitButton = document.querySelector("#submit-button");
const statusText = document.querySelector("#status-text");
const resultsTitle = document.querySelector("#results-title");
const summaryStrip = document.querySelector("#summary-strip");
const summaryCount = document.querySelector("#summary-count");
const summaryGenerated = document.querySelector("#summary-generated");
const summarySites = document.querySelector("#summary-sites");
const filterNote = document.querySelector("#filter-note");
const emptyState = document.querySelector("#empty-state");
const tableWrap = document.querySelector("#table-wrap");
const tableHead = document.querySelector("#results-table thead");
const tableBody = document.querySelector("#results-table tbody");
const downloadLink = document.querySelector("#download-link");
const searchTermInput = document.querySelector("#search-term");
const locationInput = document.querySelector("#location");
const resultsWantedInput = document.querySelector("#results-wanted");
const hoursOldInput = document.querySelector("#hours-old");

const preferredColumns = [
  "title",
  "company",
  "location",
  "site",
  "date_posted",
  "job_type",
  "job_url",
];

function setLoadingState(isLoading) {
  submitButton.disabled = isLoading;
  submitButton.textContent = isLoading ? "Searching..." : "Find jobs";
  if (isLoading) {
    statusText.textContent = "Scraping job sites. This can take a moment.";
  }
}

function formatTimestamp(value) {
  if (!value) {
    return "-";
  }
  const parsed = new Date(value);
  if (Number.isNaN(parsed.getTime())) {
    return value;
  }
  return parsed.toLocaleString();
}

function titleCase(value) {
  return value
    .replace(/_/g, " ")
    .replace(/\b\w/g, (match) => match.toUpperCase());
}

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

function safeUrl(value) {
  try {
    const url = new URL(String(value));
    if (url.protocol === "http:" || url.protocol === "https:") {
      return url.toString();
    }
  } catch (_) {
    return "#";
  }

  return "#";
}

function renderEmptyState(message) {
  emptyState.innerHTML = "";
  const paragraph = document.createElement("p");
  paragraph.textContent = message;
  emptyState.appendChild(paragraph);
}

function setFilterNote(message) {
  if (!message) {
    filterNote.textContent = "";
    filterNote.classList.add("is-hidden");
    return;
  }

  filterNote.textContent = message;
  filterNote.classList.remove("is-hidden");
}

function buildColumnOrder(columns) {
  const preferred = preferredColumns.filter((column) => columns.includes(column));
  const remaining = columns.filter(
    (column) => !preferred.includes(column) && column !== "description"
  );
  return [...preferred, ...remaining].slice(0, 8);
}

function renderCell(column, value) {
  if (value === null || value === undefined || value === "") {
    return '<span class="muted-cell">-</span>';
  }

  if (column === "job_url") {
    return `<a href="${escapeHtml(safeUrl(value))}" target="_blank" rel="noreferrer">Open listing</a>`;
  }

  const text = String(value);
  const clipped = text.length > 180 ? `${text.slice(0, 177)}...` : text;
  return escapeHtml(clipped);
}

function renderTable(columns, jobs) {
  const visibleColumns = buildColumnOrder(columns);

  tableHead.innerHTML = `
    <tr>${visibleColumns.map((column) => `<th>${escapeHtml(titleCase(column))}</th>`).join("")}</tr>
  `;

  tableBody.innerHTML = jobs
    .map((job) => {
      const cells = visibleColumns
        .map((column) => `<td>${renderCell(column, job[column])}</td>`)
        .join("");

      return `<tr>${cells}</tr>`;
    })
    .join("");
}

async function submitSearch(event) {
  event.preventDefault();
  setLoadingState(true);

  const formData = new FormData(form);
  const payload = {
    search_term: formData.get("search_term")?.toString().trim() || "",
    location: formData.get("location")?.toString().trim() || "",
    results_wanted: Number(formData.get("results_wanted")),
    hours_old: Number(formData.get("hours_old")),
  };

  try {
    const response = await fetch("/api/jobs", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(payload),
    });

    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.detail || "Job search failed.");
    }

    resultsTitle.textContent = `${data.jobs_count} jobs for ${payload.search_term || "your search"}`;
    summaryCount.textContent = data.jobs_count;
    summaryGenerated.textContent = formatTimestamp(data.generated_at);
    summarySites.textContent = (data.sites || []).join(", ");
    summaryStrip.classList.remove("is-hidden");
    emptyState.classList.add("is-hidden");
    setFilterNote(data.filter_note || "");

    if (data.jobs_count > 0) {
      renderTable(data.columns || [], data.jobs || []);
      tableWrap.classList.remove("is-hidden");
    } else {
      tableWrap.classList.add("is-hidden");
      tableHead.innerHTML = "";
      tableBody.innerHTML = "";
      emptyState.classList.remove("is-hidden");
      renderEmptyState("No jobs matched the current filters.");
    }

    downloadLink.href = data.download_url;
    downloadLink.classList.remove("is-hidden");
    statusText.textContent = "Search complete.";
  } catch (error) {
    resultsTitle.textContent = "Search failed";
    summaryStrip.classList.add("is-hidden");
    tableWrap.classList.add("is-hidden");
    emptyState.classList.remove("is-hidden");
    renderEmptyState(error.message);
    setFilterNote("");
    downloadLink.classList.add("is-hidden");
    statusText.textContent = "Search failed. Check the message above and try again.";
  } finally {
    setLoadingState(false);
  }
}

form.addEventListener("submit", submitSearch);

function applyQueryParams() {
  const params = new URLSearchParams(window.location.search);
  const role = params.get("search_term");
  const location = params.get("location");
  const resultsWanted = params.get("results_wanted");
  const hoursOld = params.get("hours_old");

  if (role) {
    searchTermInput.value = role;
  }
  if (location) {
    locationInput.value = location;
  }
  if (resultsWanted) {
    resultsWantedInput.value = resultsWanted;
  }
  if (hoursOld) {
    hoursOldInput.value = hoursOld;
  }

  if (params.get("autorun") === "1") {
    form.requestSubmit();
  }
}

applyQueryParams();
