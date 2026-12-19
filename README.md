# Equity Research News Tool

An AI-powered equity research news intelligence application built with Python, Streamlit, NewsAPI, LangChain and Groq.

## Features
- Search company, industry and market news with date controls.
- AI-generated grounded research summaries.
- Positive / neutral / negative article-tone sentiment analysis.
- Company and competitor news coverage comparison.
- Saved searches and historical research snapshots using SQLite.
- Groq model selection.
- PDF and CSV exports.
- Basic single-user login gate.

## Architecture
```text
equity-research-news-tool/
├── .github/
│   ├── ISSUE_TEMPLATE/
│   └── workflows/ci.yml
├── src/
│   ├── app.py
│   ├── auth.py
│   ├── report_generator.py
│   ├── services/
│   │   ├── ai_service.py
│   │   ├── news_service.py
│   │   └── sentiment_service.py
│   ├── database/history_store.py
│   ├── components/
│   │   ├── dashboard.py
│   │   ├── news_cards.py
│   │   └── charts.py
│   └── utils/
│       ├── config.py
│       └── helpers.py
├── tests/
├── docs/
├── assets/
├── auth_setup.py
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Setup (Windows PowerShell)
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `.env` with your own API credentials. Then generate a login password hash:
```powershell
python auth_setup.py
```
Copy the generated hash and choose an `AUTH_USERNAME` in `.env`.

Run the app:
```powershell
python -m streamlit run src/app.py
```

## Environment variables
```env
GROQ_API_KEY=your_groq_api_key
NEWS_API_KEY=your_newsapi_key
GROQ_MODEL=openai/gpt-oss-120b
AUTH_USERNAME=your_username
AUTH_PASSWORD_HASH=paste_generated_hash_here
```
Choose a model currently available to your Groq account. Never commit `.env`.

## Testing
```powershell
pip install pytest
pytest -q
```

## Limitations and responsible use
NewsAPI provides metadata, headlines, descriptions and links; full article text is not guaranteed. Sentiment is a classification of the available article text, not a stock-price forecast. Company comparison is news-coverage comparison, not fundamental valuation. Verify material claims against original articles and company filings. This tool is a research aid, not investment advice.

The included login is a basic single-user gate. Use a production authentication provider and HTTPS for public or multi-user deployments.
