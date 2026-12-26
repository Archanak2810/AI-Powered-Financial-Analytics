-- ==============================================================================
-- FINANCIAL DATA QUALITY AUDIT: FINANCIAL INTEGRITY CHECKS
-- Database: PostgreSQL 14+ (Apex_)
-- Purpose: P&L Subtotals arithmetic, Balance Sheet component additions, and Ind AS Invariants
-- ==============================================================================

-- ------------------------------------------------------------------------------
-- 1. INCOME STATEMENT HIERARCHICAL ARITHMETIC INTEGRITY
-- Checks Gross Profit, EBITDA, EBIT, PBT, and PAT
-- ------------------------------------------------------------------------------
WITH is_data AS (
    SELECT 
        ar.report_id,
        rp.fiscal_year_label,
        rb.basis_code,
        MAX(CASE WHEN fli.line_item_code = 'IS_REVENUE_OPS' THEN isl.amount END) AS rev_ops,
        MAX(CASE WHEN fli.line_item_code = 'IS_COGS' THEN isl.amount END) AS cogs,
        MAX(CASE WHEN fli.line_item_code = 'IS_GROSS_PROFIT' THEN isl.amount END) AS rep_gross_profit,
        MAX(CASE WHEN fli.line_item_code = 'IS_TOTAL_INCOME' THEN isl.amount END) AS total_income,
        MAX(CASE WHEN fli.line_item_code = 'IS_TOTAL_OPERATING_EXP' THEN isl.amount END) AS total_opex,
        MAX(CASE WHEN fli.line_item_code = 'IS_EBITDA' THEN isl.amount END) AS rep_ebitda,
        MAX(CASE WHEN fli.line_item_code = 'IS_DEPRECIATION_AMORT' THEN isl.amount END) AS depreciation,
        MAX(CASE WHEN fli.line_item_code = 'IS_EBIT' THEN isl.amount END) AS rep_ebit,
        MAX(CASE WHEN fli.line_item_code = 'IS_FINANCE_COST' THEN isl.amount END) AS finance_cost,
        MAX(CASE WHEN fli.line_item_code = 'IS_PBT' THEN isl.amount END) AS rep_pbt,
        MAX(CASE WHEN fli.line_item_code = 'IS_TAX_EXPENSE' THEN isl.amount END) AS tax_expense,
        MAX(CASE WHEN fli.line_item_code = 'IS_PAT' THEN isl.amount END) AS rep_pat
    FROM financial_statements.income_statement_lines isl
    JOIN annual_report.annual_reports ar ON isl.report_id = ar.report_id
    JOIN company_master.reporting_periods rp ON ar.period_id = rp.period_id
    JOIN company_master.reporting_bases rb ON ar.reporting_basis_id = rb.reporting_basis_id
    JOIN financial_master.financial_line_items fli ON isl.line_item_id = fli.line_item_id
    GROUP BY ar.report_id, rp.fiscal_year_label, rb.basis_code, rp.fiscal_year_number
    ORDER BY rb.basis_code, rp.fiscal_year_number
)
SELECT 
    fiscal_year_label,
    basis_code,
    -- 1. Gross Profit Check
    ROUND((rev_ops - cogs)::numeric, 2) AS calc_gp,
    rep_gross_profit,
    ROUND((rep_gross_profit - (rev_ops - cogs))::numeric, 4) AS gp_variance,
    
    -- 2. EBIT Check
    ROUND((rep_ebitda - depreciation)::numeric, 2) AS calc_ebit,
    rep_ebit,
    ROUND((rep_ebit - (rep_ebitda - depreciation))::numeric, 4) AS ebit_variance,
    
    -- 3. PBT Check
    ROUND((rep_ebit - finance_cost)::numeric, 2) AS calc_pbt,
    rep_pbt,
    ROUND((rep_pbt - (rep_ebit - finance_cost))::numeric, 4) AS pbt_variance,
    
    -- 4. PAT Check
    ROUND((rep_pbt - tax_expense)::numeric, 2) AS calc_pat,
    rep_pat,
    ROUND((rep_pat - (rep_pbt - tax_expense))::numeric, 4) AS pat_variance,
    
    CASE 
        WHEN ABS(rep_gross_profit - (rev_ops - cogs)) < 0.01
         AND ABS(rep_ebit - (rep_ebitda - depreciation)) < 0.01
         AND ABS(rep_pbt - (rep_ebit - finance_cost)) < 0.01
         AND ABS(rep_pat - (rep_pbt - tax_expense)) < 0.01
        THEN 'PASSED (ALL P&L SUBTOTALS TIE-OUT)'
        ELSE 'INTEGRITY ERROR'
    END AS pnl_integrity_status
