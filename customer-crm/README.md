# Customer CRM (FastAPI + SQLite)

Kleines CRM für kleine Unternehmen: Kunden anlegen, bearbeiten, filtern und löschen.
Dieses Projekt zeigt moderne Backend‑Grundlagen (FastAPI), Templates/UI, Datenbankanbindung und saubere Projektstruktur.

## Features

- CRUD für Kunden (Name, Kontakt, Status, Notizen)
- Status‑Filter (lead / active / lost)
- Suche (Name/E-Mail/Telefon)
- Dashboard‑Zahlen
- Seed‑Demo‑Daten (Button)

## Tech‑Stack

- Python 3.10+
- FastAPI + Uvicorn
- SQLAlchemy (SQLite)
- Jinja2 Templates (UI)
- HTML/CSS

## Setup (Linux)

```bash
cd customer-crm
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

Öffnen: http://127.0.0.1:8000

### Demo‑Daten

Im UI auf **“Seed demo data”** klicken (oder POST `/seed`).

## Projektstruktur

```text
customer-crm/
├── main.py
├── requirements.txt
├── templates/
└── static/style.css
```

## Nächste Schritte (optional)

- Authentifizierung (Login)
- Aktivitäten/Follow‑ups pro Kunde
- Export (CSV)
- Tests
