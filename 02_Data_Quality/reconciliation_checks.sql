-- ==============================================================================
-- FINANCIAL DATA QUALITY AUDIT: RECONCILIATION CHECKS
-- Database: PostgreSQL 14+ (Apex_)
-- Purpose: Balance Sheet equilibrium, Cash Flow roll-forward, and Statement Tie-outs
-- ==============================================================================

-- ------------------------------------------------------------------------------
-- 1. BALANCE SHEET RECONCILIATION: Assets = Liabilities + Equity
-- Tolerance: Zero variance (Exact tie-out)
-- ------------------------------------------------------------------------------
WITH bs_summary AS (
    SELECT 
        ar.report_id,
        rp.fiscal_year_label,
        rb.basis_code,
        MAX(CASE WHEN fli.line_item_code = 'BS_TOTAL_ASSETS' THEN bsl.amount END) AS total_assets,
        MAX(CASE WHEN fli.line_item_code = 'BS_TOTAL_EQUITY_LIABILITIES' THEN bsl.amount END) AS total_equity_liabilities,
        MAX(CASE WHEN fli.line_item_code = 'BS_EQUITY' THEN bsl.amount END) AS total_equity,
        MAX(CASE WHEN fli.line_item_code = 'BS_NON_CURRENT_LIABILITIES' THEN bsl.amount END) AS non_current_liabilities,
        MAX(CASE WHEN fli.line_item_code = 'BS_CURRENT_LIABILITIES' THEN bsl.amount END) AS current_liabilities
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
    total_equity_liabilities,
    (total_equity + non_current_liabilities + current_liabilities) AS computed_liabilities_and_equity,
    ROUND((total_assets - total_equity_liabilities)::numeric, 4) AS reported_variance,
    ROUND((total_assets - (total_equity + non_current_liabilities + current_liabilities))::numeric, 4) AS structural_variance,
    CASE 
        WHEN ABS(total_assets - total_equity_liabilities) < 0.0001 THEN 'PASSED (BALANCED)' 
        ELSE 'RECONCILIATION FAILED' 
    END AS reconciliation_status
FROM bs_summary;


-- ------------------------------------------------------------------------------
-- 2. CASH FLOW RECONCILIATION: Opening Cash + Net Change = Closing Cash
-- ------------------------------------------------------------------------------
WITH cf_summary AS (
    SELECT 
        ar.report_id,
        rp.fiscal_year_label,
        rb.basis_code,
        MAX(CASE WHEN fli.line_item_code = 'CF_OPENING_CASH' THEN cfl.amount END) AS opening_cash,
        MAX(CASE WHEN fli.line_item_code = 'CF_NET_CHANGE_CASH' THEN cfl.amount END) AS net_change_cash,
        MAX(CASE WHEN fli.line_item_code = 'CF_CLOSING_CASH' THEN cfl.amount END) AS closing_cash
    FROM financial_statements.cash_flow_lines cfl
    JOIN annual_report.annual_reports ar ON cfl.report_id = ar.report_id
    JOIN company_master.reporting_periods rp ON ar.period_id = rp.period_id
    JOIN company_master.reporting_bases rb ON ar.reporting_basis_id = rb.reporting_basis_id
    JOIN financial_master.financial_line_items fli ON cfl.line_item_id = fli.line_item_id
    GROUP BY ar.report_id, rp.fiscal_year_label, rb.basis_code, rp.fiscal_year_number
    ORDER BY rb.basis_code, rp.fiscal_year_number
)
SELECT 
    fiscal_year_label,
    basis_code,
    opening_cash,
    net_change_cash,
    (opening_cash + net_change_cash) AS computed_closing_cash,
    closing_cash AS reported_closing_cash,
    ROUND(((opening_cash + net_change_cash) - closing_cash)::numeric, 4) AS roll_forward_variance,
    CASE 
        WHEN ABS((opening_cash + net_change_cash) - closing_cash) < 0.0001 THEN 'PASSED (RECONCILED)' 
        ELSE 'TIE-OUT ERROR' 
    END AS cash_flow_audit_status
FROM cf_summary;


-- ------------------------------------------------------------------------------
-- 3. CROSS-STATEMENT TIE-OUT: Cash Flow Closing Cash vs Balance Sheet Cash
-- ------------------------------------------------------------------------------
SELECT 
    rp.fiscal_year_label,
    rb.basis_code,
    cfl.amount AS cf_closing_cash,
    bsl.amount AS bs_cash_and_equivalents,
    ROUND((cfl.amount - bsl.amount)::numeric, 4) AS inter_statement_variance,
    CASE 
        WHEN ABS(cfl.amount - bsl.amount) < 0.0001 THEN 'PERFECT MATCH (100% RECONCILED)' 
        ELSE 'MISMATCH DETECTED' 
    END AS integration_audit_status
FROM annual_report.annual_reports ar
JOIN company_master.reporting_periods rp ON ar.period_id = rp.period_id
JOIN company_master.reporting_bases rb ON ar.reporting_basis_id = rb.reporting_basis_id
JOIN financial_statements.cash_flow_lines cfl ON ar.report_id = cfl.report_id
JOIN financial_master.financial_line_items fli_cf ON cfl.line_item_id = fli_cf.line_item_id AND fli_cf.line_item_code = 'CF_CLOSING_CASH'
JOIN financial_statements.balance_sheet_lines bsl ON ar.report_id = bsl.report_id
JOIN financial_master.financial_line_items fli_bs ON bsl.line_item_id = fli_bs.line_item_id AND fli_bs.line_item_code = 'BS_CASH_EQUIV'
ORDER BY rb.basis_code, rp.fiscal_year_number;
