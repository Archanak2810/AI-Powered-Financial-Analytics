# Master KPI Dictionary & Formula Catalog

This dictionary documents all 35+ financial metrics, ratios, and performance indicators computed across the **Financial Intelligence Terminal**, providing formal business definitions, accounting formulas, institutional benchmarks, and relational database source mappings.

---

## 1. Executive Performance KPIs

### 1.1 Revenue from Operations
- **Definition**: Core top-line operating turnover generated from selling automotive engineering products and mobility systems.
- **Formula**: $\sum \text{Domestic Sales} + \text{Export Sales} + \text{Other Operating Revenue}$
- **Database Source**: `financial_statements.income_statement_lines.amount` where `fli.line_item_code = 'IS_REVENUE_OPS'`
- **Significance**: Foundational metric of commercial demand, capacity utilization, and market share expansion.

### 1.2 EBITDA (Earnings Before Interest, Tax, Depreciation & Amortization)
- **Definition**: Proxy for core operating cash profitability before capital structure, asset aging, and tax considerations.
- **Formula**: $\text{Total Income} - (\text{COGS} + \text{Employee Benefits} + \text{Other Operating Expenses})$
- **Database Source**: `financial_statements.income_statement_lines.amount` where `fli.line_item_code = 'IS_EBITDA'`
- **Significance**: Standard valuation and debt-service capacity benchmark across automotive peers.

### 1.3 EBITDA Margin (%)
- **Definition**: Operating profitability percentage earned on each unit of operating revenue.
- **Formula**: $\left(\frac{\text{EBITDA}}{\text{Revenue from Operations}}\right) \times 100$
- **Benchmark**: Automotive Sector Median: $12.0\% - 15.0\%$. Apex Mobility: $16.50\%$ (Strong).

### 1.4 Profit After Tax (PAT / Net Income)
- **Definition**: Final bottom-line net profit attributable to equity shareholders after all operating costs, financing interest, exceptional items, and corporate income taxes.
- **Formula**: $\text{Profit Before Tax (PBT)} - \text{Tax Expense}$
- **Database Source**: `financial_statements.income_statement_lines.amount` where `fli.line_item_code = 'IS_PAT'`

---

## 2. Profitability & Return Ratios

### 2.1 Return on Equity (RoE %)
- **Definition**: Measures the efficiency with which equity shareholder capital is converted into net income.
- **Formula**: $\left(\frac{\text{PAT}}{\text{Total Shareholders' Equity}}\right) \times 100$
- **Benchmark**: $> 15.0\%$ represents superior capital compounding.

### 2.2 Return on Capital Employed (RoCE %)
- **Definition**: Measures operating earnings efficiency on total capital deployed across both equity and long-term debt.
- **Formula**: $\left(\frac{\text{EBIT}}{\text{Total Equity} + \text{Long-Term Borrowings} + \text{Lease Liabilities}}\right) \times 100$
- **Benchmark**: $> 12.0\%$.

### 2.3 Return on Assets (RoA %)
- **Definition**: Measures how effectively corporate assets generate post-tax bottom-line profits.
- **Formula**: $\left(\frac{\text{PAT}}{\text{Total Assets}}\right) \times 100$
- **Benchmark**: $> 6.0\%$.

---

## 3. Liquidity & Working Capital Ratios

### 3.1 Current Ratio
- **Definition**: Measures short-term solvency and ability to meet obligations maturing within 12 months using current assets.
- **Formula**: $\frac{\text{Total Current Assets}}{\text{Total Current Liabilities}}$
- **Benchmark**: Optimal: $1.33x - 1.50x$.

### 3.2 Quick Ratio (Acid-Test Ratio)
- **Definition**: Measures immediate liquidity excluding slower-moving inventory assets.
- **Formula**: $\frac{\text{Total Current Assets} - \text{Inventories}}{\text{Total Current Liabilities}}$
- **Benchmark**: $\ge 1.00x$.

### 3.3 Net Working Capital (NWC)
- **Definition**: Absolute liquidity buffer available to fund daily manufacturing operations.
- **Formula**: $\text{Total Current Assets} - \text{Total Current Liabilities}$
- **Unit**: ₹ in Crores.

---

## 4. Solvency & Capital Structure Ratios

### 4.1 Debt-to-Equity Ratio (D/E)
- **Definition**: Measures the proportion of debt financing relative to shareholder equity capital.
- **Formula**: $\frac{\text{Gross Borrowings} + \text{Lease Liabilities}}{\text{Total Shareholders' Equity}}$
- **Benchmark**: Conservative: $< 1.00x$. Moderate: $1.00x - 1.50x$.

### 4.2 Interest Coverage Ratio (Times Interest Earned)
- **Definition**: Measures the operating margin safety buffer available to service debt finance costs.
- **Formula**: $\frac{\text{EBIT}}{\text{Finance Costs}}$
- **Benchmark**: Investment Grade: $> 3.00x$.

### 4.3 Net Debt to EBITDA Multiple
- **Definition**: Measures the number of years of operating earnings required to extinguish net indebtedness.
- **Formula**: $\frac{\text{Gross Debt} - \text{Cash \& Bank Balances}}{\text{EBITDA}}$
- **Benchmark**: Sound: $< 2.50x$.

---

## 5. Operating Efficiency & Cash Cycle Metrics

### 5.1 Days Sales Outstanding (DSO)
- **Formula**: $\left(\frac{\text{Trade Receivables}}{\text{Revenue from Operations}}\right) \times 365$
- **Interpretation**: Average collection period in days.

### 5.2 Days Sales of Inventory (DSI)
- **Formula**: $\left(\frac{\text{Inventories}}{\text{Cost of Goods Sold}}\right) \times 365$
- **Interpretation**: Average days required to convert raw materials into sales.

### 5.3 Days Payables Outstanding (DPO)
- **Formula**: $\left(\frac{\text{Trade Payables}}{\text{Cost of Goods Sold}}\right) \times 365$
- **Interpretation**: Average payment terms extended by suppliers.

### 5.4 Cash Conversion Cycle (CCC Days)
- **Formula**: $\text{DSO} + \text{DSI} - \text{DPO}$
- **Interpretation**: Net working capital cash absorption cycle in calendar days.

---

## 6. Cash Flow & Earnings Quality Metrics

### 6.1 Free Cash Flow to Firm (FCFF)
- **Formula**: $\text{Cash Flow from Operations (CFO)} - \text{Capital Expenditures (CapEx)}$
- **Significance**: Unlevered cash surplus generated for discretionary capital allocation.

### 6.2 Operating Cash Conversion Ratio
- **Formula**: $\left(\frac{\text{CFO}}{\text{PAT}}\right) \times 100$
- **Benchmark**: High Grade: $\ge 100\%$. Flags potential accrual distortions if $< 80\%$.
