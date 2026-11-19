# Dashboard

## Current status
The first local read-only dashboard is implemented in `index.html` and served at `/dashboard` by FastAPI. It includes lakehouse counts, ticker filtering, headline search, correlated event details, a simple close-price chart, and API/data-source status.

## MVP scope delivered
1. **Overview**: ticker selector, latest signals, and causality warning banner.
2. **Events view**: searchable/filterable table with sentiment, event type, score, and available return windows.
3. **Price view**: inline close-price trend for the selected ticker.
4. **Data quality**: serving counts, read backend, lakehouse path, ticker coverage, and refresh status.

## Implementation notes
- Preferred first cut: lightweight React/Vite app or a simple static page consuming FastAPI locally.
- Always display: "Temporal association is not evidence of causation."
- Keep the first version read-only and local-first; do not add trading actions.
- Use synthetic/demo data labeling clearly when demo datasets are shown.
- Price visualization is a lightweight inline SVG, not a candlestick chart; the API currently serves daily candles from the demo/live collector.
- Data freshness and dead-letter-queue metrics are not yet exposed by the API.