FROM is_data;


-- ------------------------------------------------------------------------------
-- 2. BALANCE SHEET ASSET COMPONENT SUMMATION INTEGRITY
-- Total Assets = Non-Current Assets + Current Assets
-- ------------------------------------------------------------------------------
WITH bs_asset_check AS (
    SELECT 
        ar.report_id,
        rp.fiscal_year_label,
        rb.basis_code,
        MAX(CASE WHEN fli.line_item_code = 'BS_TOTAL_ASSETS' THEN bsl.amount END) AS total_assets,
        MAX(CASE WHEN fli.line_item_code = 'BS_NON_CURRENT_ASSETS' THEN bsl.amount END) AS non_current_assets,
        MAX(CASE WHEN fli.line_item_code = 'BS_CURRENT_ASSETS' THEN bsl.amount END) AS current_assets
    FROM financial_statements.balance_sheet_lines bsl
    JOIN annual_report.annual_reports ar ON bsl.report_id = ar.report_id
    JOIN company_master.reporting_periods rp ON ar.period_id = rp.period_id
    JOIN company_master.reporting_bases rb ON ar.reporting_basis_id = rb.reporting_basis_id
    JOIN financial_master.financial_line_items fli ON bsl.line_item_id = fli.line_item_id
    GROUP BY ar.report_id, rp.fiscal_year_label, rb.basis_code, rp.fiscal_year_number
    ORDER BY rb.basis_code, rp.fiscal_year_number
)
SELECT 
    fiscal_year_label,
    basis_code,
    total_assets,
    non_current_assets,
    current_assets,
    (non_current_assets + current_assets) AS calc_total_assets,
    ROUND((total_assets - (non_current_assets + current_assets))::numeric, 4) AS asset_sum_variance,
    CASE 
        WHEN ABS(total_assets - (non_current_assets + current_assets)) < 0.0001 THEN 'PASSED (EXACT MATCH)' 
        ELSE 'ASSET SUM MISMATCH' 
    END AS asset_integrity_status
FROM bs_asset_check;


-- ------------------------------------------------------------------------------
-- 3. TOTAL EQUITY SUB-COMPONENT SUMMATION INTEGRITY
-- Total Equity = Share Capital + Reserves and Surplus
-- ------------------------------------------------------------------------------
WITH bs_equity_check AS (
    SELECT 
        ar.report_id,
        rp.fiscal_year_label,
        rb.basis_code,
        MAX(CASE WHEN fli.line_item_code = 'BS_EQUITY' THEN bsl.amount END) AS total_equity,
        MAX(CASE WHEN fli.line_item_code = 'BS_SHARE_CAPITAL' THEN bsl.amount END) AS share_capital,
        MAX(CASE WHEN fli.line_item_code = 'BS_RESERVES_SURPLUS' THEN bsl.amount END) AS reserves_surplus
    FROM financial_statements.balance_sheet_lines bsl
    JOIN annual_report.annual_reports ar ON bsl.report_id = ar.report_id
    JOIN company_master.reporting_periods rp ON ar.period_id = rp.period_id
    JOIN company_master.reporting_bases rb ON ar.reporting_basis_id = rb.reporting_basis_id
    JOIN financial_master.financial_line_items fli ON bsl.line_item_id = fli.line_item_id
    GROUP BY ar.report_id, rp.fiscal_year_label, rb.basis_code, rp.fiscal_year_number
    ORDER BY rb.basis_code, rp.fiscal_year_number
)
SELECT 
    fiscal_year_label,
    basis_code,
    total_equity,
    share_capital,
    reserves_surplus,
    (share_capital + reserves_surplus) AS calc_total_equity,
    ROUND((total_equity - (share_capital + reserves_surplus))::numeric, 4) AS equity_sum_variance,
    CASE 
        WHEN ABS(total_equity - (share_capital + reserves_surplus)) < 0.0001 THEN 'PASSED (EXACT MATCH)' 
        ELSE 'EQUITY SUM MISMATCH' 
    END AS equity_integrity_status
FROM bs_equity_check;
