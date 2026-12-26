# System Architecture & Technical Topology

This document details the software architecture, data processing pipeline, module hierarchy, and technical topology of the **Financial Intelligence Terminal**.

---

## 1. High-Level System Architecture

The application is structured into four decoupled layers following the **Separation of Concerns (SoC)** principle:

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                       1. PRESENTATION & UI LAYER                            │
│           Streamlit 1.30+ Single-Page Architecture | Plotly 5.18+           │
│   • Global Filter Bar (Reporting Basis, Fiscal Year, Terminal Theme)        │
│   • 5 Production Tabs (Executive, Common-Size & CF, BS, P&L, Health)        │
│   • Automated Reconciliation Audit Modal (Sidebar Expander)                 │
└──────────────────────────────────────┬──────────────────────────────────────┘
                                       │
                                       ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                    2. ANALYTICAL COMPUTATION LAYER                          │
│               Domain Engines (src/analytics/*) | Pandas 2.x                 │
│   • RatiosEngine            • DebtStructureEngine     • GrowthEngine        │
│   • CommonSizeEngine        • WorkingCapitalEngine    • HealthScorecard     │
└──────────────────────────────────────┬──────────────────────────────────────┘
                                       │
                                       ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                    3. DATA ABSTRACTION & AUDIT LAYER                        │
│               DataLoader & DataValidator (src/data_loader.py)               │
│   • Dual-Engine Data Resolver: PostgreSQL Connection vs CSV Fallback        │
│   • In-Memory Pivot Table Generator (Statement Standardization)             │
│   • Automated Real-Time 4-Tier Reconciliation Engine                        │
└──────────────────────────────────────┬──────────────────────────────────────┘
                                       │
                                       ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                    4. RELATIONAL DATABASE STORAGE                           │
│                     PostgreSQL 14/15/16 (Apex_)                             │
│   • Schema `company_master`        (Companies, Periods, Bases)              │
│   • Schema `financial_master`      (Chart of Accounts, Line Item Mappings)  │
│   • Schema `financial_statements`  (Income Statement, Balance Sheet, CF)    │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 2. End-to-End Data Flow Pipeline

```mermaid
sequenceDiagram
    autonumber
    actor User as Financial Analyst
    participant UI as Streamlit Terminal (app.py)
    participant Tabs as Tab Analytical Modules
    participant Engines as Analytics Engines
    participant Loader as DataLoader (Dual-Mode)
    participant DB as PostgreSQL (Apex_)

    User->>UI: Selects Filters (Basis: CONSOLIDATED, FY: 2025-26)
    UI->>Loader: Requests Pivot Statement Data
    alt PostgreSQL Connected
        Loader->>DB: Executes SQL Queries with Connection Pool
        DB-->>Loader: Returns Relational Line Item Rows
    else Database Offline
        Loader->>Loader: Reads Bundled CSV Fallback Data
    end
    Loader-->>UI: Returns Standardized Pivot DataFrames
    UI->>Tabs: Passes In-Memory Statements
    Tabs->>Engines: Invokes Domain Calculations (RoE, FCF, Margins, Scores)
    Engines-->>Tabs: Returns KPI Vectors, Ratios & Radar Matrix
    Tabs-->>UI: Mounts Plotly Figures, Metrics & DOM HTML Tables
    UI-->>User: Renders High-Contrast Terminal Dashboard
```

---

## 3. Directory & Module Responsibilities

- **`04_Dashboard/app.py`**: Central execution orchestrator. Configures page layout, injects CSS theme variables, binds global header filters, and renders the 5 horizontal tab containers.
- **`src/data_loader.py`**: Manages SQLAlchemy connection pools, handles failover to bundled CSV data, and constructs pivot statement matrices (`get_pivot_statement`).
- **`src/data_validator.py`**: Executes algorithmic tie-out checks verifying $\text{Assets} = \text{Liabilities} + \text{Equity}$ and Cash Flow statement closing reconciliation.
- **`src/ui_theme.py`**: Controls the design system for **Premium Dark Terminal** and **Light Institutional** themes, providing consistent styling to Plotly charts, metric cards, and responsive CSS wrappers.
- **`src/tabs/`**: Dedicated view presentation controllers for each of the 5 terminal tabs.
- **`src/analytics/`**: Pure computation modules housing vectorized financial formulas (DuPont, CAGR, Free Cash Flow, working capital velocity, and health scorecard algorithms).
