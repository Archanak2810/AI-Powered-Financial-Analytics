# Financial Statement Analysis Methodology

## 1. Accounting Framework & Regulatory Foundations

All financial analyses executed within the **Financial Intelligence Terminal** conform to the **Indian Accounting Standards (Ind AS)**, converged with the International Financial Reporting Standards (IFRS).

The methodology applies a structured, four-tier analytical framework:

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                 INSTITUTIONAL FINANCIAL ANALYSIS WORKFLOW                   │
│                                                                             │
│  [ Step 1: Vertical Common-Size ]    -->   Structural cost & asset sizing   │
│  [ Step 2: Horizontal CAGR Trends ]  -->   Expansion momentum & velocity    │
│  [ Step 3: DuPont Decomposition ]    -->   Driver analysis of equity return │
│  [ Step 4: Cash Flow Quality ]       -->   Earnings conversion & FCF yield  │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 2. Vertical Common-Size Statement Methodology

Common-size analysis eliminates scale biases, allowing analysts to compare financial structures across different reporting periods and entities:

1. **Common-Size Income Statement**:
   $$\text{Common-Size IS Line \%} = \frac{\text{Line Item Amount}}{\text{Revenue from Operations}} \times 100$$
   - Reveals structural expense distribution (COGS, Employee Benefits, Other OpEx) and operating margin stability.

2. **Common-Size Balance Sheet**:
   $$\text{Common-Size BS Line \%} = \frac{\text{Line Item Amount}}{\text{Total Assets}} \times 100$$
   - Normalizes capital allocation (Fixed vs Current Assets) and evaluates capital structure evolution (Debt vs Equity gearing).

---

## 3. Horizontal & Compound Annual Growth Rate (CAGR)

To measure operating expansion over the 5-year observation window (FY2021-22 to FY2025-26):

1. **Year-over-Year (YoY) Growth**:
   $$\text{YoY Growth \%} = \frac{V_t - V_{t-1}}{V_{t-1}} \times 100$$

2. **4-Year Compound Annual Growth Rate (CAGR)**:
   $$\text{CAGR} = \left(\frac{V_{\text{FY2025-26}}}{V_{\text{FY2021-22}}}\right)^{\frac{1}{4}} - 1$$
   - Eliminates single-year volatility and measures underlying compounding trajectory across Revenue, EBITDA, and PAT.

---

## 4. DuPont 3-Stage Return on Equity Decomposition

The terminal applies the classic DuPont framework to dissect **Return on Equity (RoE)** into three operational drivers:

$$\text{RoE} = \text{Net Profit Margin} \times \text{Asset Turnover} \times \text{Equity Multiplier}$$

$$\text{RoE} = \left(\frac{\text{PAT}}{\text{Revenue}}\right) \times \left(\frac{\text{Revenue}}{\text{Total Assets}}\right) \times \left(\frac{\text{Total Assets}}{\text{Total Equity}}\right)$$

- **Net Profit Margin (Profitability Driver)**: Measures pricing power, cost control, and operating efficiency.
- **Total Asset Turnover (Efficiency Driver)**: Measures capital asset utilization and revenue productivity.
- **Equity Multiplier (Financial Leverage Driver)**: Measures the extent of debt financing in the capital structure.

---

## 5. Cash Flow Conversion & Forensic Earnings Quality

To ensure reported accounting profits reflect genuine economic value creation:

1. **Free Cash Flow to Firm (FCFF)**:
   $$\text{FCF} = \text{Cash Flow from Operations (CFO)} - \text{Capital Expenditures (CapEx)}$$
   - Measures discretionary cash generated for debt service, dividend distribution, and strategic acquisitions.

2. **Operating Cash Conversion Quality Ratio**:
   $$\text{Quality Ratio} = \frac{\text{Cash Flow from Operations (CFO)}}{\text{Profit After Tax (PAT)}} \times 100$$
   - **Quality Rule**: If $\text{CFO} \ge \text{PAT}$, earnings are of institutional high quality. If $\text{CFO} < \text{PAT}$ persistently, earnings are distorted by aggressive working capital accruals.
