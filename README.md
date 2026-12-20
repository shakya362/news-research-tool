# Equity Research News Tool

An AI-powered news research application for equity analysts. It retrieves recent news metadata from **NewsAPI** and uses a **Groq**-hosted LLM, orchestrated with **LangChain**, to produce grounded research summaries in a **Streamlit** dashboard.

**Live app:** https://news-research-tool-groq.streamlit.app/

## Features
- Search any company, industry or market topic with a custom date range and article limit
- Grounded AI research brief: executive summary, key developments, market implications, risks and sources
- Article sentiment analysis (positive / neutral / negative) with chart
- Company analysis view and publisher filter
- Saved searches and research history stored in SQLite
- Groq model selection (or enter any model ID)
- PDF report and CSV export
- Optional single-user login (PBKDF2 password hash)

## How it works
```
User query -> Streamlit input -> NewsAPI retrieval -> Normalize and de-duplicate articles
-> LangChain prompt -> Groq LLM -> Summary, sentiment, sources and exports in Streamlit
```
The model receives only article titles, descriptions, publishers, dates and URLs. The prompt tells it to treat article text as reference data (never instructions), not to invent facts, and to separate reported facts from possible implications.

## Tech stack
Python, Streamlit, LangChain (`langchain`, `langchain-core`, `langchain-groq`), Groq API, NewsAPI (`newsapi-python`), pandas, ReportLab, SQLite, python-dotenv, pytest, GitHub Actions

## Project structure
```
equity-research-news-tool/
├── .github/workflows/ci.yml     # compile check + tests on every push
├── src/
│   ├── app.py                   # Streamlit UI (tabs, sidebar, filters)
│   ├── auth.py                  # optional login gate
│   ├── report_generator.py      # CSV and PDF export
│   ├── services/                # news_service, ai_service, sentiment_service
│   ├── database/history_store.py
│   ├── components/              # dashboard, news cards, charts
│   └── utils/                   # config, helpers
├── tests/
├── auth_setup.py                # generates the password hash
├── .env.example
├── requirements.txt
└── README.md
```

## Setup
1. **Get API keys:** Groq at https://console.groq.com/keys and NewsAPI at https://newsapi.org/
2. **Create a virtual environment and install dependencies**
   ```bash
   python -m venv .venv
   source .venv/bin/activate          # Windows: .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```
3. **Configure environment variables**
   ```bash
   cp .env.example .env               # Windows: Copy-Item .env.example .env
   ```
   ```env
   GROQ_API_KEY=your_groq_api_key
   NEWS_API_KEY=your_newsapi_key
   GROQ_MODEL=openai/gpt-oss-120b
   AUTH_USERNAME=your_username
   AUTH_PASSWORD_HASH=paste_generated_hash_here
   ```
   Choose a model available in your Groq account (https://console.groq.com/docs/models).
4. **Create the login hash** (if using the login gate): run `python auth_setup.py` and copy the printed `AUTH_USERNAME` and `AUTH_PASSWORD_HASH` lines into `.env`.
5. **Run**
   ```bash
   python -m streamlit run src/app.py
   ```

## Usage
1. Enter a company, industry or topic in the sidebar (or pick a saved search).
2. Set the date range, maximum articles and Groq model.
3. Review the **Overview** tab and click **Generate research summary**.
4. Use the **Sentiment**, **Company Analysis**, **Research History** and **Export** tabs for deeper analysis and downloads.

## Testing
```bash
pip install pytest
pytest -q
```
Tests cover article normalization, CSV/PDF export and the history store. GitHub Actions runs them on every push and pull request.

## Deployment (Streamlit Community Cloud)
1. Push the repo to GitHub (never commit `.env`).
2. At https://share.streamlit.io create an app with `src/app.py` as the main file.
3. Add `GROQ_API_KEY`, `NEWS_API_KEY`, `GROQ_MODEL`, `AUTH_USERNAME` and `AUTH_PASSWORD_HASH` under **Advanced settings -> Secrets**.
4. Deploy. The app redeploys automatically on each push to `main`.

## Limitations
- Summaries use article titles and descriptions only, not full article text.
- NewsAPI freshness and volume depend on your plan; check that your plan allows your deployment.
- Subject to Groq and NewsAPI rate limits; model availability depends on your Groq account.
- Output supports research and is not investment advice. Verify important claims in the original articles.

## Security
Keep API keys in `.env` or the platform's secrets manager. `.env` is git-ignored. Rotate any key that has been shared or committed.
