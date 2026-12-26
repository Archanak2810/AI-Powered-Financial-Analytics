# Project Dependencies & Technical Stack Rationale

This document inventories every third-party dependency utilized in the **Financial Intelligence Terminal**, explaining its architectural purpose, version compatibility, and technical rationale.

---

## 1. Core Dependency Manifest

| Package | Version Range | Category | Architectural Purpose |
| :--- | :--- | :--- | :--- |
| **`streamlit`** | `>=1.34.0` | UI & Web Application | Delivers the single-page terminal UI, horizontal tabs, `st.html()` rendering, interactive dropdowns, and responsive layout. |
| **`pandas`** | `>=2.0.0` | Analytical Data Processing | In-memory tabular processing, time-series alignment, pivot tables, common-size division, and KPI ratio computations. |
| **`numpy`** | `>=1.24.0` | Numerical Computing | Vectorized financial transformations, CAGR compounding formulas, and NaN/infinity condition handling. |
| **`plotly`** | `>=5.18.0` | Interactive Visualization | Interactive charts including 8-Pillar Radar Spider Matrix, Waterfall cash flow bridges, stacked bar structures, and time-series plots. |
| **`sqlalchemy`** | `>=2.0.0` | Database ORM & Engine | Connection pooling, multi-schema metadata management, type-safe SQL query execution, and database dialect abstraction. |
| **`psycopg2-binary`** | `>=2.9.9` | Database Driver | High-speed C-based PostgreSQL adapter connecting SQLAlchemy to the live `Apex_` database. |
| **`python-dotenv`** | `>=1.0.0` | Security & Environment | Parses local `.env` files and loads credentials into runtime environment without risking secret exposure. |
| **`openpyxl`** | `>=3.1.2` | Data Export | Enables automated export of financial models and reconciliation audits into Microsoft Excel `.xlsx` format. |
| **`pytest`** | `>=8.0.0` | Testing & Verification | Automated test runner verifying multi-tab rendering, database integrity checks, and SQL query syntax. |
| **`matplotlib`** | `>=3.8.0` | Asset Generation | Headless asset generator for high-resolution architectural schematics and system workflow diagrams. |
| **`pillow`** | `>=10.0.0` | Image Processing | Diagram rasterization, image formatting, and screenshot asset optimization. |

---

## 2. Architectural Choices & Justifications

### Why Streamlit over Flask/React?
- **Speed to Production**: Financial statement analysis requires rapid iterative experimentation with tables, charts, and financial filters. Streamlit eliminates frontend-backend REST API separation.
- **Single-Page Tab Architecture**: By keeping the dashboard on a single unified page using horizontal tabs (`st.tabs`), state is preserved seamlessly between Income Statement, Balance Sheet, and Cash Flow views without full page reloads.

### Why Plotly over Matplotlib/Seaborn for Dashboarding?
- **Interactivity**: Analysts need to hover over specific financial data points to inspect exact values in ₹ Crores, isolate individual cost traces, and zoom into specific financial periods.
- **Theming**: Plotly figures integrate natively with custom CSS color schemes (Dark Terminal Cyan/Navy and Light Institutional Alabaster).

### Why SQLAlchemy 2.0?
- **Relational Integrity**: Direct SQL execution ensures full transparency. Every financial analyst can audit the exact SQL statement executing against the PostgreSQL schema.
- **Connection Reliability**: Connection pooling with automatic recycling prevents dropped database connections during idle user sessions.
