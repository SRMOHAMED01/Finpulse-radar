const byId = (id) => document.getElementById(id);
const number = new Intl.NumberFormat();
const percent = new Intl.NumberFormat(undefined, { style: "percent", maximumFractionDigits: 2, signDisplay: "exceptZero" });
const dateTime = new Intl.DateTimeFormat(undefined, { dateStyle: "medium", timeStyle: "short" });
const shortDate = new Intl.DateTimeFormat(undefined, { month: "short", day: "numeric", year: "numeric" });
const pageSize = 8;
const filters = byId("filters");
const eventList = byId("event-list");
const priceTicker = byId("price-ticker");
const priceSeries = byId("price-series");
const inspector = byId("observation");
const plot = byId("plot");
const canvas = byId("chart");
const dialog = byId("event-dialog");

let offset = 0;
let activeFilters = new URLSearchParams();
let eventRequest;
let priceRequest;
let series = [];
let observations = [];

function element(tag, text, className) {
  const node = document.createElement(tag);
  if (text != null) node.textContent = text;
  if (className) node.className = className;
  return node;
}

function sourceName(source) {
  return source === "synthetic-demo" ? "Synthetic demo" : source || "Unspecified source";
}

function money(value, currency) {
  if (!/^[A-Z]{3}$/.test(currency || "")) return number.format(value);
  return new Intl.NumberFormat(undefined, { style: "currency", currency }).format(value);
}

function displayDate(value) {
  const time = Date.parse(value);
  return Number.isFinite(time) ? dateTime.format(time) : "Date unavailable";
}

function formatReturn(value) {
  return Number.isFinite(value) ? percent.format(value) : "Unavailable";
}

async function getJson(path, signal) {
  const response = await fetch(path, { signal, cache: "no-store" });
  if (!response.ok) throw new Error("HTTP " + response.status);
  return response.json();
}

function setOptions(select, choices, placeholder, preferred = select.value) {
  select.replaceChildren();
  if (placeholder) select.add(new Option(placeholder, ""));
  for (const [value, label] of choices) select.add(new Option(label, value));
  if (choices.some(([value]) => value === preferred)) select.value = preferred;
}

function renderStats(stats) {
  const tickers = stats.tickers || [];
  const eventTickers = [...new Set([...tickers, ...(stats.event_tickers || [])])].sort();
  setOptions(byId("event-ticker"), eventTickers.map((ticker) => [ticker, ticker]), "All tickers", activeFilters.get("ticker"));
  setOptions(priceTicker, tickers.map((ticker) => [ticker, ticker]), tickers.length ? null : "No market tickers");
  priceTicker.disabled = !tickers.length;
  byId("news-count").textContent = number.format(stats.tables.silver_news);
  byId("price-count").textContent = number.format(stats.tables.silver_market);
  byId("signal-count").textContent = number.format(stats.tables.gold_correlations);
  byId("ticker-count").textContent = number.format(tickers.length);
  byId("market-coverage").textContent = tickers.join(", ") || "No tickers yet";
  byId("backend").textContent = stats.read_backend === "postgres" ? "PostgreSQL" : "Local JSONL";
  byId("last-refreshed").textContent = dateTime.format(Date.now());
  setConnection("online", "Connected");
}

function setConnection(state, label) {
  byId("connection").dataset.state = state;
  byId("connection").textContent = label;
}

function showEvent(item) {
  const tags = element("div", null, "tags");
  for (const entity of item.entities || []) {
    if (entity.ticker) tags.append(element("span", entity.ticker, "tag"));
  }
  const sentiment = item.sentiment?.label;
  if (["positive", "neutral", "negative"].includes(sentiment)) {
    tags.append(element("span", sentiment, "tag " + sentiment));
  }
  const type = item.classification?.event_type;
  if (type) tags.append(element("span", type.replaceAll("_", " "), "tag"));

  const headline = element("div");
  headline.append(element("h3", item.title || "Untitled article"));
  const metadata = element("p", null, "event-meta");
  if (item.source === "synthetic-demo") {
    metadata.append(element("span", sourceName(item.source), "tag demo"));
  } else {
    metadata.append(sourceName(item.source));
  }
  metadata.append(" · " + displayDate(item.published_at));
  headline.append(metadata);
  const details = element("button", "Details", "secondary");
  details.type = "button";
  details.setAttribute("aria-label", "Details for " + (item.title || "untitled article"));
  details.addEventListener("click", () => showDetails(item));
  const row = element("article", null, "event-row");
  row.append(headline, tags, details);
  return row;
}

