## STAR Library — Dev Setup and Run Guide (Windows)

This repo contains a FastAPI backend with a SQLite database and a static, CDN‑free React frontend.

### Project layout

```
backend/
  app/
    main.py           # FastAPI app entrypoint
    routers/          # API routes (authors, books, readers, stats)
    models.py         # SQLAlchemy models
    schemas.py        # Pydantic schemas
    database.py       # DB engine/session
    seed.py           # Seeds demo data on startup
  requirements.txt    # Backend deps
frontend/
  index.html          # Simple React UI (no build step)
  vendor/             # Vendored React & ReactDOM UMD scripts
library.db            # SQLite database (created/used by backend)
```

### Prerequisites

- Python 3.11+ (or 3.10/3.12/3.13) available as `py -3`
- Windows PowerShell

### 1) Create a virtual environment and install dependencies

Run these in the repository root (`C:\Users\<you>\star`):

```powershell
py -3 -m venv .venv
.venv\Scripts\python -m ensurepip --upgrade
.venv\Scripts\python -m pip install --upgrade pip
.venv\Scripts\python -m pip install -r backend\requirements.txt
```

Notes:
- Use separate PowerShell commands (do not chain with `&&`).
- If `pip` is missing, the `ensurepip` command above will install it into the venv.

### 2) Start the backend (FastAPI / Uvicorn)

```powershell
.venv\Scripts\python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
```

The backend will:
- Auto-create the SQLite DB (`library.db`) if missing
- Seed sample data on startup
- Expose OpenAPI docs at:
  - `http://127.0.0.1:8000/docs`
  - `http://127.0.0.1:8000/redoc`

Quick checks:

```powershell
Invoke-WebRequest -UseBasicParsing http://127.0.0.1:8000/ | Select-Object -Expand Content
Invoke-WebRequest -UseBasicParsing http://127.0.0.1:8000/stats/popular-books?limit=3 | Select-Object -Expand Content
```

### 3) Start the frontend (static server)

Serve the `frontend/` folder with Python’s simple HTTP server:

```powershell
cd frontend
py -3 -m http.server 5500
```

Open `http://localhost:5500/` in your browser.

The UI fetches the API from `http://127.0.0.1:8000` by default. You can override with a query param, for example:

```
http://localhost:5500/?api=http://127.0.0.1:8001
```

### 4) Vendored React (offline/CDN‑free)

The frontend uses UMD builds of React and ReactDOM vendored into `frontend/vendor/`.
If you ever need to (re)download them:

```powershell
New-Item -ItemType Directory -Force -Path frontend\vendor | Out-Null
Invoke-WebRequest -UseBasicParsing https://unpkg.com/react@18/umd/react.production.min.js -OutFile frontend\vendor\react.production.min.js
Invoke-WebRequest -UseBasicParsing https://unpkg.com/react-dom@18/umd/react-dom.production.min.js -OutFile frontend\vendor\react-dom.production.min.js
```

`frontend/index.html` includes a small dynamic loader that injects these scripts and then boots the app once the DOM is ready.

### Troubleshooting

- Backend won’t start: “No module named uvicorn”
  - Ensure you installed deps into the venv: `*.venv\Scripts\python -m pip install -r backend\requirements.txt*`
  - Run Uvicorn via the venv python: `*.venv\Scripts\python -m uvicorn ...*`

- Pip missing inside venv
  - Run: `*.venv\Scripts\python -m ensurepip --upgrade*` then upgrade pip.

- Frontend blank page / React undefined
  - Hard refresh the browser (Ctrl+F5). Browsers can cache previous HTML.
  - Confirm vendor scripts serve with 200:
    - `http://localhost:5500/vendor/react.production.min.js`
    - `http://localhost:5500/vendor/react-dom.production.min.js`
  - Make sure the backend is reachable at `http://127.0.0.1:8000/`.

- PowerShell doesn’t like `&&`
  - Run commands on separate lines instead of chaining.

### Useful API examples

```powershell
Invoke-WebRequest -UseBasicParsing http://127.0.0.1:8000/stats/user-stats | Select-Object -Expand Content
Invoke-WebRequest -UseBasicParsing http://127.0.0.1:8000/stats/most-popular-author | Select-Object -Expand Content
```

### License

MIT


