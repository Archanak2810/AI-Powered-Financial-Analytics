# Troubleshooting Guide

Common setup, database, and dashboard issues and their verified resolutions.

---

## 1. `st.html` AttributeError on Launch
- **Symptom**: `AttributeError: module 'streamlit' has no attribute 'html'`
- **Cause**: Running Streamlit older than `1.34.0`.
- **Resolution**: Upgrade Streamlit via `pip install --upgrade "streamlit>=1.34.0"` as specified in `requirements.txt`.

## 2. Dashboard Falls Back to CSV Mode Unexpectedly
- **Symptom**: Sidebar displays `Local CSV Data Package` even though PostgreSQL is installed.
- **Cause**:
  - `.env` file was not created from `.env.example`, or `DATABASE_URL` is missing/malformed.
  - PostgreSQL service is not running on port `5432` or database `Apex_` does not exist.
- **Resolution**:
  1. Copy `.env.example` to `.env` and set `DATABASE_URL=postgresql://postgres:<password>@localhost:5432/Apex_`.
  2. Verify PostgreSQL service is active and run `psql -U postgres -d Apex_ -c "SELECT current_database();"`.

## 3. `FileNotFoundError: Neither PostgreSQL nor CSV dataset package found`
- **Symptom**: `DataLoader` cannot locate `csv_data/`.
- **Cause**: Launching `streamlit run` from outside the repository root or `04_Dashboard/`.
- **Resolution**: Always run from the repository root (`streamlit run 04_Dashboard/app.py`) or from `04_Dashboard/` (`streamlit run app.py`).

## 4. `ModuleNotFoundError: No module named 'src'`
- **Symptom**: Python cannot import `src.data_loader` or `src.analytics`.
- **Cause**: `PYTHONPATH` does not include `04_Dashboard/` (or root).
- **Resolution**: Run `streamlit run 04_Dashboard/app.py` (which adds its own directory to `sys.path`) or set `PYTHONPATH=.;./04_Dashboard`.

## 5. `UnicodeEncodeError` in Windows Console
- **Symptom**: `UnicodeEncodeError: 'charmap' codec can't encode character '\u20b9'` when running Python scripts.
- **Cause**: Windows PowerShell/CMD defaults to `cp1252` encoding when printing the Rupee symbol (`₹`).
- **Resolution**: Set `$env:PYTHONIOENCODING = "utf-8"` before running CLI scripts.

## 6. Empty Subledger Sections in Tab 5 (Financial Disclosures)
- **Symptom**: Tab 5 displays `Disclosure Data Not Available` for ESOP movements, ROU lease schedules, or Related-Party transactions.
- **Cause**: Expected behavior. The synthetic database populates master tables (`esop_schemes`, `related_party_master`, etc.) and Balance Sheet/P&L disclosure totals (`DISC_*`), while granular transaction subledgers (35 tables) are unpopulated.
