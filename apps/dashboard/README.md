# Dashboard

## Current status
A production dashboard is not implemented yet. The API and Gold tables are ready for a first read-only view.

## MVP scope (next implementation slice)
1. **Overview**: ticker selector, latest correlated events, and causality warning banner.
2. **Events view**: table fed by `/events` with sentiment, event type, relevance score, and return windows.
3. **Price view**: candles from `/prices/{ticker}` with article markers from correlated events.
4. **Data quality**: simple counts from `/health` (silver/gold rows) and placeholders for freshness/DLQ metrics.

## Implementation notes
- Preferred first cut: lightweight React/Vite app or a simple static page consuming FastAPI locally.
- Always display: "Temporal association is not evidence of causation."
- Keep the first version read-only and local-first; do not add trading actions.
- Use synthetic/demo data labeling clearly when demo datasets are shown.

