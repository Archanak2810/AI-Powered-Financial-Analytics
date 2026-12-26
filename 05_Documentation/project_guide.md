# End-to-End User & Evaluator Guide

This comprehensive walkthrough guides developers, financial analysts, and recruiters through executing, navigating, and evaluating the **Financial Intelligence Terminal**.

---

## 1. Quick Launch Verification

Ensure dependencies are installed and start the terminal from the repository root:

```bash
# Launch Streamlit application
streamlit run 04_Dashboard/app.py
```

Open your browser at `http://localhost:8501`.

---

## 2. Global Navigation & Control Terminal

The top terminal header provides universal filters that dynamically update all calculations and visualizations across all tabs:

```
┌─────────────────────────────────────────────────────────────────────────────┐
│ Apex Mobility & Engineering Ltd. ⚡ Financial Intelligence Terminal         │
│ Reporting Basis: [ STANDALONE ]      Selected Fiscal Year: [ FY2025-26 ]    │
│ Active Visual Theme: [ Premium Dark Terminal ]   Source Mode: [ LIVE DB ]   │
└─────────────────────────────────────────────────────────────────────────────┘
```

1. **Reporting Basis Dropdown**:
   - Toggle between **Standalone** (parent operating results) and **Consolidated** (group results including German and Indian subsidiaries).
2. **Fiscal Year Slider**:
   - Select any individual year (`FY2021-22` to `FY2025-26`) to evaluate point-in-time metrics, DuPont decomposition, and cash waterfalls.
3. **Theme Selector**:
   - Seamlessly switch between **Premium Dark Terminal** (Bloomberg/terminal aesthetic) and **Light Institutional** (executive whitepaper aesthetic).
4. **Reconciliation Audit (Left Sidebar Expander)**:
   - Click **`🛡️ Database Reconciliation Audit`** to review live tie-out results. A green checkmark confirms 100% mathematical balance across all 10 reports.

---

## 3. Step-by-Step Analytical Walkthrough

### Step 1: Executive Performance Appraisal (Tab 1)
- Inspect the top 4 metric cards for Revenue, EBITDA, PAT, and CFO for the selected fiscal year.
- Note the DuPont 3-Stage return decomposition displaying Net Profit Margin $\times$ Asset Turnover $\times$ Financial Leverage.
- Review the 5-Year Trajectory chart to observe compounding growth trends.

### Step 2: Common-Size & Cash Flow Deep Dive (Tab 2)
- **Subtab A (Common-Size Statements)**:
  - Select between **Income Statement (% of Revenue)** and **Balance Sheet (% of Total Assets)**.
  - **Try the Dual-Representation Toggle**:
    - Select *`Common-Size Margins (% of Revenue)`* to observe normalized cost percentages (COGS: 64.0%, EBITDA: 16.5%).
    - Select *`Absolute Growth (₹ in Crores)`* to reveal the steep upward volume curve from ₹1,000 Cr to ₹1,573.6 Cr.
- **Subtab B (Cash Flow Analysis)**:
  - Examine the interactive **Cash Flow Waterfall Bridge** visualizing how Opening Cash converts to Closing Cash through operating, investing, and financing cash flows.
  - Verify that Free Cash Flow (FCF) remains positive and that Cash Conversion exceeds 100%.

### Step 3: Balance Sheet & Solvency Examination (Tab 3)
- Review the Asset and Liability breakdowns.
- Observe the Working Capital trend and Current Ratio (remaining above 1.50x).
- Inspect Gross Debt vs Net Debt and evaluate the Debt-to-Equity trajectory.

### Step 4: Income Statement Cost Structure (Tab 4)
- Analyze the cost breakdown across raw materials, employee expenses, and manufacturing overheads.
- Evaluate operating leverage and margin expansion resilience over time.

### Step 5: Institutional Health Scorecard & Strategic Verdict (Tab 5)
- Inspect the **8-Pillar Radar Spider Matrix** comparing Apex Mobility (Cyan/Gold trace) against the Institutional Benchmark (75.0 points).
- Review the bespoke monospace **Terminal Scorecard Table** displaying pillar-by-pillar scores, benchmark targets, and colored badges (`STRONG`, `STABLE`, `MODERATE`).
- Read the **Strategic Financial Diagnostic Dossiers** detailing Corporate Strengths, Structural Vulnerabilities, Macro/Industry Risks, and Capital Allocation Recommendations.
- Verify the **Meridian Assurance LLP Statutory Audit Seal**.

---

## 4. Exporting Data

- Click **`📥 Export Complete 3-Statement Model (CSV)`** in the sidebar to download a consolidated CSV file containing all Income Statement, Balance Sheet, and Cash Flow lines for offline spreadsheet modeling.
