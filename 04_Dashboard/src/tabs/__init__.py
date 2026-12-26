"""
Apex Mobility & Engineering Ltd. - 7 Interactive Dashboard Tabs
"""

from src.tabs.tab1_executive_overview import render_tab1_executive_overview
from src.tabs.tab2_common_size_cash_flow import render_tab2_common_size_cash_flow
from src.tabs.tab3_balance_sheet_analysis import render_tab3_balance_sheet_analysis
from src.tabs.tab4_income_statement_analysis import render_tab4_income_statement_analysis
from src.tabs.tab5_financial_disclosures import render_tab5_financial_disclosures
from src.tabs.tab6_red_flag_detection import render_tab6_red_flag_detection
from src.tabs.tab7_financial_health_conclusions import render_tab7_financial_health_conclusions

__all__ = [
    "render_tab1_executive_overview",
    "render_tab2_common_size_cash_flow",
    "render_tab3_balance_sheet_analysis",
    "render_tab4_income_statement_analysis",
    "render_tab5_financial_disclosures",
    "render_tab6_red_flag_detection",
    "render_tab7_financial_health_conclusions",
]