function showDetails(item) {
  byId("detail-title").textContent = item.title || "Untitled article";
  const content = byId("detail-content");
  content.replaceChildren(element("p", sourceName(item.source) + " · " + displayDate(item.published_at), "event-meta"));
  if (item.body) content.append(element("p", item.body, "detail-body"));
  if (item.source !== "synthetic-demo" && /^https?:\/\//i.test(item.url || "")) {
    const link = element("a", "Read original article");
    link.href = item.url;
    link.target = "_blank";
    link.rel = "noopener noreferrer";
    content.append(link);
  }
  const signals = item.correlations || [];
  if (!signals.length) content.append(element("p", "No associated price signals are available.", "detail-signal"));
  for (const signal of signals) {
    const section = element("section", null, "detail-signal");
    section.append(element("h3", signal.ticker + " · Price association"));
    const fields = element("dl");
    const values = [
      ["Relevance score", Number.isFinite(signal.score) ? signal.score.toFixed(3) : "Unavailable"],
      ["5 minutes", formatReturn(signal.returns?.["5m"])],
      ["1 hour", formatReturn(signal.returns?.["1h"])],
      ["1 day", formatReturn(signal.returns?.["1d"])],
    ];
    for (const [label, value] of values) {
      const field = element("div");
      field.append(element("dt", label), element("dd", value));
      fields.append(field);
    }
    section.append(fields);
    content.append(section);
  }
  content.append(element("p", "Temporal association is not evidence of causation.", "detail-signal event-meta"));
  dialog.showModal();
}

async function loadEvents() {
  eventRequest?.abort();
  eventRequest = new AbortController();
  const { signal } = eventRequest;
  const params = new URLSearchParams(activeFilters);
  params.set("offset", offset);
  params.set("limit", pageSize);
  const status = byId("event-status");
  eventList.replaceChildren();
  byId("event-count").textContent = "";
  byId("pagination").hidden = true;
  status.hidden = false;
  status.textContent = "Loading news events…";
  try {
    const result = await getJson("/events?" + params, signal);
    if (signal.aborted) return;
    if (!result.items.length && offset > 0) {
      offset = Math.max(0, Math.floor((result.total - 1) / pageSize) * pageSize);
      return loadEvents();
    }
    byId("event-count").textContent = number.format(result.total) + (result.total === 1 ? " event" : " events");
    if (!result.items.length) {
      status.textContent = activeFilters.size ? "No events match these filters." : "No news events yet. Build the local dataset, then refresh.";
      return;
    }
    status.hidden = true;
    eventList.replaceChildren(...result.items.map(showEvent));
    const end = offset + result.items.length;
    byId("page-range").textContent = (offset + 1) + "–" + end + " of " + number.format(result.total);
    byId("previous").disabled = offset === 0;
    byId("next").disabled = end >= result.total;
    byId("pagination").hidden = result.total <= pageSize;
  } catch (error) {
    if (!signal.aborted) status.textContent = "News events could not be loaded. Refresh the data or apply the filters again.";
  }
}

function groupPrices(rows) {
  const groups = new Map();
  for (const row of rows) {
    const time = Date.parse(row.ts);
    if (!Number.isFinite(row.close) || !Number.isFinite(time)) continue;
    const key = JSON.stringify([row.source, row.currency]);
    if (!groups.has(key)) groups.set(key, []);
    groups.get(key).push({ ...row, time });
  }
  return Array.from(groups.values(), (group) => group.sort((a, b) => a.time - b.time))
    .sort((a, b) => b.at(-1).time - a.at(-1).time);
}

function renderSeries() {
  observations = series[Number(priceSeries.value)] || [];
  const first = observations[0];
  const latest = observations.at(-1);
  plot.hidden = !latest;
  byId("price-status").hidden = Boolean(latest);
  byId("series-field").hidden = series.length <= 1;
  byId("price-source").textContent = latest ? sourceName(latest.source) : "Recorded market observations";
  if (!latest) {
    byId("price-status").textContent = "No closing prices are available for this ticker.";
    return;
  }
  byId("close").textContent = money(latest.close, latest.currency);
  const change = first.close > 0 && observations.length > 1 ? latest.close / first.close - 1 : null;
  const changeLabel = byId("price-change");
  changeLabel.textContent = Number.isFinite(change) ? formatReturn(change) : "";
  changeLabel.classList.toggle("negative", change < 0);
  byId("price-caption").textContent = (observations.length > 1 ? "Change across " + number.format(observations.length) + " observations" : "One observation") + " · latest " + displayDate(latest.ts);
  byId("first-date").textContent = shortDate.format(first.time);
  byId("last-date").textContent = first.time === latest.time ? "" : shortDate.format(latest.time);
  byId("chart-dates").hidden = observations.length === 1;
  inspector.max = observations.length - 1;
  inspector.value = inspector.max;
  inspector.disabled = observations.length === 1;
  updateObservation();
}

function updateObservation() {
  const observation = observations[Number(inspector.value)];
  if (!observation) return;
  const label = displayDate(observation.ts) + " · " + money(observation.close, observation.currency);
  byId("observation-value").textContent = label;
  inspector.setAttribute("aria-valuetext", label);
  drawChart();
}

