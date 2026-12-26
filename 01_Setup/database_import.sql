-- ==============================================================================
-- FINANCIAL INTELLIGENCE TERMINAL : CSV-TO-POSTGRESQL IMPORT SCRIPT
-- Company  : Apex Mobility & Engineering Ltd. (Synthetic Demonstration Dataset)
-- Database : PostgreSQL 14+ (Apex_)
-- Usage    : Run from the repository root directory:
--            psql -U postgres -d Apex_ -f 01_Setup/database_import.sql
-- ==============================================================================
-- Note: Populates the 27 active tables in foreign-key dependency order from
--       04_Dashboard/data/csv_data/<schema>/<table>.csv.
--       Unpopulated subledger tables (35 tables) have empty templates and are
--       handled gracefully by the dashboard as 'Disclosure Data Not Available'.
-- ==============================================================================

-- Ensure stage_4d3_opening_balance_schedule exists (added post-base DDL)
CREATE TABLE IF NOT EXISTS financial_statements.stage_4d3_opening_balance_schedule (
    opening_balance_id INTEGER PRIMARY KEY,
    fiscal_year_label TEXT NOT NULL,
    basis_code TEXT NOT NULL,
    line_item_id INTEGER NOT NULL REFERENCES financial_master.financial_line_items(line_item_id),
    line_item_code TEXT NOT NULL,
    standard_label TEXT NOT NULL,
    amount NUMERIC(18,2) NOT NULL,
    currency_code TEXT NOT NULL,
    presentation_unit TEXT NOT NULL,
    assumption_method TEXT,
    assumption_note TEXT,
    source_report_id INTEGER NOT NULL REFERENCES annual_report.annual_reports(report_id),
    data_origin TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- 1. Company Master
\copy company_master.currencies FROM '04_Dashboard/data/csv_data/company_master/currencies.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8');
\copy company_master.companies FROM '04_Dashboard/data/csv_data/company_master/companies.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8');
\copy company_master.reporting_bases FROM '04_Dashboard/data/csv_data/company_master/reporting_bases.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8');
\copy company_master.reporting_periods FROM '04_Dashboard/data/csv_data/company_master/reporting_periods.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8');
\copy company_master.dataset_metadata FROM '04_Dashboard/data/csv_data/company_master/dataset_metadata.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8');

-- 2. Financial Master
\copy financial_master.financial_line_items FROM '04_Dashboard/data/csv_data/financial_master/financial_line_items.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8');
\copy financial_master.classification_rules FROM '04_Dashboard/data/csv_data/financial_master/classification_rules.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8');
\copy financial_master.line_item_mappings FROM '04_Dashboard/data/csv_data/financial_master/line_item_mappings.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8');
\copy financial_master.metric_master FROM '04_Dashboard/data/csv_data/financial_master/metric_master.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8');

-- 3. Annual Report & Audit Metadata
\copy annual_report.source_documents FROM '04_Dashboard/data/csv_data/annual_report/source_documents.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8');
\copy annual_report.annual_reports FROM '04_Dashboard/data/csv_data/annual_report/annual_reports.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8');
\copy annual_report.annual_report_sections FROM '04_Dashboard/data/csv_data/annual_report/annual_report_sections.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8');
\copy annual_report.accounting_policies FROM '04_Dashboard/data/csv_data/annual_report/accounting_policies.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8');
\copy annual_report.audit_reports FROM '04_Dashboard/data/csv_data/annual_report/audit_reports.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8');

-- 4. Consolidation
\copy consolidation.group_entities FROM '04_Dashboard/data/csv_data/consolidation/group_entities.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8');
\copy consolidation.ownership_history FROM '04_Dashboard/data/csv_data/consolidation/ownership_history.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8');

-- 5. Core Financial Statements
\copy financial_statements.income_statement_lines FROM '04_Dashboard/data/csv_data/financial_statements/income_statement_lines.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8');
\copy financial_statements.balance_sheet_lines FROM '04_Dashboard/data/csv_data/financial_statements/balance_sheet_lines.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8');
\copy financial_statements.cash_flow_lines FROM '04_Dashboard/data/csv_data/financial_statements/cash_flow_lines.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8');
\copy financial_statements.stage_4d3_opening_balance_schedule FROM '04_Dashboard/data/csv_data/financial_statements/stage_4d3_opening_balance_schedule.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8');

-- 6. Domain Masters & Rules
\copy equity_esop.esop_schemes FROM '04_Dashboard/data/csv_data/equity_esop/esop_schemes.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8');
\copy fixed_assets.asset_classes FROM '04_Dashboard/data/csv_data/fixed_assets/asset_classes.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8');
\copy related_parties.related_party_master FROM '04_Dashboard/data/csv_data/related_parties/related_party_master.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8');
\copy segment_analysis.business_segments FROM '04_Dashboard/data/csv_data/segment_analysis/business_segments.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8');
\copy red_flag_analysis.red_flag_rules FROM '04_Dashboard/data/csv_data/red_flag_analysis/red_flag_rules.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8');
\copy synthetic_practice.practice_accounts FROM '04_Dashboard/data/csv_data/synthetic_practice/practice_accounts.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8');
\copy synthetic_practice.practice_scenarios FROM '04_Dashboard/data/csv_data/synthetic_practice/practice_scenarios.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8');
