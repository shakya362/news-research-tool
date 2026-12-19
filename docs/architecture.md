# Architecture

## Request flow
1. `src/app.py` renders the Streamlit interface and coordinates user actions.
2. `src/services/news_service.py` retrieves and normalizes NewsAPI results.
3. `src/services/ai_service.py` generates a grounded research summary.
4. `src/services/sentiment_service.py` exposes article-tone classification.
5. `src/database/history_store.py` persists saved searches and research snapshots in SQLite.
6. `src/report_generator.py` creates PDF and CSV exports.
7. `src/components/` contains reusable UI renderers.
8. `src/utils/` contains settings and shared helpers.

## Data and security
- API keys are loaded from the repository-root `.env`.
- SQLite research history is stored locally in `research_history.db`.
- `.env` and the database are excluded from Git.
- News article text is treated as reference data, not model instructions.
