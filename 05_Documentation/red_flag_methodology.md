# Forensic Red Flag Detection Methodology

## 1. Overview of Forensic Accounting Architecture

The **Red Flag Detection Engine** provides automated, rule-based screening to detect emerging financial distress, earnings quality manipulation, aggressive revenue accruals, and balance sheet over-leveraging.

Rather than relying on single-period static snapshots, the methodology evaluates **multi-year structural divergences** across the Income Statement, Balance Sheet, and Cash Flow Statement.

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                    FORENSIC RED FLAG DETECTION SUITE                        │
│                                                                             │
│  [ Test 1: Earnings Cash Conversion ]  -->  CFO vs PAT Accrual Test         │
│  [ Test 2: Debt Service Headroom ]     -->  Interest Coverage Buffer        │
│  [ Test 3: Capital Gearing Spike ]     -->  Debt-to-Equity Acceleration     │
│  [ Test 4: Working Capital Drag ]      -->  Liquidity Squeeze Screening     │
│  [ Test 5: Receivables Divergence ]    -->  Aggressive Revenue Recognition  │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 2. Red Flag Rule Specifications & Thresholds

### Rule 1: Cash Quality Divergence (CFO vs PAT)
- **Forensic Principle**: Cash is harder to manipulate than accounting accruals. Operating cash flow should equal or exceed Net Profit in mature engineering manufacturers.
- **Formula**: $\Delta = \text{CFO} - \text{PAT}$
- **Trigger Condition**:
  - `NORMAL`: $\text{CFO} \ge \text{PAT}$ (Cash conversion $\ge 100\%$).
  - `WARNING`: $0.80 \times \text{PAT} \le \text{CFO} < \text{PAT}$.
  - `HIGH RISK`: $\text{CFO} < 0.80 \times \text{PAT}$ for two consecutive years (indicates uncollected accruals or aggressive revenue capitalization).

### Rule 2: Solvency & Capital Gearing Stress
- **Forensic Principle**: Rapid debt accumulation without matching equity capital expansion increases bankruptcy vulnerability.
- **Formula**: $\text{Debt-to-Equity} = \frac{\text{Gross Borrowings} + \text{Lease Liabilities}}{\text{Total Shareholders' Equity}}$
- **Trigger Condition**:
  - `NORMAL`: $\text{D/E} \le 1.00x$.
  - `WATCHLIST`: $1.00x < \text{D/E} \le 1.50x$.
  - `HIGH RISK`: $\text{D/E} > 1.50x$ or single-year spike $> 0.40x$.

### Rule 3: Debt Service Coverage Erosion
- **Forensic Principle**: Measures whether operating earnings provide sufficient safety cushion to service corporate interest obligations.
- **Formula**: $\text{Coverage} = \frac{\text{EBIT}}{\text{Finance Costs}}$
- **Trigger Condition**:
  - `NORMAL`: $\text{Coverage} \ge 3.00x$.
  - `WATCHLIST`: $2.00x \le \text{Coverage} < 3.00x$.
  - `HIGH RISK`: $\text{Coverage} < 2.00x$ (imminent risk of debt covenant breach).

### Rule 4: Working Capital Liquidity Strain
- **Forensic Principle**: Sudden contraction in current ratio signals supplier payment delays or short-term bank debt roll-over difficulties.
- **Formula**: $\text{Current Ratio} = \frac{\text{Current Assets}}{\text{Current Liabilities}}$
- **Trigger Condition**:
  - `NORMAL`: $\text{Current Ratio} \ge 1.33x$.
  - `WATCHLIST`: $1.15x \le \text{Current Ratio} < 1.33x$.
  - `HIGH RISK`: $\text{Current Ratio} < 1.15x$ or $\text{Quick Ratio} < 0.85x$.

### Rule 5: Receivables vs Revenue Divergence
- **Forensic Principle**: When Trade Receivables grow significantly faster than Revenue from Operations, it signals channel stuffing or customer collection defaults.
- **Formula**: $\text{Growth Spread} = \text{Receivables YoY Growth \%} - \text{Revenue YoY Growth \%}$
- **Trigger Condition**:
  - `NORMAL`: $\text{Growth Spread} \le 5.0\%$.
  - `HIGH RISK`: $\text{Growth Spread} > 5.0\%$ (requires investigation into debtor aging and bad debt provisioning).

---

## 3. Diagnostic Verdict Categories

| Status | Code | Meaning | Required Analyst Action |
| :---: | :---: | :--- | :--- |
| 🟢 | **NORMAL** | Metric conforms to institutional investment-grade safety limits. | Routine monitoring during periodic reviews. |
| 🟡 | **WATCHLIST** | Metric approaches threshold boundaries; mild friction detected. | Review underlying schedules and quarterly trend velocity. |
| 🔴 | **HIGH RISK** | Severe violation of accounting or solvency safety margins. | Issue immediate audit inquiry; stress-test cash flow forecasts. |
