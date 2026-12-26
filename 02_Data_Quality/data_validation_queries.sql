-- ==============================================================================
-- FINANCIAL DATA QUALITY AUDIT: VALIDATION QUERIES
-- Database: PostgreSQL 14+ (Apex_)
-- Purpose: Schema verification, null value audits, uniqueness, and completeness
-- ==============================================================================

-- ------------------------------------------------------------------------------
-- 1. NULL VALUE AUDIT: Mandatory Columns Across Financial Line Item Tables
-- ------------------------------------------------------------------------------
SELECT 
    'income_statement_lines' AS table_name,
    COUNT(*) AS total_rows,
    SUM(CASE WHEN report_id IS NULL THEN 1 ELSE 0 END) AS null_report_ids,
    SUM(CASE WHEN line_item_id IS NULL THEN 1 ELSE 0 END) AS null_line_item_ids,
    SUM(CASE WHEN amount IS NULL THEN 1 ELSE 0 END) AS null_amounts
FROM financial_statements.income_statement_lines

UNION ALL

SELECT 
    'balance_sheet_lines' AS table_name,
    COUNT(*) AS total_rows,
    SUM(CASE WHEN report_id IS NULL THEN 1 ELSE 0 END) AS null_report_ids,
    SUM(CASE WHEN line_item_id IS NULL THEN 1 ELSE 0 END) AS null_line_item_ids,
    SUM(CASE WHEN amount IS NULL THEN 1 ELSE 0 END) AS null_amounts
FROM financial_statements.balance_sheet_lines

UNION ALL

SELECT 
    'cash_flow_lines' AS table_name,
    COUNT(*) AS total_rows,
    SUM(CASE WHEN report_id IS NULL THEN 1 ELSE 0 END) AS null_report_ids,
    SUM(CASE WHEN line_item_id IS NULL THEN 1 ELSE 0 END) AS null_line_item_ids,
    SUM(CASE WHEN amount IS NULL THEN 1 ELSE 0 END) AS null_amounts
FROM financial_statements.cash_flow_lines;


-- ------------------------------------------------------------------------------
-- 2. DUPLICATE RECORD DETECTION: Composite Key Verification
-- ------------------------------------------------------------------------------
SELECT 
    'income_statement_lines' AS statement_type,
    report_id,
    line_item_id,
    COUNT(*) AS duplicate_occurrences
FROM financial_statements.income_statement_lines
GROUP BY report_id, line_item_id
HAVING COUNT(*) > 1

UNION ALL

SELECT 
    'balance_sheet_lines' AS statement_type,
    report_id,
    line_item_id,
    COUNT(*) AS duplicate_occurrences
FROM financial_statements.balance_sheet_lines
GROUP BY report_id, line_item_id
HAVING COUNT(*) > 1

UNION ALL

SELECT 
    'cash_flow_lines' AS statement_type,
    report_id,
    line_item_id,
    COUNT(*) AS duplicate_occurrences
FROM financial_statements.cash_flow_lines
GROUP BY report_id, line_item_id
HAVING COUNT(*) > 1;


-- ------------------------------------------------------------------------------
-- 3. REFERENTIAL INTEGRITY AUDIT: Orphan Child Records
-- ------------------------------------------------------------------------------
-- Detect orphaned line items with invalid report_id
SELECT 'Orphaned IS lines' AS check_name, COUNT(*) AS orphaned_count
FROM financial_statements.income_statement_lines isl
LEFT JOIN annual_report.annual_reports ar ON isl.report_id = ar.report_id
WHERE ar.report_id IS NULL

UNION ALL

SELECT 'Orphaned BS lines' AS check_name, COUNT(*) AS orphaned_count
FROM financial_statements.balance_sheet_lines bsl
LEFT JOIN annual_report.annual_reports ar ON bsl.report_id = ar.report_id
WHERE ar.report_id IS NULL

UNION ALL

SELECT 'Orphaned CF lines' AS check_name, COUNT(*) AS orphaned_count
FROM financial_statements.cash_flow_lines cfl
LEFT JOIN annual_report.annual_reports ar ON cfl.report_id = ar.report_id
WHERE ar.report_id IS NULL;


-- ------------------------------------------------------------------------------
-- 4. LINE ITEM COMPLETENESS AUDIT: Expected Lines per Report
-- ------------------------------------------------------------------------------
-- Expecting 25 IS lines, 29 BS lines, 16 CF lines per annual report
SELECT 
    ar.report_id,
    rp.fiscal_year_label,
    rb.basis_code,
    COUNT(DISTINCT isl.line_item_id) AS is_lines_count,
    COUNT(DISTINCT bsl.line_item_id) AS bs_lines_count,
    COUNT(DISTINCT cfl.line_item_id) AS cf_lines_count,
    CASE 
        WHEN COUNT(DISTINCT isl.line_item_id) = 25 
         AND COUNT(DISTINCT bsl.line_item_id) = 29 
         AND COUNT(DISTINCT cfl.line_item_id) = 16 
        THEN 'COMPLETE (70 Lines)' 
        ELSE 'INCOMPLETE' 
    END AS completeness_status
FROM annual_report.annual_reports ar
JOIN company_master.reporting_periods rp ON ar.period_id = rp.period_id
JOIN company_master.reporting_bases rb ON ar.reporting_basis_id = rb.reporting_basis_id
LEFT JOIN financial_statements.income_statement_lines isl ON ar.report_id = isl.report_id
LEFT JOIN financial_statements.balance_sheet_lines bsl ON ar.report_id = bsl.report_id
LEFT JOIN financial_statements.cash_flow_lines cfl ON ar.report_id = cfl.report_id
GROUP BY ar.report_id, rp.fiscal_year_label, rb.basis_code, rp.fiscal_year_number
ORDER BY rb.basis_code, rp.fiscal_year_number;
