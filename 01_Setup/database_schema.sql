-- Generic Synthetic Financial Statement Analysis Database
-- PostgreSQL 15+
-- All company financial statements and disclosures in this database are fictional synthetic data.
-- Reporting basis values: STANDALONE / CONSOLIDATED.
-- Reporting layer records are synthetic annual-report-style records; no real company figures are stored.
-- Never populate this database with confidential or real-company financial figures.

CREATE SCHEMA IF NOT EXISTS company_master;
CREATE SCHEMA IF NOT EXISTS annual_report;
CREATE SCHEMA IF NOT EXISTS financial_master;
CREATE SCHEMA IF NOT EXISTS financial_statements;
CREATE SCHEMA IF NOT EXISTS working_capital;
CREATE SCHEMA IF NOT EXISTS fixed_assets;
CREATE SCHEMA IF NOT EXISTS equity_esop;
CREATE SCHEMA IF NOT EXISTS debt_finance;
CREATE SCHEMA IF NOT EXISTS leases_derivatives;
CREATE SCHEMA IF NOT EXISTS related_parties;
CREATE SCHEMA IF NOT EXISTS consolidation;
CREATE SCHEMA IF NOT EXISTS segment_analysis;
CREATE SCHEMA IF NOT EXISTS financial_metrics;
CREATE SCHEMA IF NOT EXISTS red_flag_analysis;
CREATE SCHEMA IF NOT EXISTS synthetic_practice;

