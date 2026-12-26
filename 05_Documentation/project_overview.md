# Project Overview: Apex Mobility Financial Intelligence Terminal

## 1. Executive Summary

The **Financial Intelligence Terminal** is an enterprise-grade financial statement analysis and corporate intelligence platform engineered for **Apex Mobility & Engineering Ltd.** The application bridges raw relational database records stored in PostgreSQL with advanced financial analytical models and interactive visualization capabilities, delivering institutional-grade decision support for credit underwriters, equity research analysts, corporate treasury teams, and executive management.

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                 APEX MOBILITY FINANCIAL INTELLIGENCE PLATFORM               │
│                                                                             │
│  [ Relational Core ]      [ Analytics Engine ]      [ Intelligence UI ]     │
│   • PostgreSQL 15+         • 35+ Financial KPIs      • Single-Page App      │
│   • 3 Normalized Schemas   • DuPont Decomposition    • 8-Pillar Radar       │
│   • 16 Base Tables         • 4-Tier Data Quality     • Dual Dark/Light Mode │
│   • 10 Statement Batches   • Red Flag Detection      • Reconciliation Modal │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 2. Key Accomplishments & Deliverables

1. **Relational PostgreSQL Data Model**:
   - Engineered 3 schemas (`company_master`, `financial_master`, `financial_statements`) housing 10 complete annual statement batches across 5 fiscal years (FY2021-22 to FY2025-26).
   - Enforced 100% referential integrity across 113 foreign keys with zero orphaned records.
2. **Automated 4-Tier Data Quality Framework**:
   - Programmed automated reconciliation tests ensuring Balance Sheet equilibrium ($\text{Assets} = \text{Liabilities} + \text{Equity}$ to ₹0.00 variance) and Cash Flow closing balance tie-outs.
3. **Comprehensive Financial KPI Library**:
   - Formulated 11 production SQL query modules and analytical engines covering Profitability (RoE, RoCE, RoA), Liquidity (Current, Quick, Cash Ratios), Solvency (Debt/Equity, Interest Coverage), Operating Efficiency (DSO, DSI, DPO, Cash Conversion Cycle), and 4-Year CAGR trends.
4. **Interactive Single-Page Terminal**:
   - Built an interactive Streamlit terminal featuring horizontal tabs, dual-mode representation toggles (% of Revenue vs Absolute ₹ Crores), interactive Plotly visualizations, and an 8-Pillar Institutional Health Spider Matrix.
5. **Reproducible GitHub Architecture**:
   - Packaged with complete setup guides, safe `.env.example` templates, automated test suites, offline CSV fallback data, and technical documentation.

---

## 3. Technology Stack Summary

- **Core Language**: Python 3.11 - 3.13
- **Database**: PostgreSQL 14/15/16 + SQLAlchemy 2.0 + psycopg2-binary
- **Analytical Processing**: Pandas 2.x + NumPy 1.24+
- **Frontend / Visualization**: Streamlit 1.30+ + Plotly 5.18+
- **Testing & Verification**: Pytest 8.x + Custom headless rendering harnesses
