# Financial Intelligence Terminal: Installation & Quickstart Guide

This guide provides end-to-end instructions for installing, configuring, and executing the **Financial Intelligence Terminal for Apex Mobility & Engineering Ltd.** on Windows, macOS, or Linux.

---

## 1. System Prerequisites

Before beginning, ensure your system meets the following minimum requirements:

- **Operating System**: Windows 10/11, macOS 12+ (Monterey or higher), or Linux (Ubuntu 20.04+, Debian 11+, RHEL 8+).
- **Python**: Version `3.10`, `3.11`, `3.12`, or `3.13`.
- **Database Engine**: PostgreSQL `14.x`, `15.x`, or `16.x` (Optional if running in bundled CSV mode).
- **Memory**: Minimum 4 GB RAM (8 GB recommended for smooth multi-statement rendering).
- **Storage**: At least 500 MB free disk space.
- **Web Browser**: Modern Chromium-based browser (Chrome, Edge, Brave) or Firefox / Safari.

---

## 2. Clone or Extract the Repository

```bash
# Navigate to your workspace directory
cd /path/to/projects

# Clone the repository (or unpack the release archive)
git clone https://github.com/your-username/Financial-Intelligence-Terminal.git
cd Financial-Intelligence-Terminal
```

---

## 3. Python Environment Setup

We strongly recommend creating an isolated Python virtual environment:

### On Windows (PowerShell / Command Prompt):
```powershell
# Create virtual environment
python -m venv venv

# Activate virtual environment
.\venv\Scripts\Activate.ps1
# If PowerShell script execution is restricted, run:
# Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### On macOS / Linux (Bash / Zsh):
```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate
```

---

## 4. Install Project Dependencies

Upgrade `pip` and install all required production packages:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Verify that the core dependencies are properly installed:
```bash
python -c "import streamlit, pandas, sqlalchemy, plotly; print('All core packages verified!')"
```

---

## 5. PostgreSQL Database Setup (Recommended)

The terminal is designed with a **Dual-Mode Data Architecture**:
1. **Live PostgreSQL Mode**: Connects to your PostgreSQL instance `Apex_` for high-performance relational querying.
2. **Packaged CSV Mode**: Automatically activates if PostgreSQL is unavailable, reading bundled CSV data from `04_Dashboard/data/csv_data/`.

### Initializing the PostgreSQL Database:

1. Open `psql` or your database client (pgAdmin, DBeaver):
   ```sql
   CREATE DATABASE "Apex_";
   ```

2. Execute the official DDL schema script located at `01_Setup/database_schema.sql`:
   ```bash
   psql -U postgres -d Apex_ -f 01_Setup/database_schema.sql
   ```
   *(This builds the 15 domain schemas and 61 base tables; the live database also includes `financial_statements.stage_4d3_opening_balance_schedule` and the `financial_integration` view schema, totaling 17 schemas, 62 base tables, and 113 foreign key constraints.)*

3. Populate the tables with the provided CSV dataset files using `01_Setup/database_import.sql`:
   ```bash
   psql -U postgres -d Apex_ -f 01_Setup/database_import.sql
   ```

---

## 6. Configure Environment Variables

1. Copy the template `.env.example` file to create your local `.env`:
   ```bash
   cp .env.example .env
   ```

2. Open `.env` in any text editor and update your database credentials:
   ```ini
   DB_HOST=localhost
   DB_PORT=5432
   DB_NAME=Apex_
   DB_USER=postgres
   DB_PASSWORD=your_secure_password

   # Full connection URI
   DATABASE_URL=postgresql://postgres:your_secure_password@localhost:5432/Apex_
   ```

---

## 7. Launching the Application Locally

Start the Streamlit application from inside the repository:

```bash
# Direct launch
streamlit run 04_Dashboard/app.py
```

Or run headless on a specific port:
```bash
streamlit run 04_Dashboard/app.py --server.port 8501 --server.headless true
```

Once running, access the dashboard in your web browser:
- **Local URL**: `http://localhost:8501`
- **Network URL**: `http://127.0.0.1:8501`

---

## 8. Troubleshooting Common Issues

| Issue / Error | Root Cause | Solution |
| :--- | :--- | :--- |
| **`psycopg2.OperationalError: could not connect to server`** | PostgreSQL service is stopped or port 5432 is blocked. | Verify PostgreSQL service is active (`net start postgresql` or `systemctl status postgresql`). The app will automatically fall back to CSV mode if database connection fails. |
| **`ModuleNotFoundError: No module named 'src'`** | Python execution context does not include the app root. | Run `streamlit run app.py` directly from the `04_Dashboard/` folder or ensure `PYTHONPATH` includes the repository root. |
| **`Access Denied / ExecutionPolicy` (Windows)** | PowerShell execution policy blocks `venv` activation. | Run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` in PowerShell. |
| **Stale CSS / Raw HTML in browser** | Browser has cached an older version of the Streamlit script. | Perform a hard refresh: `Ctrl + F5` (Windows/Linux) or `Cmd + Shift + R` (macOS). |

---

## 9. Deployment Guidelines (Streamlit Community Cloud & Docker)

### Streamlit Community Cloud
1. Push this repository to GitHub.
2. Log in to [share.streamlit.io](https://share.streamlit.io).
3. Select your repository, set the **Main file path** to `04_Dashboard/app.py`.
4. Add your database credentials under **Advanced Settings > Secrets** (or leave empty to run in bundled CSV fallback mode).
5. Click **Deploy**.

### Docker Deployment
Create a `Dockerfile` with the following specification:
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 8501
CMD ["streamlit", "run", "04_Dashboard/app.py", "--server.port=8501", "--server.address=0.0.0.0"]
```
Build and run the container:
```bash
docker build -t financial-intelligence-terminal .
docker run -p 8501:8501 financial-intelligence-terminal
```
