-- ==============================================================================
-- FINANCIAL INTELLIGENCE TERMINAL : COMMON-SIZE ANALYSIS
-- Company  : Apex Mobility & Engineering Ltd. (synthetic demonstration company)
-- Database : PostgreSQL 14+  (database Apex_)
-- Generated: from scripts/build_kpi_sql.py - shared base CTE, identical methodology to
--            src/analytics/ratios.py (see 05_Documentation/kpi_dictionary.md)
-- Parameters (bind variables):
--     :basis_code  -> 'STANDALONE' | 'CONSOLIDATED' | NULL (both)
--     :fiscal_year -> e.g. 'FY2025-26' | NULL (all years)
-- psql example:
--     psql -d Apex_ -v basis_code="'STANDALONE'" -v fiscal_year="NULL" -f common_size_analysis.sql
-- Methodology:
--     * Flow-to-balance ratios use AVERAGE balances = (opening + closing) / 2.
--       Opening = prior-year closing; FY2021-22 opening taken from
--       financial_statements.stage_4d3_opening_balance_schedule (synthetic FY2020-21 closing).
--     * Gross Debt = LT borrowings + ST borrowings + lease liabilities (LT + ST).
--     * Capital Employed = Total Assets - Current Liabilities.
-- ==============================================================================
-- P&L items as % of revenue from operations; balance sheet items as % of total assets.
WITH params AS (
    SELECT CAST(:basis_code AS TEXT) AS basis_code,
           CAST(:fiscal_year AS TEXT) AS fiscal_year
),
statement_lines AS (
    SELECT report_id, line_item_id, amount FROM financial_statements.income_statement_lines
    UNION ALL
    SELECT report_id, line_item_id, amount FROM financial_statements.balance_sheet_lines
    UNION ALL
    SELECT report_id, line_item_id, amount FROM financial_statements.cash_flow_lines
),
tagged AS (
    SELECT rb.basis_code, rp.fiscal_year_label, rp.fiscal_year_number, fli.line_item_code, sl.amount
    FROM statement_lines sl
    JOIN annual_report.annual_reports ar          ON ar.report_id = sl.report_id
    JOIN company_master.reporting_periods rp      ON rp.period_id = ar.period_id
    JOIN company_master.reporting_bases rb        ON rb.reporting_basis_id = ar.reporting_basis_id
    JOIN financial_master.financial_line_items fli ON fli.line_item_id = sl.line_item_id
    CROSS JOIN params p
    WHERE rb.basis_code = COALESCE(p.basis_code, rb.basis_code)
),
wide AS (
    SELECT basis_code, fiscal_year_label, fiscal_year_number,
        SUM(CASE WHEN line_item_code = 'IS_REVENUE_OPS' THEN amount END) AS revenue,
        SUM(CASE WHEN line_item_code = 'IS_DOMESTIC_SALES' THEN amount END) AS domestic_sales,
        SUM(CASE WHEN line_item_code = 'IS_EXPORT_SALES' THEN amount END) AS export_sales,
        SUM(CASE WHEN line_item_code = 'IS_OTHER_OPERATING_INCOME' THEN amount END) AS other_operating_income,
        SUM(CASE WHEN line_item_code = 'IS_OTHER_INCOME' THEN amount END) AS other_income,
        SUM(CASE WHEN line_item_code = 'IS_TOTAL_INCOME' THEN amount END) AS total_income,
        SUM(CASE WHEN line_item_code = 'IS_COGS' THEN amount END) AS cogs,
        SUM(CASE WHEN line_item_code = 'IS_RAW_MATERIAL' THEN amount END) AS raw_material,
        SUM(CASE WHEN line_item_code = 'IS_EMPLOYEE_BENEFITS' THEN amount END) AS employee_benefits,
        SUM(CASE WHEN line_item_code = 'IS_POWER_FUEL' THEN amount END) AS power_fuel,
        SUM(CASE WHEN line_item_code = 'IS_MANUFACTURING_EXP' THEN amount END) AS manufacturing_exp,
        SUM(CASE WHEN line_item_code = 'IS_DEPRECIATION_AMORT' THEN amount END) AS depreciation,
        SUM(CASE WHEN line_item_code = 'IS_OTHER_OPERATING_EXP' THEN amount END) AS other_operating_exp,
        SUM(CASE WHEN line_item_code = 'IS_TOTAL_OPERATING_EXP' THEN amount END) AS total_operating_exp,
        SUM(CASE WHEN line_item_code = 'IS_GROSS_PROFIT' THEN amount END) AS gross_profit,
        SUM(CASE WHEN line_item_code = 'IS_EBITDA' THEN amount END) AS ebitda,
        SUM(CASE WHEN line_item_code = 'IS_EBIT' THEN amount END) AS ebit,
        SUM(CASE WHEN line_item_code = 'IS_FINANCE_COST' THEN amount END) AS finance_cost,
        SUM(CASE WHEN line_item_code = 'IS_EXCEPTIONAL_ITEMS' THEN amount END) AS exceptional_items,
        SUM(CASE WHEN line_item_code = 'IS_PBT' THEN amount END) AS pbt,
        SUM(CASE WHEN line_item_code = 'IS_TAX_EXPENSE' THEN amount END) AS tax_expense,
        SUM(CASE WHEN line_item_code = 'IS_PAT' THEN amount END) AS pat,
        SUM(CASE WHEN line_item_code = 'IS_EPS' THEN amount END) AS eps,
        SUM(CASE WHEN line_item_code = 'BS_TOTAL_ASSETS' THEN amount END) AS total_assets,
        SUM(CASE WHEN line_item_code = 'BS_NON_CURRENT_ASSETS' THEN amount END) AS non_current_assets,
        SUM(CASE WHEN line_item_code = 'BS_PPE' THEN amount END) AS ppe,
        SUM(CASE WHEN line_item_code = 'BS_CWIP' THEN amount END) AS cwip,
        SUM(CASE WHEN line_item_code = 'BS_INTANGIBLE_ASSETS' THEN amount END) AS intangibles,
        SUM(CASE WHEN line_item_code = 'BS_LONG_TERM_INVESTMENTS' THEN amount END) AS lt_investments,
        SUM(CASE WHEN line_item_code = 'BS_CURRENT_ASSETS' THEN amount END) AS current_assets,
        SUM(CASE WHEN line_item_code = 'BS_INVENTORY' THEN amount END) AS inventory,
        SUM(CASE WHEN line_item_code = 'BS_TRADE_RECEIVABLES' THEN amount END) AS receivables,
        SUM(CASE WHEN line_item_code = 'BS_CASH_EQUIV' THEN amount END) AS cash_equiv,
        SUM(CASE WHEN line_item_code = 'BS_OTHER_BANK_BALANCES' THEN amount END) AS other_bank,
        SUM(CASE WHEN line_item_code = 'BS_TOTAL_EQUITY_LIABILITIES' THEN amount END) AS total_equity_liabilities,
        SUM(CASE WHEN line_item_code = 'BS_EQUITY' THEN amount END) AS equity,
        SUM(CASE WHEN line_item_code = 'BS_SHARE_CAPITAL' THEN amount END) AS share_capital,
        SUM(CASE WHEN line_item_code = 'BS_RESERVES_SURPLUS' THEN amount END) AS reserves,
        SUM(CASE WHEN line_item_code = 'BS_NON_CURRENT_LIABILITIES' THEN amount END) AS non_current_liabilities,
        SUM(CASE WHEN line_item_code = 'BS_LONG_TERM_BORROWINGS' THEN amount END) AS lt_borrowings,
        SUM(CASE WHEN line_item_code = 'BS_LEASE_LIABILITIES_LT' THEN amount END) AS lease_lt,
        SUM(CASE WHEN line_item_code = 'BS_CURRENT_LIABILITIES' THEN amount END) AS current_liabilities,
        SUM(CASE WHEN line_item_code = 'BS_SHORT_TERM_BORROWINGS' THEN amount END) AS st_borrowings,
        SUM(CASE WHEN line_item_code = 'BS_TRADE_PAYABLES' THEN amount END) AS payables,
        SUM(CASE WHEN line_item_code = 'BS_LEASE_LIABILITIES_ST' THEN amount END) AS lease_st,
        SUM(CASE WHEN line_item_code = 'CF_NET_OPERATING' THEN amount END) AS cfo,
        SUM(CASE WHEN line_item_code = 'CF_NET_INVESTING' THEN amount END) AS cfi,
        SUM(CASE WHEN line_item_code = 'CF_NET_FINANCING' THEN amount END) AS cff,
        SUM(CASE WHEN line_item_code = 'CF_CAPEX' THEN amount END) AS capex,
        SUM(CASE WHEN line_item_code = 'CF_NET_CHANGE_CASH' THEN amount END) AS net_change_cash,
        SUM(CASE WHEN line_item_code = 'CF_OPENING_CASH' THEN amount END) AS opening_cash,
        SUM(CASE WHEN line_item_code = 'CF_CLOSING_CASH' THEN amount END) AS closing_cash,
        SUM(CASE WHEN line_item_code = 'CF_DEPRECIATION' THEN amount END) AS cf_depreciation,
        SUM(CASE WHEN line_item_code = 'CF_PROFIT_BEFORE_TAX' THEN amount END) AS cf_pbt,
        SUM(CASE WHEN line_item_code = 'CF_DIVIDENDS_PAID' THEN amount END) AS dividends_paid,
        SUM(CASE WHEN line_item_code = 'DISC_CONTINGENT_LIABILITIES' THEN amount END) AS disc_contingent_liabilities,
        SUM(CASE WHEN line_item_code = 'DISC_CAPEX_COMMITMENTS' THEN amount END) AS disc_capex_commitments,
        SUM(CASE WHEN line_item_code = 'DISC_RELATED_PARTY_TXN' THEN amount END) AS disc_related_party_txn,
        SUM(CASE WHEN line_item_code = 'DISC_ESOP_EXPENSE' THEN amount END) AS disc_esop_expense,
        SUM(CASE WHEN line_item_code = 'DISC_LEASE_EXPENSE' THEN amount END) AS disc_lease_expense
    FROM tagged
    GROUP BY basis_code, fiscal_year_label, fiscal_year_number
),
opening_schedule AS (
    SELECT basis_code,
        SUM(CASE WHEN line_item_code = 'BS_TOTAL_ASSETS' THEN amount END) AS open_total_assets,
        SUM(CASE WHEN line_item_code = 'BS_EQUITY' THEN amount END) AS open_equity,
        SUM(CASE WHEN line_item_code = 'BS_INVENTORY' THEN amount END) AS open_inventory,
        SUM(CASE WHEN line_item_code = 'BS_TRADE_RECEIVABLES' THEN amount END) AS open_receivables,
        SUM(CASE WHEN line_item_code = 'BS_TRADE_PAYABLES' THEN amount END) AS open_payables,
        SUM(CASE WHEN line_item_code = 'BS_CURRENT_LIABILITIES' THEN amount END) AS open_current_liabilities
    FROM financial_statements.stage_4d3_opening_balance_schedule
    GROUP BY basis_code
),
base AS (
    SELECT w.*,
        COALESCE(w.lt_borrowings,0) + COALESCE(w.st_borrowings,0) + COALESCE(w.lease_lt,0) + COALESCE(w.lease_st,0) AS gross_debt,
        COALESCE(w.cash_equiv,0) + COALESCE(w.other_bank,0) AS cash_total,
        LAG(w.revenue) OVER (PARTITION BY w.basis_code ORDER BY w.fiscal_year_number) AS prev_revenue,
        LAG(w.pat)     OVER (PARTITION BY w.basis_code ORDER BY w.fiscal_year_number) AS prev_pat,
        LAG(w.ebitda)  OVER (PARTITION BY w.basis_code ORDER BY w.fiscal_year_number) AS prev_ebitda,
        COALESCE(LAG(w.total_assets) OVER (PARTITION BY w.basis_code ORDER BY w.fiscal_year_number), o.open_total_assets, w.total_assets) AS opening_total_assets,
        COALESCE(LAG(w.equity) OVER (PARTITION BY w.basis_code ORDER BY w.fiscal_year_number), o.open_equity, w.equity) AS opening_equity,
        COALESCE(LAG(w.inventory) OVER (PARTITION BY w.basis_code ORDER BY w.fiscal_year_number), o.open_inventory, w.inventory) AS opening_inventory,
        COALESCE(LAG(w.receivables) OVER (PARTITION BY w.basis_code ORDER BY w.fiscal_year_number), o.open_receivables, w.receivables) AS opening_receivables,
        COALESCE(LAG(w.payables) OVER (PARTITION BY w.basis_code ORDER BY w.fiscal_year_number), o.open_payables, w.payables) AS opening_payables,
        COALESCE(LAG(w.current_liabilities) OVER (PARTITION BY w.basis_code ORDER BY w.fiscal_year_number), o.open_current_liabilities, w.current_liabilities) AS opening_current_liabilities
    FROM wide w
    LEFT JOIN opening_schedule o ON o.basis_code = w.basis_code
),
kpi AS (
    SELECT b.*,
        (b.total_assets + b.opening_total_assets) / 2.0 AS avg_total_assets,
        (b.equity + b.opening_equity) / 2.0 AS avg_equity,
        (b.inventory + b.opening_inventory) / 2.0 AS avg_inventory,
        (b.receivables + b.opening_receivables) / 2.0 AS avg_receivables,
        (b.payables + b.opening_payables) / 2.0 AS avg_payables,
        ((b.total_assets - b.current_liabilities) + (b.opening_total_assets - b.opening_current_liabilities)) / 2.0 AS avg_capital_employed,
        b.gross_debt - b.cash_total AS net_debt,
        b.cfo - ABS(b.capex) AS free_cash_flow
    FROM base b
)
SELECT
    k.basis_code AS reporting_basis,
    k.fiscal_year_label AS fiscal_year,
    ROUND((k.cogs * 100.0 / NULLIF(k.revenue, 0))::numeric, 4) AS cogs_pct_revenue,
    ROUND((k.employee_benefits * 100.0 / NULLIF(k.revenue, 0))::numeric, 4) AS employee_benefits_pct_revenue,
    ROUND((k.power_fuel * 100.0 / NULLIF(k.revenue, 0))::numeric, 4) AS power_fuel_pct_revenue,
    ROUND((k.manufacturing_exp * 100.0 / NULLIF(k.revenue, 0))::numeric, 4) AS manufacturing_exp_pct_revenue,
    ROUND((k.other_operating_exp * 100.0 / NULLIF(k.revenue, 0))::numeric, 4) AS other_operating_exp_pct_revenue,
    ROUND((k.gross_profit * 100.0 / NULLIF(k.revenue, 0))::numeric, 4) AS gross_profit_pct_revenue,
    ROUND((k.ebitda * 100.0 / NULLIF(k.revenue, 0))::numeric, 4) AS ebitda_pct_revenue,
    ROUND((k.depreciation * 100.0 / NULLIF(k.revenue, 0))::numeric, 4) AS depreciation_pct_revenue,
    ROUND((k.ebit * 100.0 / NULLIF(k.revenue, 0))::numeric, 4) AS ebit_pct_revenue,
    ROUND((k.finance_cost * 100.0 / NULLIF(k.revenue, 0))::numeric, 4) AS finance_cost_pct_revenue,
    ROUND((k.pbt * 100.0 / NULLIF(k.revenue, 0))::numeric, 4) AS pbt_pct_revenue,
    ROUND((k.tax_expense * 100.0 / NULLIF(k.revenue, 0))::numeric, 4) AS tax_expense_pct_revenue,
    ROUND((k.pat * 100.0 / NULLIF(k.revenue, 0))::numeric, 4) AS pat_pct_revenue,
    ROUND((k.ppe * 100.0 / NULLIF(k.total_assets, 0))::numeric, 4) AS ppe_pct_assets,
    ROUND((k.cwip * 100.0 / NULLIF(k.total_assets, 0))::numeric, 4) AS cwip_pct_assets,
    ROUND((k.intangibles * 100.0 / NULLIF(k.total_assets, 0))::numeric, 4) AS intangibles_pct_assets,
    ROUND((k.lt_investments * 100.0 / NULLIF(k.total_assets, 0))::numeric, 4) AS lt_investments_pct_assets,
    ROUND((k.inventory * 100.0 / NULLIF(k.total_assets, 0))::numeric, 4) AS inventory_pct_assets,
    ROUND((k.receivables * 100.0 / NULLIF(k.total_assets, 0))::numeric, 4) AS receivables_pct_assets,
    ROUND((k.cash_equiv * 100.0 / NULLIF(k.total_assets, 0))::numeric, 4) AS cash_equiv_pct_assets,
    ROUND((k.equity * 100.0 / NULLIF(k.total_assets, 0))::numeric, 4) AS equity_pct_assets,
    ROUND((k.lt_borrowings * 100.0 / NULLIF(k.total_assets, 0))::numeric, 4) AS lt_borrowings_pct_assets,
    ROUND((k.lease_lt * 100.0 / NULLIF(k.total_assets, 0))::numeric, 4) AS lease_lt_pct_assets,
    ROUND((k.current_liabilities * 100.0 / NULLIF(k.total_assets, 0))::numeric, 4) AS current_liabilities_pct_assets,
    ROUND((k.payables * 100.0 / NULLIF(k.total_assets, 0))::numeric, 4) AS payables_pct_assets
FROM kpi k
CROSS JOIN params p
WHERE k.fiscal_year_label = COALESCE(p.fiscal_year, k.fiscal_year_label)
ORDER BY k.basis_code, k.fiscal_year_number;
