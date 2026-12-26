# Financial Data Quality Framework

## 1. Executive Quality Charter

The **Financial Data Quality Framework** establishes institutional standards for validating, reconciling, and verifying the financial integrity of financial statement data in the **Apex Mobility & Engineering Ltd.** database (`Apex_`).

In financial accounting, reporting accuracy is non-negotiable. This framework defines four distinct tiers of data verification required before any financial figure is rendered in analytical scorecards or executive dashboards.

---

## 2. The Four-Tier Audit Architecture

```
┌────────────────────────────────────────────────────────────────────────┐
│               TIER 1: RELATIONAL & SCHEMA INTEGRITY                    │
│   • DDL Data Types, Primary Keys, Foreign Keys, Unique Constraints     │
│   • Non-Null Validation & Orphaned Child Record Detection              │
├────────────────────────────────────────────────────────────────────────┤
│               TIER 2: FINANCIAL STATEMENT RECONCILIATION               │
│   • Balance Sheet Invariant: Total Assets = Total Liabilities + Equity │
│   • Cash Flow Tie-Out: Opening Cash + Net Δ Cash = Closing Cash        │
│   • Balance Sheet to Cash Flow Cash Equality Check                     │
├────────────────────────────────────────────────────────────────────────┤
│               TIER 3: ACCOUNTING INTEGRATION & ARITHMETIC              │
│   • P&L Subtotal Integrity: Gross Profit, EBITDA, EBIT, PBT, PAT       │
│   • Retained Earnings Roll-Forward: Prior Equity + PAT - Dividends     │
│   • Depreciation & Amortization Consistency (P&L to Cash Flow)         │
├────────────────────────────────────────────────────────────────────────┤
│               TIER 4: CROSS-PERIOD & BASIS CONSISTENCY                 │
│   • 5-Year Temporal Completeness (FY2021-22 to FY2025-26)              │
│   • Standalone vs. Consolidated Segment Entity Boundaries              │
│   • Currency (INR) and Presentation Unit (₹ Crores) Consistency        │
└────────────────────────────────────────────────────────────────────────┘
```

---

## 3. Tier 1: Relational & Schema Integrity

### Scope & Rules:
1. **Primary Key Uniqueness**: Every primary key (`annual_report_id`, `line_item_id`, `record_id`) must be strictly unique.
2. **Referential Integrity**: Every line item record in `financial_statements.*_lines` must join cleanly to an existing `annual_reports` header and `financial_line_items` definition.
3. **Nullability Checks**: Core financial identifiers and numeric amounts must have zero NULL values.

### Acceptance Criteria:
- Zero orphaned records across all 113 foreign keys.
- Zero duplicate records across composite primary keys (`(report_id, line_item_id)`).

---

## 4. Tier 2: Statement Reconciliation Invariants

### Invariant 1: Fundamental Balance Sheet Equation
$$\text{Total Assets} - (\text{Total Liabilities} + \text{Total Equity}) = 0.00$$
- **Threshold**: Absolute tolerance of $\le ₹0.0001$ Crore.
- **Scope**: All 10 annual reports (5 fiscal years $\times$ 2 reporting bases).

### Invariant 2: Cash Flow Statement Reconciled Closing Balance
$$\text{Net Change in Cash} + \text{Cash at Beginning of Year} = \text{Cash at End of Year}$$
- **Threshold**: Zero discrepancy.

### Invariant 3: Cash Flow to Balance Sheet Cash Alignment
$$\text{Closing Cash and Cash Equivalents (Cash Flow)} = \text{Cash and Cash Equivalents (Balance Sheet)}$$
- **Line Mapping**: `CF_CLOSING_CASH` must exactly equal `BS_CASH_EQUIV`.

---

## 5. Tier 3: Three-Statement Accounting Integration

### P&L Subtotal Hierarchy Verification:
1. **Gross Profit**:
   $$\text{Gross Profit} = \text{Revenue from Operations} - \text{Cost of Goods Sold}$$
2. **EBITDA**:
   $$\text{EBITDA} = \text{Total Income} - (\text{COGS} + \text{Employee Benefits} + \text{Other OpEx})$$
3. **EBIT**:
   $$\text{EBIT} = \text{EBITDA} - \text{Depreciation \& Amortization}$$
4. **Profit Before Tax (PBT)**:
   $$\text{PBT} = \text{EBIT} - \text{Finance Costs} \pm \text{Exceptional Items}$$
5. **Profit After Tax (PAT)**:
   $$\text{PAT} = \text{PBT} - \text{Tax Expense}$$

---

## 6. Tier 4: Cross-Period & Reporting Basis Validation

- **Temporal Completeness**: Complete 5-year longitudinal coverage without missing reporting intervals.
- **Reporting Basis Alignment**: Consolidated financial statements must strictly exceed or equal Standalone statements for Revenue, Assets, and Equity, reflecting the net positive contribution of subsidiary group entities (`Apex Precision Components Pvt Ltd` and `Apex E-Mobility Systems GmbH`).
- **Units**: All records must carry standardized `INR` currency codes and `CRORE` presentation unit descriptors.
