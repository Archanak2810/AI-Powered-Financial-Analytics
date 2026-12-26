# Financial Intelligence Terminal: Dashboard Architectural Guide

This guide details the single-page user interface, interactive horizontal tab architecture, analytical filters, real-time database reconciliation auditing, and theming engine of the **Apex Mobility & Engineering Ltd. Financial Intelligence Terminal**.

---

## 1. Single-Page Interactive Tab Architecture

The terminal operates strictly on a **Single-Page Application (SPA)** model using Streamlit's native horizontal tabs (`st.tabs()`). This eliminates multi-page sidebar page jumps, retaining application filter state seamlessly across financial disciplines.

```
┌─────────────────────────────────────────────────────────────────────────────┐
│  APEX MOBILITY & ENGINEERING LTD. ⚡ FINANCIAL INTELLIGENCE TERMINAL         │
│  Basis: [STANDALONE / CONSOLIDATED] | Year: [FY2025-26] | Theme: [Dark/Light]│
├─────────────────────────────────────────────────────────────────────────────┤
│  [1. Executive] [2. Common-Size & CF] [3. Balance Sheet] [4. P&L] [5. Health]│
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 2. Global Reporting Controls (Header & Sidebar)

1. **Reporting Basis Selector**:
   - `STANDALONE`: Audited financials of the parent corporate operating entity.
   - `CONSOLIDATED`: Group-level consolidated financials including wholly owned operating subsidiaries (`Apex Precision Components Pvt Ltd` and `Apex E-Mobility Systems GmbH`).
2. **Fiscal Year Selector**:
   - Multi-year slider / selectbox covering 5 consecutive fiscal periods: `FY2021-22`, `FY2022-23`, `FY2023-24`, `FY2024-25`, and `FY2025-26`.
3. **Visual Terminal Theme Selector**:
   - **`Premium Dark Terminal`** (Default): High-contrast institutional dark palette featuring deep obsidian `#0A0F1D`, electric cyan `#38BDF8`, and metallic amber `#F59E0B`.
   - **`Light Institutional`**: Crisp institutional corporate palette featuring alabaster white `#FFFFFF`, institutional navy `#2878C8`, and slate gray `#475569`.
4. **Automated Database Reconciliation Auditor (Sidebar Expander)**:
   - Integrates `DataValidator` to execute automated real-time checks on the active dataset.
   - Confirms that all 10 reports satisfy $\text{Assets} = \text{Liabilities} + \text{Equity}$ and that Closing Cash ties out to the Balance Sheet.
5. **Full Model Export**:
   - One-click button generating an in-memory CSV export containing all 3 financial statements.

---

## 3. Tab-by-Tab Functional Breakdown

### Tab 1: Executive Financial Overview
- **Executive KPI Cards**: 4 glassmorphic metric cards showcasing Revenue from Operations, EBITDA, Net Profit (PAT), and Net Operating Cash Flow for the selected fiscal year, including YoY percentage variance deltas.
- **5-Year Financial Performance Trajectory**: Multi-trace Plotly chart plotting Revenue, EBITDA, EBIT, and PAT growth curves from FY22 to FY26.
- **DuPont 3-Tier Analysis**: Visual decomposition of Return on Equity into Operating Margin (Net Profit / Revenue), Asset Turnover (Revenue / Total Assets), and Equity Multiplier (Total Assets / Total Equity).

### Tab 2: Common-Size & Comprehensive Cash Flow Analysis
- **Subtab A: Common-Size Statements**:
  - Vertical normalized P&L (% of Revenue) and Balance Sheet (% of Total Assets).
  - **Dual-Representation Toggle**: Switch between **Common-Size Margins (% of Revenue)** and **Absolute Financial Growth (₹ in Crores)**, enabling instant visualization of upward volume growth alongside constant structural margins.
- **Subtab B: Cash Flow Analysis**:
  - Breakdown of Cash Flow from Operations (CFO), Cash Flow from Investing (CFI), and Cash Flow from Financing (CFF).
  - **Waterfall Bridge**: Plotly waterfall chart visualizing cash flow bridge from Opening Cash to Closing Cash.
  - **Free Cash Flow (FCF)**: CFO minus CapEx trends.
  - **Earnings Quality Diagnostic**: Real-time ratio of CFO to PAT testing for accrual distortions.

### Tab 3: Balance Sheet & Capital Structure Analysis
- **Balance Sheet Asset & Liability Profiles**: Visualizing Non-Current Assets vs Current Assets and Capital Structure (Equity vs Borrowings).
- **Working Capital Diagnostic**: Current Ratio, Quick Ratio, and Net Working Capital trends over 5 financial years.
- **Debt & Solvency Profile**: Gross Debt, Net Debt, Debt-to-Equity trajectory, and Net Debt / EBITDA multiples.

### Tab 4: Income Statement & Operating Cost Analysis
- **P&L Cost Breakdown**: Visualizing Cost of Goods Sold (COGS), Employee Benefits, Power & Fuel, and Manufacturing Expenses.
- **Profitability Margin Analysis**: Gross Profit Margin, EBITDA Margin, EBIT Margin, and PAT Margin trajectories.
- **Operating Leverage & Breakeven**: Fixed vs variable cost dynamics and operational absorption.

### Tab 5: Institutional Financial Health & Strategic Verdict
- **Top Executive Health Metric Cards**: Composite Health Score (84.3/100, Grade A+), 4-Year Top-Line CAGR (+11.9%), Operating Cash Quality (>100%), and Audit Opinion (Clean & Unmodified).
- **Interactive 8-Pillar Radar Spider Matrix**: Plotly polar radar chart plotting Apex Mobility's performance against the Institutional Benchmark (75.0 pts) across Solvency, Cash Flow, Profitability, Asset Quality, Capital Efficiency, Revenue Growth, Operating Leverage, and Working Capital.
- **Bespoke Terminal Scorecard Matrix**: Clean DOM-rendered (`st.html`) scorecard with monospace figures and colored status badges (`STRONG`, `STABLE`, `MODERATE`).
- **4 Glassmorphic Strategic Diagnostic Dossiers**: Structured breakdown of Corporate Strengths, Structural Vulnerabilities, Macro/Industry Risks, and Strategic Capital Allocation Recommendations.
- **Meridian Assurance LLP Statutory Audit Seal**: Formal compliance assurance certification.

---

## 4. How Data Flows from PostgreSQL to UI

```
PostgreSQL Database (Apex_)
  │
  ├──> SQLAlchemy 2.0 Engine (Connection Pool)
  │      │
  │      ▼
  └──> DataLoader (src/data_loader.py)
         │
         ├──> Pivot Tables & In-Memory DataFrames (Pandas)
         │      │
         │      ├──> Financial Analytical Engines (src/analytics/*)
         │      │      ├── RatiosEngine
         │      │      ├── CommonSizeEngine
         │      │      ├── GrowthEngine
         │      │      ├── DebtEngine
         │      │      └── FinancialHealthEngine
         │      │
         │      ▼
         └──> Streamlit Tab Modules (src/tabs/*)
                ├── Plotly Visualizations (src/ui_theme.py)
                └── Native HTML Metric Badges & Glassmorphic Cards
```