function drawChart() {
  if (plot.hidden || !observations.length) return;
  const { width, height } = canvas.getBoundingClientRect();
  const ratio = window.devicePixelRatio || 1;
  canvas.width = Math.round(width * ratio);
  canvas.height = Math.round(height * ratio);
  const ctx = canvas.getContext("2d");
  ctx.scale(ratio, ratio);
  const left = 47, right = width - 9, top = 10, bottom = height - 13;
  let low = observations[0].close, high = low;
  for (const { close } of observations) {
    low = Math.min(low, close);
    high = Math.max(high, close);
  }
  const padding = (high - low) * .1 || Math.max(Math.abs(high) * .01, .01);
  low -= padding;
  high += padding;
  const start = observations[0].time;
  const duration = observations.at(-1).time - start;
  const x = (row) => duration ? left + (right - left) * (row.time - start) / duration : (left + right) / 2;
  const y = (row) => bottom - (bottom - top) * (row.close - low) / (high - low);
  const yAxis = new Intl.NumberFormat(undefined, { notation: "compact", maximumFractionDigits: 2 });
  ctx.font = "11px system-ui";
  ctx.textAlign = "right";
  ctx.textBaseline = "middle";
  for (const fraction of [0, .5, 1]) {
    const row = { close: low + (high - low) * fraction };
    ctx.fillStyle = "#bed0c3";
    ctx.fillText(yAxis.format(row.close), left - 6, y(row), 38);
    ctx.strokeStyle = "#4a6559";
    ctx.beginPath();
    ctx.moveTo(left, y(row));
    ctx.lineTo(right, y(row));
    ctx.stroke();
  }
  ctx.strokeStyle = "#b6e18e";
  ctx.lineWidth = 2;
  ctx.lineJoin = "round";
  ctx.beginPath();
  ctx.moveTo(x(observations[0]), y(observations[0]));
  for (const row of observations.slice(1)) ctx.lineTo(x(row), y(row));
  ctx.stroke();
  const selected = observations[Number(inspector.value)];
  ctx.fillStyle = "#d7f4b8";
  ctx.beginPath();
  ctx.arc(x(selected), y(selected), 4, 0, Math.PI * 2);
  ctx.fill();
}

async function loadPrices() {
  priceRequest?.abort();
  priceRequest = new AbortController();
  const { signal } = priceRequest;
  const ticker = priceTicker.value;
  const preferred = priceSeries.selectedOptions[0]?.textContent;
  plot.hidden = true;
  byId("series-field").hidden = true;
  byId("price-status").hidden = false;
  byId("price-source").textContent = "Recorded market observations";
  if (!ticker) {
    byId("price-status").textContent = "No price ticker available. Build the local dataset, then refresh.";
    return;
  }
  byId("price-status").textContent = "Loading " + ticker + " prices…";
  try {
    const result = await getJson("/prices/" + encodeURIComponent(ticker), signal);
    if (signal.aborted) return;
    series = groupPrices(result.candles);
    const choices = series.map(([row], index) => [
      String(index), sourceName(row.source) + (row.currency ? " · " + row.currency : ""),
    ]);
    setOptions(priceSeries, choices, null, choices.find(([, label]) => label === preferred)?.[0]);
    renderSeries();
  } catch (error) {
    if (!signal.aborted) byId("price-status").textContent = "Prices could not be loaded. Refresh or choose another ticker.";
  }
}

async function refresh() {
  const button = byId("refresh");
  button.disabled = true;
  const events = loadEvents();
  try {
    renderStats(await getJson("/stats"));
    await loadPrices();
  } catch (error) {
    setConnection("offline", "Stats unavailable");
    if (priceTicker.value) await loadPrices();
    else byId("price-status").textContent = "Market coverage could not be loaded. Check the API and refresh.";
  } finally {
    await events;
    button.disabled = false;
  }
}

filters.addEventListener("submit", (event) => {
  event.preventDefault();
  activeFilters = new URLSearchParams();
  for (const [key, id] of [["q", "query"], ["ticker", "event-ticker"], ["sentiment", "sentiment"]]) {
    const value = byId(id).value.trim();
    if (value) activeFilters.set(key, value);
  }
  offset = 0;
  loadEvents();
});
filters.addEventListener("reset", () => {
  activeFilters = new URLSearchParams();
  offset = 0;
  loadEvents();
});
byId("previous").addEventListener("click", () => { offset -= pageSize; loadEvents(); });
byId("next").addEventListener("click", () => { offset += pageSize; loadEvents(); });
byId("refresh").addEventListener("click", refresh);
priceTicker.addEventListener("change", loadPrices);
priceSeries.addEventListener("change", renderSeries);
inspector.addEventListener("input", updateObservation);
new ResizeObserver(drawChart).observe(canvas);

function markSection() {
  for (const link of document.querySelectorAll("nav a")) {
    if (link.hash === (location.hash || "#overview")) link.setAttribute("aria-current", "location");
    else link.removeAttribute("aria-current");
  }
}
window.addEventListener("hashchange", markSection);
markSection();
refresh();