CREATE TABLE company_master.companies (
    company_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    company_code VARCHAR(40) NOT NULL UNIQUE,
    company_name VARCHAR(200) NOT NULL,
    legal_name VARCHAR(250) NOT NULL,
    fictional_company_flag BOOLEAN NOT NULL DEFAULT TRUE CHECK (fictional_company_flag = TRUE),
    business_model VARCHAR(150) NOT NULL,
    industry_name VARCHAR(150),
    sector_name VARCHAR(150),
    registered_country CHAR(2) NOT NULL DEFAULT 'IN',
    functional_currency CHAR(3) NOT NULL DEFAULT 'INR',
    company_description TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE company_master.reporting_periods (
    period_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    company_id BIGINT NOT NULL REFERENCES company_master.companies(company_id),
    fiscal_year_label VARCHAR(12) NOT NULL,
    period_start DATE NOT NULL,
    period_end DATE NOT NULL,
    fiscal_year_number SMALLINT NOT NULL,
    CONSTRAINT uq_company_fy UNIQUE(company_id, fiscal_year_label),
    CONSTRAINT ck_period_dates CHECK(period_start < period_end)
);

CREATE TABLE company_master.reporting_bases (
    reporting_basis_id SMALLINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    basis_code VARCHAR(20) NOT NULL UNIQUE,
    basis_name VARCHAR(80) NOT NULL,
    description TEXT
);

CREATE TABLE company_master.currencies (
    currency_code CHAR(3) PRIMARY KEY,
    currency_name VARCHAR(80) NOT NULL,
    minor_unit SMALLINT NOT NULL DEFAULT 2 CHECK(minor_unit BETWEEN 0 AND 4)
);

CREATE TABLE company_master.dataset_metadata (
    dataset_metadata_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    dataset_name VARCHAR(200) NOT NULL,
    dataset_version VARCHAR(30) NOT NULL,
    dataset_description TEXT,
    generation_method VARCHAR(100) NOT NULL,
    random_seed BIGINT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    approved_status VARCHAR(20) NOT NULL DEFAULT 'DRAFT'
      CHECK(approved_status IN ('DRAFT','REVIEWED','APPROVED')),
    CONSTRAINT uq_dataset_version UNIQUE(dataset_name, dataset_version)
);

CREATE TABLE annual_report.annual_reports (
    report_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    period_id BIGINT NOT NULL REFERENCES company_master.reporting_periods(period_id),
    reporting_basis_id SMALLINT NOT NULL REFERENCES company_master.reporting_bases(reporting_basis_id),
    report_title VARCHAR(300) NOT NULL,
    publication_date DATE,
    report_url TEXT,
    source_file_name VARCHAR(300),
    reporting_currency CHAR(3) NOT NULL REFERENCES company_master.currencies(currency_code),
    presentation_unit VARCHAR(30) NOT NULL,
    accounting_framework VARCHAR(50),
    data_origin VARCHAR(20) NOT NULL DEFAULT 'SYNTHETIC'
      CHECK(data_origin = 'SYNTHETIC'),
    generated_dataset_version VARCHAR(30) NOT NULL DEFAULT '1.0',
    generation_run_code VARCHAR(60),
    extraction_status VARCHAR(20) NOT NULL DEFAULT 'PENDING'
       CHECK(extraction_status IN ('PENDING','IN_PROGRESS','EXTRACTED','VALIDATED','REJECTED')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT uq_report_period_basis UNIQUE(period_id, reporting_basis_id)
);

CREATE TABLE annual_report.source_documents (
    source_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    report_id BIGINT NOT NULL REFERENCES annual_report.annual_reports(report_id) ON DELETE CASCADE,
    document_type VARCHAR(40) NOT NULL,
    document_title VARCHAR(300),
    source_url TEXT,
    local_file_path TEXT,
    page_number INTEGER,
    printed_page_label VARCHAR(30),
    section_heading VARCHAR(300),
    excerpt_reference TEXT,
    document_origin VARCHAR(20) NOT NULL DEFAULT 'SYNTHETIC'
      CHECK(document_origin = 'SYNTHETIC'),
    accessed_at TIMESTAMPTZ,
    CONSTRAINT ck_source_page CHECK(page_number IS NULL OR page_number > 0)
);

CREATE TABLE annual_report.audit_reports (
    audit_report_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    report_id BIGINT NOT NULL REFERENCES annual_report.annual_reports(report_id) ON DELETE CASCADE,
    auditor_name VARCHAR(250),
    audit_opinion VARCHAR(40),
    emphasis_of_matter TEXT,
    key_audit_matters TEXT,
    qualification_details TEXT,
    going_concern_observation TEXT,
    source_id BIGINT REFERENCES annual_report.source_documents(source_id)
);

CREATE TABLE annual_report.accounting_policies (
    policy_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    report_id BIGINT NOT NULL REFERENCES annual_report.annual_reports(report_id) ON DELETE CASCADE,
    policy_area VARCHAR(150) NOT NULL,
    policy_title VARCHAR(300) NOT NULL,
    policy_description TEXT,
    change_from_prior_year BOOLEAN,
    impact_amount NUMERIC(20,2),
    source_id BIGINT REFERENCES annual_report.source_documents(source_id)
);

CREATE TABLE annual_report.annual_report_sections (
    section_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    report_id BIGINT NOT NULL REFERENCES annual_report.annual_reports(report_id) ON DELETE CASCADE,
    section_code VARCHAR(50) NOT NULL,
    section_title VARCHAR(300) NOT NULL,
    start_page INTEGER,
    end_page INTEGER,
    source_id BIGINT REFERENCES annual_report.source_documents(source_id),
    CONSTRAINT uq_report_section UNIQUE(report_id, section_code)
);

CREATE TABLE financial_master.financial_line_items (
    line_item_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    line_item_code VARCHAR(100) NOT NULL UNIQUE,
    standard_label VARCHAR(250) NOT NULL,
    statement_type VARCHAR(30) NOT NULL
      CHECK(statement_type IN ('INCOME_STATEMENT','BALANCE_SHEET','CASH_FLOW','EQUITY','DISCLOSURE')),
    parent_line_item_id BIGINT REFERENCES financial_master.financial_line_items(line_item_id),
    reporting_class VARCHAR(80),
    normal_balance VARCHAR(10) CHECK(normal_balance IN ('DEBIT','CREDIT','NEUTRAL')),
    is_total_line BOOLEAN NOT NULL DEFAULT FALSE,
    is_key_metric BOOLEAN NOT NULL DEFAULT FALSE,
    description TEXT
);

CREATE TABLE financial_master.line_item_mappings (
    mapping_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    report_id BIGINT NOT NULL REFERENCES annual_report.annual_reports(report_id) ON DELETE CASCADE,
    line_item_id BIGINT NOT NULL REFERENCES financial_master.financial_line_items(line_item_id),
    reported_label VARCHAR(300) NOT NULL,
    note_reference VARCHAR(50),
    mapping_confidence NUMERIC(5,2) CHECK(mapping_confidence BETWEEN 0 AND 100),
    mapping_rationale TEXT,
    CONSTRAINT uq_report_reported_label UNIQUE(report_id, reported_label)
);

CREATE TABLE financial_master.metric_master (
    metric_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    metric_code VARCHAR(100) NOT NULL UNIQUE,
    metric_name VARCHAR(200) NOT NULL,
    metric_category VARCHAR(80) NOT NULL,
    formula_text TEXT NOT NULL,
    numerator_definition TEXT,
    denominator_definition TEXT,
    unit_of_measure VARCHAR(30),
    interpretation_guidance TEXT,
    applicable_business_type VARCHAR(80),
    requires_average_balance BOOLEAN NOT NULL DEFAULT FALSE
);

CREATE TABLE financial_master.classification_rules (
    classification_rule_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    line_item_id BIGINT NOT NULL REFERENCES financial_master.financial_line_items(line_item_id),
    classification_name VARCHAR(100) NOT NULL,
    valid_from DATE,
    valid_to DATE,
    rationale TEXT NOT NULL,
    CONSTRAINT ck_classification_dates CHECK(valid_to IS NULL OR valid_from IS NULL OR valid_to >= valid_from)
);

CREATE TABLE financial_statements.income_statement_lines (
    income_line_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    report_id BIGINT NOT NULL REFERENCES annual_report.annual_reports(report_id) ON DELETE CASCADE,
    line_item_id BIGINT NOT NULL REFERENCES financial_master.financial_line_items(line_item_id),
    reported_label VARCHAR(300) NOT NULL,
    amount NUMERIC(22,2) NOT NULL,
    currency_code CHAR(3) NOT NULL REFERENCES company_master.currencies(currency_code),
    presentation_unit VARCHAR(30) NOT NULL,
    source_id BIGINT REFERENCES annual_report.source_documents(source_id),
    note_reference VARCHAR(50),
    comparative_year_flag BOOLEAN NOT NULL DEFAULT FALSE,
    extraction_note TEXT,
    CONSTRAINT uq_income_line UNIQUE(report_id, line_item_id, reported_label)
);

CREATE TABLE financial_statements.balance_sheet_lines (
    balance_line_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    report_id BIGINT NOT NULL REFERENCES annual_report.annual_reports(report_id) ON DELETE CASCADE,
    line_item_id BIGINT NOT NULL REFERENCES financial_master.financial_line_items(line_item_id),
    reported_label VARCHAR(300) NOT NULL,
    amount NUMERIC(22,2) NOT NULL,
    currency_code CHAR(3) NOT NULL REFERENCES company_master.currencies(currency_code),
    presentation_unit VARCHAR(30) NOT NULL,
    balance_date DATE NOT NULL,
    source_id BIGINT REFERENCES annual_report.source_documents(source_id),
    note_reference VARCHAR(50),
    extraction_note TEXT,
    CONSTRAINT uq_balance_line UNIQUE(report_id, line_item_id, balance_date, reported_label)
);

CREATE TABLE financial_statements.cash_flow_lines (
    cash_flow_line_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    report_id BIGINT NOT NULL REFERENCES annual_report.annual_reports(report_id) ON DELETE CASCADE,
    line_item_id BIGINT NOT NULL REFERENCES financial_master.financial_line_items(line_item_id),
    activity_type VARCHAR(20) NOT NULL CHECK(activity_type IN ('OPERATING','INVESTING','FINANCING','RECONCILIATION')),
    reported_label VARCHAR(300) NOT NULL,
    amount NUMERIC(22,2) NOT NULL,
    currency_code CHAR(3) NOT NULL REFERENCES company_master.currencies(currency_code),
    presentation_unit VARCHAR(30) NOT NULL,
    source_id BIGINT REFERENCES annual_report.source_documents(source_id),
    note_reference VARCHAR(50),
    CONSTRAINT uq_cash_flow_line UNIQUE(report_id, line_item_id, activity_type, reported_label)
);

CREATE TABLE financial_statements.equity_movement_lines (
    equity_movement_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    report_id BIGINT NOT NULL REFERENCES annual_report.annual_reports(report_id) ON DELETE CASCADE,
    equity_component VARCHAR(150) NOT NULL,
    movement_type VARCHAR(100) NOT NULL,
    opening_amount NUMERIC(22,2),
    movement_amount NUMERIC(22,2),
    closing_amount NUMERIC(22,2),
    source_id BIGINT REFERENCES annual_report.source_documents(source_id),
    note_reference VARCHAR(50)
);

CREATE TABLE financial_statements.analytical_reclassifications (
    reclassification_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    report_id BIGINT NOT NULL REFERENCES annual_report.annual_reports(report_id) ON DELETE CASCADE,
    source_line_item_id BIGINT NOT NULL REFERENCES financial_master.financial_line_items(line_item_id),
    target_line_item_id BIGINT NOT NULL REFERENCES financial_master.financial_line_items(line_item_id),
    amount NUMERIC(22,2) NOT NULL,
    rationale TEXT NOT NULL,
    prepared_by VARCHAR(120),
    approved_status VARCHAR(20) NOT NULL DEFAULT 'DRAFT'
      CHECK(approved_status IN ('DRAFT','REVIEWED','APPROVED'))
);

CREATE TABLE working_capital.working_capital_details (
    wc_detail_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    report_id BIGINT NOT NULL REFERENCES annual_report.annual_reports(report_id) ON DELETE CASCADE,
    item_category VARCHAR(80) NOT NULL,
    item_name VARCHAR(200) NOT NULL,
    gross_amount NUMERIC(22,2),
    allowance_amount NUMERIC(22,2),
    net_amount NUMERIC(22,2),
    current_noncurrent VARCHAR(15) CHECK(current_noncurrent IN ('CURRENT','NON_CURRENT')),
    operating_classification VARCHAR(30) CHECK(operating_classification IN ('OPERATING','FINANCIAL','NON_OPERATING','UNCLASSIFIED')),
    source_id BIGINT REFERENCES annual_report.source_documents(source_id),
    note_reference VARCHAR(50)
);

CREATE TABLE working_capital.receivable_ageing (
    ageing_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    report_id BIGINT NOT NULL REFERENCES annual_report.annual_reports(report_id) ON DELETE CASCADE,
    receivable_type VARCHAR(80) NOT NULL,
    ageing_bucket VARCHAR(50) NOT NULL,
    amount NUMERIC(22,2) NOT NULL,
    disputed_flag BOOLEAN,
    source_id BIGINT REFERENCES annual_report.source_documents(source_id)
);

CREATE TABLE working_capital.payable_ageing (
    payable_ageing_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    report_id BIGINT NOT NULL REFERENCES annual_report.annual_reports(report_id) ON DELETE CASCADE,
    payable_type VARCHAR(80) NOT NULL,
    ageing_bucket VARCHAR(50) NOT NULL,
    amount NUMERIC(22,2) NOT NULL,
    disputed_flag BOOLEAN,
    source_id BIGINT REFERENCES annual_report.source_documents(source_id)
);

CREATE TABLE working_capital.inventory_breakdown (
    inventory_detail_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    report_id BIGINT NOT NULL REFERENCES annual_report.annual_reports(report_id) ON DELETE CASCADE,
    inventory_category VARCHAR(120) NOT NULL,
    amount NUMERIC(22,2) NOT NULL,
    valuation_method VARCHAR(100),
    provision_amount NUMERIC(22,2),
    source_id BIGINT REFERENCES annual_report.source_documents(source_id)
);

CREATE TABLE fixed_assets.asset_classes (
    asset_class_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    class_code VARCHAR(60) NOT NULL UNIQUE,
    class_name VARCHAR(150) NOT NULL,
    asset_type VARCHAR(30) NOT NULL CHECK(asset_type IN ('PPE','INTANGIBLE','ROU','CWIP','INVESTMENT_PROPERTY','OTHER'))
);

CREATE TABLE fixed_assets.asset_movement_lines (
    asset_movement_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    report_id BIGINT NOT NULL REFERENCES annual_report.annual_reports(report_id) ON DELETE CASCADE,
    asset_class_id BIGINT NOT NULL REFERENCES fixed_assets.asset_classes(asset_class_id),
    gross_opening NUMERIC(22,2),
    additions NUMERIC(22,2),
    disposals NUMERIC(22,2),
    transfers NUMERIC(22,2),
    gross_closing NUMERIC(22,2),
    accumulated_depreciation_opening NUMERIC(22,2),
    depreciation_charge NUMERIC(22,2),
    depreciation_on_disposals NUMERIC(22,2),
    accumulated_depreciation_closing NUMERIC(22,2),
    net_carrying_amount NUMERIC(22,2),
    source_id BIGINT REFERENCES annual_report.source_documents(source_id),
    note_reference VARCHAR(50),
    CONSTRAINT uq_asset_movement UNIQUE(report_id, asset_class_id)
);

CREATE TABLE fixed_assets.capex_details (
    capex_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    report_id BIGINT NOT NULL REFERENCES annual_report.annual_reports(report_id) ON DELETE CASCADE,
    capex_category VARCHAR(120) NOT NULL,
    amount NUMERIC(22,2) NOT NULL,
    cash_or_accrual_basis VARCHAR(20) CHECK(cash_or_accrual_basis IN ('CASH','ACCRUAL','REPORTED')),
    source_id BIGINT REFERENCES annual_report.source_documents(source_id)
);

CREATE TABLE fixed_assets.cwip_ageing (
    cwip_ageing_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    report_id BIGINT NOT NULL REFERENCES annual_report.annual_reports(report_id) ON DELETE CASCADE,
    ageing_bucket VARCHAR(50) NOT NULL,
    project_status VARCHAR(80),
    amount NUMERIC(22,2) NOT NULL,
    overdue_reason TEXT,
    source_id BIGINT REFERENCES annual_report.source_documents(source_id)
);

CREATE TABLE fixed_assets.intangible_asset_details (
    intangible_detail_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    report_id BIGINT NOT NULL REFERENCES annual_report.annual_reports(report_id) ON DELETE CASCADE,
    asset_description VARCHAR(200) NOT NULL,
    gross_amount NUMERIC(22,2),
    additions NUMERIC(22,2),
    amortisation NUMERIC(22,2),
    impairment NUMERIC(22,2),
    net_amount NUMERIC(22,2),
    useful_life_years NUMERIC(6,2),
    source_id BIGINT REFERENCES annual_report.source_documents(source_id)
);

CREATE TABLE equity_esop.equity_details (
    equity_detail_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    report_id BIGINT NOT NULL REFERENCES annual_report.annual_reports(report_id) ON DELETE CASCADE,
    equity_component VARCHAR(150) NOT NULL,
    opening_balance NUMERIC(22,2),
    additions NUMERIC(22,2),
    reductions NUMERIC(22,2),
    closing_balance NUMERIC(22,2),
    source_id BIGINT REFERENCES annual_report.source_documents(source_id)
);

CREATE TABLE equity_esop.esop_schemes (
    esop_scheme_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    company_id BIGINT NOT NULL REFERENCES company_master.companies(company_id),
    scheme_name VARCHAR(250) NOT NULL,
    approval_date DATE,
    exercise_price NUMERIC(18,4),
    vesting_period_months INTEGER,
    scheme_status VARCHAR(30)
);

CREATE TABLE equity_esop.esop_annual_movements (
    esop_movement_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    report_id BIGINT NOT NULL REFERENCES annual_report.annual_reports(report_id) ON DELETE CASCADE,
    esop_scheme_id BIGINT NOT NULL REFERENCES equity_esop.esop_schemes(esop_scheme_id),
    opening_options BIGINT,
    granted_options BIGINT,
    vested_options BIGINT,
    exercised_options BIGINT,
    lapsed_options BIGINT,
    closing_options BIGINT,
    weighted_average_exercise_price NUMERIC(18,4),
    source_id BIGINT REFERENCES annual_report.source_documents(source_id)
);

CREATE TABLE equity_esop.shareholding_disclosures (
    shareholding_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    report_id BIGINT NOT NULL REFERENCES annual_report.annual_reports(report_id) ON DELETE CASCADE,
    shareholder_category VARCHAR(120) NOT NULL,
    shares_held NUMERIC(22,2),
    ownership_percentage NUMERIC(9,4),
    source_id BIGINT REFERENCES annual_report.source_documents(source_id)
);

CREATE TABLE debt_finance.borrowing_details (
    borrowing_detail_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    report_id BIGINT NOT NULL REFERENCES annual_report.annual_reports(report_id) ON DELETE CASCADE,
    borrowing_type VARCHAR(120) NOT NULL,
    secured_flag BOOLEAN,
    current_noncurrent VARCHAR(15) CHECK(current_noncurrent IN ('CURRENT','NON_CURRENT')),
    opening_balance NUMERIC(22,2),
    additions NUMERIC(22,2),
    repayments NUMERIC(22,2),
    closing_balance NUMERIC(22,2),
    interest_rate_description VARCHAR(150),
    maturity_description TEXT,
    source_id BIGINT REFERENCES annual_report.source_documents(source_id)
);

CREATE TABLE debt_finance.finance_cost_details (
    finance_cost_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    report_id BIGINT NOT NULL REFERENCES annual_report.annual_reports(report_id) ON DELETE CASCADE,
    cost_category VARCHAR(120) NOT NULL,
    amount NUMERIC(22,2) NOT NULL,
    source_id BIGINT REFERENCES annual_report.source_documents(source_id)
);

CREATE TABLE debt_finance.ratings_and_covenants (
    rating_covenant_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    report_id BIGINT NOT NULL REFERENCES annual_report.annual_reports(report_id) ON DELETE CASCADE,
    agency_name VARCHAR(120),
    instrument_name VARCHAR(200),
    rating_grade VARCHAR(40),
    covenant_description TEXT,
    covenant_compliance_status VARCHAR(40),
    source_id BIGINT REFERENCES annual_report.source_documents(source_id)
);

CREATE TABLE debt_finance.maturity_profiles (
    maturity_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    report_id BIGINT NOT NULL REFERENCES annual_report.annual_reports(report_id) ON DELETE CASCADE,
    liability_type VARCHAR(120) NOT NULL,
    maturity_bucket VARCHAR(80) NOT NULL,
    amount NUMERIC(22,2) NOT NULL,
    source_id BIGINT REFERENCES annual_report.source_documents(source_id)
);

CREATE TABLE leases_derivatives.lease_disclosures (
    lease_detail_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    report_id BIGINT NOT NULL REFERENCES annual_report.annual_reports(report_id) ON DELETE CASCADE,
    lease_category VARCHAR(120) NOT NULL,
    rou_asset_opening NUMERIC(22,2),
    rou_additions NUMERIC(22,2),
    rou_depreciation NUMERIC(22,2),
    rou_closing NUMERIC(22,2),
    lease_liability_opening NUMERIC(22,2),
    lease_liability_additions NUMERIC(22,2),
    lease_liability_interest NUMERIC(22,2),
    lease_payments NUMERIC(22,2),
    lease_liability_closing NUMERIC(22,2),
    source_id BIGINT REFERENCES annual_report.source_documents(source_id)
);

CREATE TABLE leases_derivatives.derivative_instruments (
    derivative_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    report_id BIGINT NOT NULL REFERENCES annual_report.annual_reports(report_id) ON DELETE CASCADE,
    instrument_type VARCHAR(100) NOT NULL,
    risk_type VARCHAR(80),
    currency_pair VARCHAR(20),
    notional_amount NUMERIC(22,2),
    fair_value_asset NUMERIC(22,2),
    fair_value_liability NUMERIC(22,2),
    hedge_accounting_type VARCHAR(80),
    source_id BIGINT REFERENCES annual_report.source_documents(source_id)
);

CREATE TABLE leases_derivatives.contingent_liabilities (
    contingency_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    report_id BIGINT NOT NULL REFERENCES annual_report.annual_reports(report_id) ON DELETE CASCADE,
    contingency_type VARCHAR(150) NOT NULL,
    amount_claimed NUMERIC(22,2),
    amount_provided NUMERIC(22,2),
    description TEXT,
    source_id BIGINT REFERENCES annual_report.source_documents(source_id)
);

CREATE TABLE related_parties.related_party_master (
    related_party_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    company_id BIGINT NOT NULL REFERENCES company_master.companies(company_id),
    related_party_name VARCHAR(250) NOT NULL,
    relationship_type VARCHAR(100) NOT NULL,
    group_entity_flag BOOLEAN NOT NULL DEFAULT FALSE,
    country_code CHAR(2),
    valid_from DATE,
    valid_to DATE,
    CONSTRAINT uq_related_party_period UNIQUE(company_id, related_party_name, relationship_type, valid_from)
);

CREATE TABLE related_parties.related_party_transactions (
    related_party_transaction_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    report_id BIGINT NOT NULL REFERENCES annual_report.annual_reports(report_id) ON DELETE CASCADE,
    related_party_id BIGINT NOT NULL REFERENCES related_parties.related_party_master(related_party_id),
    transaction_category VARCHAR(150) NOT NULL,
    transaction_amount NUMERIC(22,2),
    outstanding_receivable NUMERIC(22,2),
    outstanding_payable NUMERIC(22,2),
    terms_description TEXT,
    source_id BIGINT REFERENCES annual_report.source_documents(source_id)
);

CREATE TABLE related_parties.key_management_compensation (
    kmc_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    report_id BIGINT NOT NULL REFERENCES annual_report.annual_reports(report_id) ON DELETE CASCADE,
    compensation_category VARCHAR(120) NOT NULL,
    amount NUMERIC(22,2) NOT NULL,
    source_id BIGINT REFERENCES annual_report.source_documents(source_id)
);

CREATE TABLE consolidation.group_entities (
    group_entity_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    company_id BIGINT NOT NULL REFERENCES company_master.companies(company_id),
    entity_name VARCHAR(250) NOT NULL,
    entity_country CHAR(2),
    entity_type VARCHAR(30) NOT NULL CHECK(entity_type IN ('SUBSIDIARY','ASSOCIATE','JOINT_VENTURE','OTHER')),
    incorporation_date DATE,
    listing_status VARCHAR(30),
    CONSTRAINT uq_group_entity UNIQUE(company_id, entity_name)
);

CREATE TABLE consolidation.ownership_history (
    ownership_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    group_entity_id BIGINT NOT NULL REFERENCES consolidation.group_entities(group_entity_id),
    period_id BIGINT NOT NULL REFERENCES company_master.reporting_periods(period_id),
    ownership_percentage NUMERIC(9,4),
    voting_percentage NUMERIC(9,4),
    consolidation_method VARCHAR(50),
    effective_from DATE,
    effective_to DATE,
    source_id BIGINT REFERENCES annual_report.source_documents(source_id),
    CONSTRAINT uq_entity_period UNIQUE(group_entity_id, period_id)
);

CREATE TABLE consolidation.consolidation_adjustments (
    consolidation_adjustment_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    report_id BIGINT NOT NULL REFERENCES annual_report.annual_reports(report_id) ON DELETE CASCADE,
    adjustment_category VARCHAR(120) NOT NULL,
    amount NUMERIC(22,2),
    description TEXT,
    source_id BIGINT REFERENCES annual_report.source_documents(source_id)
);

CREATE TABLE segment_analysis.business_segments (
    segment_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    company_id BIGINT NOT NULL REFERENCES company_master.companies(company_id),
    segment_code VARCHAR(80) NOT NULL,
    segment_name VARCHAR(180) NOT NULL,
    segment_type VARCHAR(30) NOT NULL CHECK(segment_type IN ('BUSINESS','GEOGRAPHICAL')),
    valid_from DATE,
    valid_to DATE,
    CONSTRAINT uq_segment_code_period UNIQUE(company_id, segment_code, valid_from)
);

CREATE TABLE segment_analysis.segment_financials (
    segment_financial_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    report_id BIGINT NOT NULL REFERENCES annual_report.annual_reports(report_id) ON DELETE CASCADE,
    segment_id BIGINT NOT NULL REFERENCES segment_analysis.business_segments(segment_id),
    segment_revenue NUMERIC(22,2),
    segment_result NUMERIC(22,2),
    segment_assets NUMERIC(22,2),
    segment_liabilities NUMERIC(22,2),
    capital_expenditure NUMERIC(22,2),
    depreciation_amortisation NUMERIC(22,2),
    source_id BIGINT REFERENCES annual_report.source_documents(source_id),
    CONSTRAINT uq_segment_report UNIQUE(report_id, segment_id)
);

CREATE TABLE segment_analysis.segment_reconciliations (
    segment_reconciliation_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    report_id BIGINT NOT NULL REFERENCES annual_report.annual_reports(report_id) ON DELETE CASCADE,
    reconciliation_type VARCHAR(100) NOT NULL,
    reported_total NUMERIC(22,2),
    segment_total NUMERIC(22,2),
    reconciling_amount NUMERIC(22,2),
    explanation TEXT,
    source_id BIGINT REFERENCES annual_report.source_documents(source_id)
);

CREATE TABLE financial_metrics.calculated_metrics (
    calculated_metric_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    report_id BIGINT NOT NULL REFERENCES annual_report.annual_reports(report_id) ON DELETE CASCADE,
    metric_id BIGINT NOT NULL REFERENCES financial_master.metric_master(metric_id),
    metric_value NUMERIC(24,6),
    numerator_value NUMERIC(24,6),
    denominator_value NUMERIC(24,6),
    calculation_status VARCHAR(30) NOT NULL DEFAULT 'CALCULATED'
      CHECK(calculation_status IN ('CALCULATED','NOT_AVAILABLE','NOT_APPLICABLE','ESTIMATED')),
    calculation_method TEXT,
    calculated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT uq_calculated_metric UNIQUE(report_id, metric_id)
);

CREATE TABLE financial_metrics.common_size_results (
    common_size_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    report_id BIGINT NOT NULL REFERENCES annual_report.annual_reports(report_id) ON DELETE CASCADE,
    statement_type VARCHAR(30) NOT NULL,
    line_item_id BIGINT NOT NULL REFERENCES financial_master.financial_line_items(line_item_id),
    base_line_item_id BIGINT NOT NULL REFERENCES financial_master.financial_line_items(line_item_id),
    line_amount NUMERIC(22,2),
    base_amount NUMERIC(22,2),
    percentage_value NUMERIC(12,6),
    CONSTRAINT uq_common_size UNIQUE(report_id, statement_type, line_item_id, base_line_item_id)
);

CREATE TABLE financial_metrics.trend_analysis_results (
    trend_result_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    company_id BIGINT NOT NULL REFERENCES company_master.companies(company_id),
    metric_id BIGINT NOT NULL REFERENCES financial_master.metric_master(metric_id),
    period_id BIGINT NOT NULL REFERENCES company_master.reporting_periods(period_id),
    reporting_basis_id SMALLINT NOT NULL REFERENCES company_master.reporting_bases(reporting_basis_id),
    actual_value NUMERIC(24,6),
    prior_year_value NUMERIC(24,6),
    yoy_change_percentage NUMERIC(12,6),
    cagr_value NUMERIC(12,6),
    calculation_note TEXT,
    CONSTRAINT uq_trend UNIQUE(company_id, metric_id, period_id, reporting_basis_id)
);

CREATE TABLE financial_metrics.cash_flow_analysis (
    cash_flow_analysis_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    report_id BIGINT NOT NULL REFERENCES annual_report.annual_reports(report_id) ON DELETE CASCADE,
    cfo NUMERIC(22,2),
    cfi NUMERIC(22,2),
    cff NUMERIC(22,2),
    capex NUMERIC(22,2),
    free_cash_flow NUMERIC(22,2),
    net_change_in_cash NUMERIC(22,2),
    cash_conversion_ratio NUMERIC(12,6),
    reconciliation_note TEXT,
    CONSTRAINT uq_cash_flow_analysis UNIQUE(report_id)
);

CREATE TABLE financial_metrics.working_capital_analysis (
    wc_analysis_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    report_id BIGINT NOT NULL REFERENCES annual_report.annual_reports(report_id) ON DELETE CASCADE,
    current_assets NUMERIC(22,2),
    current_liabilities NUMERIC(22,2),
    net_working_capital NUMERIC(22,2),
    operating_working_capital NUMERIC(22,2),
    current_ratio NUMERIC(12,6),
    quick_ratio NUMERIC(12,6),
    inventory_days NUMERIC(12,6),
    receivable_days NUMERIC(12,6),
    payable_days NUMERIC(12,6),
    calculation_note TEXT,
    CONSTRAINT uq_wc_analysis UNIQUE(report_id)
);

CREATE TABLE red_flag_analysis.red_flag_rules (
    rule_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    rule_code VARCHAR(100) NOT NULL UNIQUE,
    rule_name VARCHAR(200) NOT NULL,
    rule_description TEXT NOT NULL,
    metric_code VARCHAR(100),
    comparison_operator VARCHAR(20),
    threshold_value NUMERIC(24,6),
    severity VARCHAR(20) CHECK(severity IN ('LOW','MEDIUM','HIGH','CRITICAL')),
    applicability_notes TEXT,
    active_flag BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE red_flag_analysis.red_flag_results (
    red_flag_result_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    report_id BIGINT NOT NULL REFERENCES annual_report.annual_reports(report_id) ON DELETE CASCADE,
    rule_id BIGINT NOT NULL REFERENCES red_flag_analysis.red_flag_rules(rule_id),
    observed_value NUMERIC(24,6),
    threshold_value NUMERIC(24,6),
    result_status VARCHAR(20) NOT NULL CHECK(result_status IN ('TRIGGERED','NOT_TRIGGERED','NOT_TESTABLE')),
    explanation TEXT,
    analyst_review_status VARCHAR(20) NOT NULL DEFAULT 'PENDING'
      CHECK(analyst_review_status IN ('PENDING','REVIEWED','DISMISSED','CONFIRMED')),
    CONSTRAINT uq_red_flag UNIQUE(report_id, rule_id)
);

CREATE TABLE red_flag_analysis.analyst_observations (
    observation_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    report_id BIGINT NOT NULL REFERENCES annual_report.annual_reports(report_id) ON DELETE CASCADE,
    observation_category VARCHAR(100) NOT NULL,
    observation_title VARCHAR(250) NOT NULL,
    observation_text TEXT NOT NULL,
    evidence_source_id BIGINT REFERENCES annual_report.source_documents(source_id),
    follow_up_required BOOLEAN NOT NULL DEFAULT FALSE,
    review_status VARCHAR(20) NOT NULL DEFAULT 'OPEN'
);

-- Synthetic practice schema: no FK from these tables to actual reported amount tables.
CREATE TABLE synthetic_practice.practice_scenarios (
    scenario_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    scenario_name VARCHAR(200) NOT NULL,
    scenario_description TEXT,
    scenario_type VARCHAR(80),
    is_synthetic BOOLEAN NOT NULL DEFAULT TRUE CHECK(is_synthetic = TRUE),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE synthetic_practice.practice_accounts (
    practice_account_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    scenario_id BIGINT NOT NULL REFERENCES synthetic_practice.practice_scenarios(scenario_id),
    account_code VARCHAR(60) NOT NULL,
    account_name VARCHAR(200) NOT NULL,
    account_type VARCHAR(50) NOT NULL,
    CONSTRAINT uq_practice_account UNIQUE(scenario_id, account_code)
);

CREATE TABLE synthetic_practice.practice_transactions (
    practice_transaction_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    scenario_id BIGINT NOT NULL REFERENCES synthetic_practice.practice_scenarios(scenario_id),
    practice_account_id BIGINT NOT NULL REFERENCES synthetic_practice.practice_accounts(practice_account_id),
    transaction_date DATE NOT NULL,
    document_reference VARCHAR(100),
    debit_amount NUMERIC(22,2) NOT NULL DEFAULT 0,
    credit_amount NUMERIC(22,2) NOT NULL DEFAULT 0,
    currency_code CHAR(3) NOT NULL REFERENCES company_master.currencies(currency_code),
    data_origin VARCHAR(20) NOT NULL DEFAULT 'SYNTHETIC' CHECK(data_origin = 'SYNTHETIC'),
    CONSTRAINT ck_practice_amounts CHECK(debit_amount >= 0 AND credit_amount >= 0),
    CONSTRAINT ck_practice_one_sided CHECK(debit_amount = 0 OR credit_amount = 0)
);

CREATE TABLE synthetic_practice.practice_monthly_balances (
    monthly_balance_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    scenario_id BIGINT NOT NULL REFERENCES synthetic_practice.practice_scenarios(scenario_id),
    practice_account_id BIGINT NOT NULL REFERENCES synthetic_practice.practice_accounts(practice_account_id),
    month_end DATE NOT NULL,
    closing_balance NUMERIC(22,2) NOT NULL,
    data_origin VARCHAR(20) NOT NULL DEFAULT 'SYNTHETIC' CHECK(data_origin = 'SYNTHETIC'),
    CONSTRAINT uq_practice_month_balance UNIQUE(scenario_id, practice_account_id, month_end)
);

CREATE TABLE synthetic_practice.practice_subledger_items (
    practice_subledger_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    scenario_id BIGINT NOT NULL REFERENCES synthetic_practice.practice_scenarios(scenario_id),
    subledger_type VARCHAR(40) NOT NULL CHECK(subledger_type IN ('RECEIVABLE','PAYABLE','INVENTORY','FIXED_ASSET')),
    document_date DATE NOT NULL,
    due_date DATE,
    amount NUMERIC(22,2) NOT NULL,
    status VARCHAR(30),
    data_origin VARCHAR(20) NOT NULL DEFAULT 'SYNTHETIC' CHECK(data_origin = 'SYNTHETIC')
);

-- Supporting indexes for report filtering, joins and common analytical access paths.
CREATE INDEX ix_periods_company_dates ON company_master.reporting_periods(company_id, period_start, period_end);
CREATE INDEX ix_reports_period_basis ON annual_report.annual_reports(period_id, reporting_basis_id);
CREATE INDEX ix_sources_report_type_page ON annual_report.source_documents(report_id, document_type, page_number);
CREATE INDEX ix_income_report_line ON financial_statements.income_statement_lines(report_id, line_item_id);
CREATE INDEX ix_balance_report_date_line ON financial_statements.balance_sheet_lines(report_id, balance_date, line_item_id);
CREATE INDEX ix_cashflow_report_activity ON financial_statements.cash_flow_lines(report_id, activity_type);
CREATE INDEX ix_wc_report_category ON working_capital.working_capital_details(report_id, item_category);
CREATE INDEX ix_asset_report_class ON fixed_assets.asset_movement_lines(report_id, asset_class_id);
CREATE INDEX ix_borrowing_report_type ON debt_finance.borrowing_details(report_id, borrowing_type);
CREATE INDEX ix_related_tx_report_party ON related_parties.related_party_transactions(report_id, related_party_id);
CREATE INDEX ix_ownership_entity_period ON consolidation.ownership_history(group_entity_id, period_id);
CREATE INDEX ix_segment_financial_report ON segment_analysis.segment_financials(report_id, segment_id);
CREATE INDEX ix_metric_report_metric ON financial_metrics.calculated_metrics(report_id, metric_id);
CREATE INDEX ix_red_flag_report_status ON red_flag_analysis.red_flag_results(report_id, result_status);
CREATE INDEX ix_practice_tx_scenario_date ON synthetic_practice.practice_transactions(scenario_id, transaction_date);
CREATE INDEX ix_practice_month_scenario_date ON synthetic_practice.practice_monthly_balances(scenario_id, month_end);

-- Recommended reference seeds (execute once; safe to re-run).
-- Company-specific fictional assumptions should be seeded only after approval.
INSERT INTO company_master.reporting_bases (basis_code, basis_name, description)
VALUES
 ('STANDALONE','Standalone','Individual legal entity financial statements'),
 ('CONSOLIDATED','Consolidated','Parent and entities included in consolidated financial statements')
ON CONFLICT (basis_code) DO NOTHING;

INSERT INTO company_master.currencies(currency_code, currency_name, minor_unit)
VALUES ('INR','Indian Rupee',2)
ON CONFLICT(currency_code) DO NOTHING;

-- Seed one fictional company only after project assumptions are approved.
-- Example company name: Apex Mobility & Engineering Ltd.
-- Do not use real company identifiers or confidential financial information.

