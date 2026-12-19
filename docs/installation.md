# Installation

See the root README for the full setup guide.

Quick start:
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
python auth_setup.py
python -m streamlit run src/app.py
```
