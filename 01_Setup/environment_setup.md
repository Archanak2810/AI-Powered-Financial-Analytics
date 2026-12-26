# Environment Setup Guide

This document details the configuration of isolated Python execution environments, environment variable bindings, and platform-specific tuning for the **Financial Intelligence Terminal**.

---

## 1. Python Runtime Specification

The application has been verified against the following Python runtimes:
- **Python 3.10.x** (LTS)
- **Python 3.11.x** (Recommended for optimal Streamlit speed)
- **Python 3.12.x**
- **Python 3.13.x** (Latest release with full pytest & SQLAlchemy 2.0 compatibility)

Check your active Python version before proceeding:
```bash
python --version
# Expected: Python 3.10.x through 3.13.x
```

---

## 2. Virtual Environment Architecture

Virtual environments prevent dependency conflicts between project packages and system-level libraries. Always work inside a dedicated virtual environment.

### Creating the Virtual Environment

```bash
# Windows
python -m venv .venv

# macOS / Linux
python3 -m venv .venv
```

### Activating the Virtual Environment

- **Windows PowerShell**:
  ```powershell
  .\.venv\Scripts\Activate.ps1
  ```
- **Windows Command Prompt (cmd.exe)**:
  ```cmd
  .\.venv\Scripts\activate.bat
  ```
- **macOS / Linux (Bash/Zsh)**:
  ```bash
  source .venv/bin/activate
  ```

Once activated, your terminal prompt will display `(.venv)`.

---

## 3. Environment Variable Binding (.env)

The terminal uses `python-dotenv` and standard `os.environ` lookups to securely read configuration without hardcoding sensitive credentials in source code.

### Required Environment Variables

| Variable | Description | Default / Example | Required |
| :--- | :--- | :--- | :---: |
| `DATABASE_URL` | Complete SQLAlchemy connection string | `postgresql://postgres:password@localhost:5432/Apex_` | Yes (for live DB) |
| `DB_HOST` | PostgreSQL Host Address | `localhost` | Optional |
| `DB_PORT` | PostgreSQL Service Port | `5432` | Optional |
| `DB_NAME` | Database Name | `Apex_` | Optional |
| `DB_USER` | PostgreSQL Role Username | `postgres` | Optional |
| `DB_PASSWORD` | PostgreSQL Role Password | `[REDACTED]` | Optional |
| `APP_ENV` | Application Mode | `development` or `production` | Optional |
| `DATA_FALLBACK_CSV` | Allow fallback to CSV if DB is down | `true` | Recommended |

---

## 4. Path Management (`PYTHONPATH`)

When invoking modules directly from subdirectories, ensure that the project root is in your Python path. You can set this permanently in your terminal session:

### Windows PowerShell:
```powershell
$env:PYTHONPATH = ".;./04_Dashboard;$env:PYTHONPATH"
```

### Linux / macOS:
```bash
export PYTHONPATH=".:./04_Dashboard:$PYTHONPATH"
```

---

## 5. Deactivating and Cleaning the Environment

To exit the virtual environment:
```bash
deactivate
```

To purge temporary bytecode caches and reset:
```bash
# Windows PowerShell
Get-ChildItem -Path . -Filter "__pycache__" -Recurse | Remove-Item -Force -Recurse

# Linux / macOS
find . -type d -name "__pycache__" -exec rm -rf {} +
```
