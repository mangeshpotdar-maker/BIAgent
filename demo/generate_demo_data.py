#!/usr/bin/env python3
"""
ACME Enterprise Analytics Synthetic Demo Generator
Produces realistic OBIEE RPD and Web Catalog metadata fixtures for demonstration & testing.

All generated objects are clearly labelled: DEMO / SYNTHETIC — NOT PRODUCTION DATA
"""
import json
import os
import xml.etree.ElementTree as ET
from xml.dom import minidom
from datetime import datetime

DEMO_DISCLAIMER = "Synthetic RPD fixture used because Oracle RPD creation tooling is not available in this environment."
DEMO_LABEL = "DEMO / SYNTHETIC — NOT PRODUCTION DATA"

def generate_rpd_metadata():
    domains = [
        {
            "code": "SALES",
            "name": "Sales",
            "bm_name": "Sales Analytics",
            "desc": "Sales metrics, revenue, profit, orders, and customer purchase patterns.",
            "facts": [
                {
                    "name": "Fact Sales",
                    "phy": "FACT_SALES",
                    "cols": [
                        ("Sales ID", "INTEGER", False, "PRIMARY_KEY", "SALES_ID"),
                        ("Order ID", "INTEGER", False, "FOREIGN_KEY", "ORDER_ID"),
                        ("Customer ID", "INTEGER", False, "FOREIGN_KEY", "CUSTOMER_ID"),
                        ("Product ID", "INTEGER", False, "FOREIGN_KEY", "PRODUCT_ID"),
                        ("Date ID", "INTEGER", False, "FOREIGN_KEY", "DATE_ID"),
                        ("Employee ID", "INTEGER", False, "FOREIGN_KEY", "EMPLOYEE_ID"),
                        ("Gross Revenue", "DECIMAL(15,2)", True, "SUM", "GROSS_AMOUNT"),
                        ("Discount Amount", "DECIMAL(15,2)", True, "SUM", "DISCOUNT_AMOUNT"),
                        ("Net Revenue", "DECIMAL(15,2)", True, "SUM", "NET_AMOUNT"),
                        ("Cost", "DECIMAL(15,2)", True, "SUM", "COST_AMOUNT"),
                        ("Gross Profit", "DECIMAL(15,2)", True, "SUM", "GROSS_PROFIT"),
                        ("Margin %", "DECIMAL(5,2)", True, "CUSTOM", "MARGIN_PCT"),
                        ("Units Sold", "INTEGER", True, "SUM", "QTY_SOLD"),
                        ("Order Count", "INTEGER", True, "COUNT", "ORDER_COUNT"),
                        ("Average Order Value", "DECIMAL(15,2)", True, "CUSTOM", "AVG_ORDER_VAL")
                    ]
                },
                {
                    "name": "Fact Orders",
                    "phy": "FACT_ORDERS",
                    "cols": [
                        ("Order Key", "INTEGER", False, "PRIMARY_KEY", "ORDER_KEY"),
                        ("Customer Key", "INTEGER", False, "FOREIGN_KEY", "CUSTOMER_KEY"),
                        ("Order Date Key", "INTEGER", False, "FOREIGN_KEY", "ORDER_DATE_KEY"),
                        ("Order Total", "DECIMAL(15,2)", True, "SUM", "TOTAL_AMOUNT"),
                        ("Freight Cost", "DECIMAL(10,2)", True, "SUM", "FREIGHT_COST"),
                        ("Tax Amount", "DECIMAL(10,2)", True, "SUM", "TAX_AMOUNT"),
                        ("Fulfillment Duration Days", "INTEGER", True, "AVG", "FULFILLMENT_DAYS")
                    ]
                },
                {
                    "name": "Fact Legacy Sales",
                    "phy": "FACT_LEGACY_SALES",
                    "cols": [
                        ("Legacy Sale ID", "INTEGER", False, "PRIMARY_KEY", "LEGACY_ID"),
                        ("Legacy Revenue", "DECIMAL(15,2)", True, "SUM", "LEGACY_AMT")
                    ]
                }
            ],
            "dims": [
                ("Dim Customer", "DIM_CUSTOMER", [
                    ("Customer ID", "INTEGER", "CUSTOMER_ID"),
                    ("Customer Name", "VARCHAR(100)", "CUST_NAME"),
                    ("Customer Segment", "VARCHAR(50)", "SEGMENT"),
                    ("Customer Region", "VARCHAR(50)", "REGION"),
                    ("Customer Country", "VARCHAR(50)", "COUNTRY"),
                    ("Credit Limit", "DECIMAL(12,2)", "CREDIT_LIMIT"),
                    ("Account Status", "VARCHAR(20)", "STATUS")
                ]),
                ("Dim Product", "DIM_PRODUCT", [
                    ("Product ID", "INTEGER", "PRODUCT_ID"),
                    ("Product Name", "VARCHAR(100)", "PROD_NAME"),
                    ("Product Category", "VARCHAR(50)", "CATEGORY"),
                    ("Product Subcategory", "VARCHAR(50)", "SUBCATEGORY"),
                    ("Brand", "VARCHAR(50)", "BRAND"),
                    ("Unit List Price", "DECIMAL(10,2)", "LIST_PRICE"),
                    ("Unit Cost", "DECIMAL(10,2)", "UNIT_COST")
                ]),
                ("Dim Date", "DIM_DATE", [
                    ("Date ID", "INTEGER", "DATE_ID"),
                    ("Full Date", "DATE", "FULL_DATE"),
                    ("Year", "INTEGER", "YEAR_NUM"),
                    ("Quarter", "VARCHAR(10)", "QUARTER_NAME"),
                    ("Month", "VARCHAR(20)", "MONTH_NAME"),
                    ("Month Number", "INTEGER", "MONTH_NUM"),
                    ("Day of Week", "VARCHAR(15)", "DAY_NAME")
                ]),
                ("Dim Employee", "DIM_EMPLOYEE", [
                    ("Employee ID", "INTEGER", "EMPLOYEE_ID"),
                    ("Employee Name", "VARCHAR(100)", "EMP_NAME"),
                    ("Job Title", "VARCHAR(50)", "JOB_TITLE"),
                    ("Department", "VARCHAR(50)", "DEPT_NAME"),
                    ("Sales Region", "VARCHAR(50)", "SALES_REGION")
                ])
            ]
        },
        {
            "code": "FINANCE",
            "name": "Finance",
            "bm_name": "Finance Analytics",
            "desc": "Financial ledgers, payments, profitability, revenue tracking, budget vs actual.",
            "facts": [
                {
                    "name": "Fact Payments",
                    "phy": "FACT_PAYMENTS",
                    "cols": [
                        ("Payment ID", "INTEGER", False, "PRIMARY_KEY", "PAYMENT_ID"),
                        ("Account ID", "INTEGER", False, "FOREIGN_KEY", "ACCOUNT_ID"),
                        ("Date ID", "INTEGER", False, "FOREIGN_KEY", "DATE_ID"),
                        ("Payment Amount", "DECIMAL(15,2)", True, "SUM", "PAYMENT_AMOUNT"),
                        ("Discount Taken", "DECIMAL(10,2)", True, "SUM", "DISCOUNT_TAKEN"),
                        ("Late Fee Charged", "DECIMAL(10,2)", True, "SUM", "LATE_FEE"),
                        ("Processing Days", "INTEGER", True, "AVG", "PROC_DAYS")
                    ]
                },
                {
                    "name": "Fact General Ledger",
                    "phy": "FACT_GL_BALANCES",
                    "cols": [
                        ("GL Entry ID", "INTEGER", False, "PRIMARY_KEY", "GL_ID"),
                        ("Account ID", "INTEGER", False, "FOREIGN_KEY", "ACCOUNT_ID"),
                        ("Date ID", "INTEGER", False, "FOREIGN_KEY", "DATE_ID"),
                        ("Debit Amount", "DECIMAL(15,2)", True, "SUM", "DEBIT_AMT"),
                        ("Credit Amount", "DECIMAL(15,2)", True, "SUM", "CREDIT_AMT"),
                        ("Net Balance", "DECIMAL(15,2)", True, "SUM", "NET_BAL"),
                        ("Budget Amount", "DECIMAL(15,2)", True, "SUM", "BUDGET_AMT")
                    ]
                }
            ],
            "dims": [
                ("Dim GL Account", "DIM_GL_ACCOUNT", [
                    ("Account ID", "INTEGER", "ACCOUNT_ID"),
                    ("Account Number", "VARCHAR(30)", "ACCOUNT_NUM"),
                    ("Account Name", "VARCHAR(100)", "ACCOUNT_NAME"),
                    ("Account Type", "VARCHAR(30)", "ACCOUNT_TYPE"),
                    ("Financial Statement Line", "VARCHAR(50)", "FS_LINE")
                ]),
                ("Dim Date", "DIM_DATE", [
                    ("Date ID", "INTEGER", "DATE_ID"),
                    ("Full Date", "DATE", "FULL_DATE"),
                    ("Year", "INTEGER", "YEAR_NUM"),
                    ("Quarter", "VARCHAR(10)", "QUARTER_NAME"),
                    ("Month", "VARCHAR(20)", "MONTH_NAME")
                ])
            ]
        },
        {
            "code": "CUSTOMER",
            "name": "Customer",
            "bm_name": "Customer Analytics",
            "desc": "Customer 360 view, engagement, lifetime value, churn risk, credit.",
            "facts": [
                {
                    "name": "Fact Customer Metrics",
                    "phy": "FACT_CUSTOMER_METRICS",
                    "cols": [
                        ("Metric ID", "INTEGER", False, "PRIMARY_KEY", "METRIC_ID"),
                        ("Customer ID", "INTEGER", False, "FOREIGN_KEY", "CUSTOMER_ID"),
                        ("Date ID", "INTEGER", False, "FOREIGN_KEY", "DATE_ID"),
                        ("Lifetime Value", "DECIMAL(15,2)", True, "MAX", "LIFETIME_VAL"),
                        ("Support Tickets Count", "INTEGER", True, "SUM", "TICKET_COUNT"),
                        ("Satisfaction Score", "DECIMAL(3,2)", True, "AVG", "CSAT_SCORE"),
                        ("Churn Risk Index", "DECIMAL(5,2)", True, "AVG", "CHURN_RISK")
                    ]
                }
            ],
            "dims": [
                ("Dim Customer Details", "DIM_CUSTOMER", [
                    ("Customer ID", "INTEGER", "CUSTOMER_ID"),
                    ("Customer Name", "VARCHAR(100)", "CUST_NAME"),
                    ("Email Domain", "VARCHAR(50)", "EMAIL_DOMAIN"),
                    ("Industry", "VARCHAR(50)", "INDUSTRY"),
                    ("Tier Level", "VARCHAR(20)", "TIER_LEVEL")
                ])
            ]
        },
        {
            "code": "SUPPLY_CHAIN",
            "name": "Supply Chain",
            "bm_name": "Supply Chain Analytics",
            "desc": "Inventory levels, warehouse management, supplier performance, shipping status.",
            "facts": [
                {
                    "name": "Fact Inventory",
                    "phy": "FACT_INVENTORY",
                    "cols": [
                        ("Inventory Snapshot ID", "INTEGER", False, "PRIMARY_KEY", "SNAPSHOT_ID"),
                        ("Product ID", "INTEGER", False, "FOREIGN_KEY", "PRODUCT_ID"),
                        ("Supplier ID", "INTEGER", False, "FOREIGN_KEY", "SUPPLIER_ID"),
                        ("Date ID", "INTEGER", False, "FOREIGN_KEY", "DATE_ID"),
                        ("Quantity On Hand", "INTEGER", True, "SUM", "QTY_ON_HAND"),
                        ("Quantity On Order", "INTEGER", True, "SUM", "QTY_ON_ORDER"),
                        ("Inventory Value", "DECIMAL(15,2)", True, "SUM", "INV_VAL"),
                        ("Stockout Days", "INTEGER", True, "SUM", "STOCKOUT_DAYS")
                    ]
                }
            ],
            "dims": [
                ("Dim Supplier", "DIM_SUPPLIER", [
                    ("Supplier ID", "INTEGER", "SUPPLIER_ID"),
                    ("Supplier Name", "VARCHAR(100)", "SUPP_NAME"),
                    ("Supplier Rating", "VARCHAR(10)", "RATING"),
                    ("Lead Time Days", "INTEGER", "LEAD_TIME_DAYS")
                ]),
                ("Dim Product", "DIM_PRODUCT", [
                    ("Product ID", "INTEGER", "PRODUCT_ID"),
                    ("Product Name", "VARCHAR(100)", "PROD_NAME")
                ])
            ]
        },
        {
            "code": "HR",
            "name": "Human Resources",
            "bm_name": "HR Analytics",
            "desc": "Workforce planning, employee turnover, headcount, payroll costs.",
            "facts": [
                {
                    "name": "Fact Payroll",
                    "phy": "FACT_PAYROLL",
                    "cols": [
                        ("Payroll ID", "INTEGER", False, "PRIMARY_KEY", "PAYROLL_ID"),
                        ("Employee ID", "INTEGER", False, "FOREIGN_KEY", "EMPLOYEE_ID"),
                        ("Date ID", "INTEGER", False, "FOREIGN_KEY", "DATE_ID"),
                        ("Base Salary Amount", "DECIMAL(12,2)", True, "SUM", "BASE_SALARY"),
                        ("Bonus Amount", "DECIMAL(12,2)", True, "SUM", "BONUS_AMT"),
                        ("Overtime Hours", "DECIMAL(6,2)", True, "SUM", "OT_HOURS")
                    ]
                }
            ],
            "dims": [
                ("Dim Employee Details", "DIM_EMPLOYEE", [
                    ("Employee ID", "INTEGER", "EMPLOYEE_ID"),
                    ("Employee Name", "VARCHAR(100)", "EMP_NAME"),
                    ("Hire Date", "DATE", "HIRE_DATE"),
                    ("Termination Date", "DATE", "TERM_DATE")
                ])
            ]
        }
    ]

    rpd_export = {
        "repository_name": "ACME Enterprise Analytics RPD",
        "repository_version": "12.2.1.4.0",
        "disclaimer": DEMO_DISCLAIMER,
        "label": DEMO_LABEL,
        "physical_databases": [
            {
                "database_id": "PDB_ORACLE_DW",
                "name": "ACME_DATA_WAREHOUSE",
                "database_type": "ORACLE 19c",
                "version": "19.3.0.0",
                "connection_pools": [
                    {
                        "pool_id": "CP_DW_MAIN",
                        "name": "DW_ANALYTICS_POOL",
                        "data_source": "jdbc:oracle:thin:@dw-prod.acme.com:1521/ORCLDW",
                        "username": "ACME_BI_READ",
                        "password_masked": "********",
                        "timeout_seconds": 300,
                        "max_connections": 50
                    }
                ]
            }
        ],
        "business_models": [],
        "subject_areas": [],
        "physical_tables": [],
        "logical_joins": []
    }

    physical_tables_dict = {}

    for dom in domains:
        bm = {
            "business_model_id": f"BM_{dom['code']}",
            "name": dom["bm_name"],
            "description": dom["desc"],
            "logical_tables": [],
            "logical_joins": []
        }

        sa = {
            "subject_area_id": f"SA_{dom['code']}",
            "name": dom["name"],
            "description": dom["desc"],
            "business_model_id": bm["business_model_id"],
            "object_path": f"/Subject Areas/{dom['name']}",
            "is_enabled": True,
            "presentation_tables": []
        }

        for fact in dom["facts"]:
            lt_id = f"LT_{fact['phy']}_{dom['code']}"
            lt = {
                "logical_table_id": lt_id,
                "business_model_id": bm["business_model_id"],
                "name": fact["name"],
                "description": f"Logical Fact table for {fact['name']}",
                "table_type": "Fact",
                "logical_level": "Detail",
                "logical_columns": []
            }

            pt = {
                "presentation_table_id": f"PT_{fact['phy']}_{dom['code']}",
                "subject_area_id": sa["subject_area_id"],
                "name": fact["name"],
                "description": f"Presentation table for {fact['name']}",
                "display_order": len(sa["presentation_tables"]) + 1,
                "presentation_columns": []
            }

            if fact["phy"] not in physical_tables_dict:
                physical_tables_dict[fact["phy"]] = {
                    "physical_table_id": f"PHY_{fact['phy']}",
                    "physical_database_id": "PDB_ORACLE_DW",
                    "schema_name": "ACME_DW",
                    "name": fact["phy"],
                    "alias_name": f"A_{fact['phy']}",
                    "description": f"Physical data warehouse table {fact['phy']}",
                    "table_type": "TABLE",
                    "physical_columns": []
                }

            for idx, col in enumerate(fact["cols"]):
                col_name, dtype, is_meas, agg, phy_col_name = col
                lc_id = f"LC_{dom['code']}_{fact['phy']}_{phy_col_name}"
                pc_id = f"PC_{dom['code']}_{fact['phy']}_{phy_col_name}"
                phy_c_id = f"PHYC_{fact['phy']}_{phy_col_name}"

                if not any(c["name"] == phy_col_name for c in physical_tables_dict[fact["phy"]]["physical_columns"]):
                    physical_tables_dict[fact["phy"]]["physical_columns"].append({
                        "physical_column_id": phy_c_id,
                        "physical_table_id": f"PHY_{fact['phy']}",
                        "name": phy_col_name,
                        "data_type": dtype,
                        "nullable": True if is_meas else False,
                        "description": f"Source physical column {phy_col_name}"
                    })

                formula = None
                is_calc = False
                if agg == "CUSTOM":
                    is_calc = True
                    if col_name == "Margin %":
                        formula = f"Logical Sales Revenue Gross Profit / Logical Sales Revenue Net Revenue"
                    elif col_name == "Average Order Value":
                        formula = f"Logical Sales Revenue Net Revenue / Logical Sales Revenue Order Count"

                lt["logical_columns"].append({
                    "logical_column_id": lc_id,
                    "logical_table_id": lt_id,
                    "name": col_name,
                    "description": f"Logical column {col_name}" if col_name != "Gross Revenue" else "",
                    "formula": formula,
                    "data_type": dtype,
                    "aggregation_rule": agg,
                    "is_measure": is_meas,
                    "is_calculated": is_calc,
                    "physical_mappings": [phy_c_id]
                })

                pt["presentation_columns"].append({
                    "presentation_column_id": pc_id,
                    "presentation_table_id": pt["presentation_table_id"],
                    "name": col_name,
                    "description": f"Presentation column {col_name}",
                    "data_type": dtype,
                    "logical_column_id": lc_id,
                    "display_order": idx + 1,
                    "is_measure": is_meas
                })

            bm["logical_tables"].append(lt)
            sa["presentation_tables"].append(pt)

        for dim in dom["dims"]:
            dim_name, phy_table, cols = dim
            lt_id = f"LT_{phy_table}_{dom['code']}"

            lt = {
                "logical_table_id": lt_id,
                "business_model_id": bm["business_model_id"],
                "name": dim_name,
                "description": f"Logical Dimension table {dim_name}",
                "table_type": "Dimension",
                "logical_level": "Detail",
                "logical_columns": []
            }
            bm["logical_tables"].append(lt)

            pt = {
                "presentation_table_id": f"PT_{phy_table}_{dom['code']}",
                "subject_area_id": sa["subject_area_id"],
                "name": dim_name,
                "description": f"Presentation dimension table {dim_name}",
                "display_order": len(sa["presentation_tables"]) + 1,
                "presentation_columns": []
            }

            if phy_table not in physical_tables_dict:
                physical_tables_dict[phy_table] = {
                    "physical_table_id": f"PHY_{phy_table}",
                    "physical_database_id": "PDB_ORACLE_DW",
                    "schema_name": "ACME_DW",
                    "name": phy_table,
                    "alias_name": f"A_{phy_table}",
                    "description": f"Physical dimension table {phy_table}",
                    "table_type": "TABLE",
                    "physical_columns": []
                }

            for idx, col in enumerate(cols):
                col_name, dtype, phy_col_name = col
                lc_id = f"LC_{dom['code']}_{phy_table}_{phy_col_name}"
                pc_id = f"PC_{dom['code']}_{phy_table}_{phy_col_name}"
                phy_c_id = f"PHYC_{phy_table}_{phy_col_name}"

                if not any(pc["name"] == phy_col_name for pc in physical_tables_dict[phy_table]["physical_columns"]):
                    physical_tables_dict[phy_table]["physical_columns"].append({
                        "physical_column_id": phy_c_id,
                        "physical_table_id": f"PHY_{phy_table}",
                        "name": phy_col_name,
                        "data_type": dtype,
                        "nullable": True,
                        "description": f"Physical column {phy_col_name}"
                    })

                lt["logical_columns"].append({
                    "logical_column_id": lc_id,
                    "logical_table_id": lt_id,
                    "name": col_name,
                    "description": f"Logical column {col_name}",
                    "formula": None,
                    "data_type": dtype,
                    "aggregation_rule": "NONE",
                    "is_measure": False,
                    "is_calculated": False,
                    "physical_mappings": [phy_c_id]
                })

                pt["presentation_columns"].append({
                    "presentation_column_id": pc_id,
                    "presentation_table_id": pt["presentation_table_id"],
                    "name": col_name,
                    "description": f"Presentation column {col_name}",
                    "data_type": dtype,
                    "logical_column_id": lc_id,
                    "display_order": idx + 1,
                    "is_measure": False
                })

            sa["presentation_tables"].append(pt)

        bm["logical_joins"].append({
            "logical_join_id": f"LJ_{dom['code']}_SALES_CUST",
            "business_model_id": bm["business_model_id"],
            "left_table_id": f"LT_{dom['facts'][0]['phy']}_{dom['code']}",
            "right_table_id": f"LT_{dom['dims'][0][1]}_{dom['code']}",
            "join_expression": f"{dom['facts'][0]['phy']}.CUSTOMER_ID = {dom['dims'][0][1]}.CUSTOMER_ID",
            "join_type": "INNER",
            "cardinality": "N:1"
        })

        rpd_export["business_models"].append(bm)
        rpd_export["subject_areas"].append(sa)

    rpd_export["physical_tables"] = list(physical_tables_dict.values())

    rpd_export["subject_areas"][0]["presentation_tables"][0]["presentation_columns"].append({
        "presentation_column_id": "PC_ORPHAN_TEST_COL",
        "presentation_table_id": rpd_export["subject_areas"][0]["presentation_tables"][0]["presentation_table_id"],
        "name": "Synthetic Unmapped Flag",
        "description": "Synthetic broken relationship test condition — no logical column mapping",
        "data_type": "VARCHAR(10)",
        "logical_column_id": "LC_NON_EXISTENT_9999",
        "display_order": 99,
        "is_measure": False
    })

    return rpd_export


def generate_web_catalog_metadata(rpd):
    catalog = {
        "catalog_name": "ACME Enterprise Web Catalog",
        "disclaimer": DEMO_DISCLAIMER,
        "label": DEMO_LABEL,
        "folders": [],
        "dashboards": [],
        "analyses": [],
        "dashboard_analyses": [],
        "analysis_columns": []
    }

    folders_list = [
        ("/shared", "shared", "administrator", "rwx-rwx-rwx"),
        ("/shared/Sales", "Sales", "sales_admin", "rwx-r-r"),
        ("/shared/Finance", "Finance", "fin_admin", "rwx-r-r"),
        ("/shared/Customer", "Customer", "crm_admin", "rwx-r-r"),
        ("/shared/Supply Chain", "Supply Chain", "scm_admin", "rwx-r-r"),
        ("/shared/HR", "HR", "hr_admin", "rwx-r-r"),
        ("/shared/Executive", "Executive", "exec_admin", "rwx-r-r"),
        ("/shared/Archive", "Archive", "sys_admin", "rwx---"),
        ("/shared/Sandbox", "Sandbox", "analyst", "rwx-rwx-rwx")
    ]

    for i in range(1, 45):
        parent = f"/shared/{['Sales', 'Finance', 'Customer', 'Supply Chain', 'HR'][i % 5]}"
        folder_path = f"{parent}/Subfolder_{i}"
        folders_list.append((folder_path, f"Subfolder_{i}", "analyst", "rwx-r-r"))

    folder_id_map = {}
    for idx, (fpath, fname, owner, perm) in enumerate(folders_list):
        fid = f"FOLD_{idx+1}"
        folder_id_map[fpath] = fid
        catalog["folders"].append({
            "folder_id": fid,
            "catalog_id": "CAT_ACME_001",
            "parent_folder_id": folder_id_map.get(os.path.dirname(fpath)),
            "path": fpath,
            "name": fname,
            "owner": owner,
            "permissions": perm
        })

    dashboards_config = [
        ("Sales Executive Dashboard", "/shared/Sales", "High level executive sales KPI tracking.", [
            "Revenue Trend", "Regional Revenue", "Top Products", "Order Metrics", "Margin Analysis"
        ]),
        ("Regional Sales Dashboard", "/shared/Sales", "Geographic breakout of revenue and sales reps.", [
            "Regional Performance", "Sales Rep Leaderboard", "Territory Breakdown"
        ]),
        ("Product Performance Dashboard", "/shared/Sales", "Product profitability and unit sales analytics.", [
            "Top Products", "Margin Analysis", "Category Mix"
        ]),
        ("Finance Executive Dashboard", "/shared/Finance", "General ledger balances and revenue tracking.", [
            "P&L Overview", "GL Balance Trend", "Payment Aging"
        ]),
        ("Profitability Dashboard", "/shared/Finance", "Gross and net margin analysis by product and region.", [
            "Margin Analysis", "Product Profitability", "Cost Analysis"
        ]),
        ("Customer 360 Dashboard", "/shared/Customer", "Comprehensive customer profile and engagement.", [
            "Customer Revenue", "Customer Churn Risk", "Support Satisfaction"
        ]),
        ("Customer Revenue Dashboard", "/shared/Customer", "Revenue by customer segment and account tier.", [
            "Customer Revenue", "Customer Lifetime Value", "Account Tier Breakdown"
        ]),
        ("Inventory Dashboard", "/shared/Supply Chain", "Stock levels, valuation and stockouts.", [
            "Stock On Hand", "Inventory Valuation", "Stockout Risk"
        ]),
        ("Supplier Performance Dashboard", "/shared/Supply Chain", "Supplier rating, lead time and fulfillment.", [
            "Supplier Rating Scorecard", "Lead Time Analytics"
        ]),
        ("Workforce Dashboard", "/shared/HR", "Headcount, payroll and employee tenure.", [
            "Workforce Headcount", "Payroll Summary", "Tenure Distribution"
        ])
    ]

    extra_dashboards = [
        ("Executive KPI Summary", "/shared/Executive", "Cross-domain executive summary"),
        ("Quarterly Operations Review", "/shared/Executive", "Quarterly operational results"),
        ("Sales Pipeline Forecast", "/shared/Sales", "Sales pipeline and quota attainment"),
        ("Discounts & Promotions Analysis", "/shared/Sales", "Promotional impact on margin"),
        ("Cash Flow & Receivables", "/shared/Finance", "Cash flow and accounts receivable status"),
        ("Budget vs Actual Variance", "/shared/Finance", "Variance analysis by department"),
        ("Customer Retention & Cohorts", "/shared/Customer", "Cohort analysis and retention rates"),
        ("Supplier Risk Overview", "/shared/Supply Chain", "Supplier concentration and lead time risk"),
        ("Overtime & Salary Trends", "/shared/HR", "Payroll cost trends and overtime analysis"),
        ("Legacy Sales Report Archive", "/shared/Archive", "Synthetic test condition: archive dashboard")
    ]

    for title, folder, desc in extra_dashboards:
        dashboards_config.append((title, folder, desc, [f"{title} Detail Analysis 1", f"{title} Summary Analysis 2"]))

    analysis_counter = 0

    pc_lookup = []
    for sa in rpd["subject_areas"]:
        sa_name = sa["name"]
        for pt in sa["presentation_tables"]:
            for pc in pt["presentation_columns"]:
                pc_lookup.append((sa_name, pt["name"], pc["name"], pc["presentation_column_id"]))

    for d_idx, (d_title, d_folder, d_desc, a_list) in enumerate(dashboards_config):
        d_id = f"DASH_{d_idx+1}"
        d_path = f"{d_folder}/{d_title}"

        catalog["dashboards"].append({
            "dashboard_id": d_id,
            "catalog_id": "CAT_ACME_001",
            "folder_id": folder_id_map.get(d_folder, "FOLD_1"),
            "name": d_title,
            "path": d_path,
            "owner": "bi_author",
            "description": d_desc,
            "last_modified": datetime.now().isoformat()
        })

        for p_idx, a_title in enumerate(a_list):
            analysis_counter += 1
            a_id = f"ANALYSIS_{analysis_counter}"

            if "Sales" in d_folder or "Sales" in a_title:
                sa_target = "Sales"
            elif "Finance" in d_folder or "GL" in a_title or "P&L" in a_title:
                sa_target = "Finance"
            elif "Customer" in d_folder or "Customer" in a_title:
                sa_target = "Customer"
            elif "Supply" in d_folder or "Inventory" in a_title or "Supplier" in a_title:
                sa_target = "Supply Chain"
            elif "HR" in d_folder or "Workforce" in a_title or "Payroll" in a_title:
                sa_target = "Human Resources"
            else:
                sa_target = "Sales"

            complexity = round(1.5 + (analysis_counter % 5) * 1.2, 2)

            if a_title == "Customer Revenue" and analysis_counter > 5:
                a_title_final = "Customer Revenue Analysis"
            else:
                a_title_final = a_title

            catalog["analyses"].append({
                "analysis_id": a_id,
                "catalog_id": "CAT_ACME_001",
                "folder_id": folder_id_map.get(d_folder, "FOLD_1"),
                "name": a_title_final,
                "path": f"{d_folder}/{a_title_final}",
                "owner": "bi_author",
                "subject_area": sa_target,
                "description": f"Analysis for {a_title_final}" if "Archive" not in d_folder else "",
                "last_modified": datetime.now().isoformat(),
                "complexity_score": complexity
            })

            catalog["dashboard_analyses"].append({
                "dashboard_id": d_id,
                "analysis_id": a_id,
                "page_name": f"Page {p_idx // 3 + 1}",
                "section_name": f"Section {p_idx % 3 + 1}"
            })

            matching_pcs = [pc for pc in pc_lookup if pc[0] == sa_target]
            selected_pcs = matching_pcs[:min(len(matching_pcs), 4 + (analysis_counter % 3))]
            for seq, (sa_n, pt_n, pc_n, pc_id) in enumerate(selected_pcs):
                catalog["analysis_columns"].append({
                    "analysis_id": a_id,
                    "presentation_column_id": pc_id,
                    "column_expression": f'"{pt_n}"."{pc_n}"',
                    "usage_type": "SELECT" if seq < 3 else "FILTER",
                    "sequence_no": seq + 1
                })

    while len(catalog["analyses"]) < 105:
        analysis_counter += 1
        a_id = f"ANALYSIS_{analysis_counter}"
        folder_path = f"/shared/Sales/Subfolder_{analysis_counter % 40 + 1}"
        sa_target = "Sales"
        a_title = f"AdHoc Analysis {analysis_counter}"

        catalog["analyses"].append({
            "analysis_id": a_id,
            "catalog_id": "CAT_ACME_001",
            "folder_id": folder_id_map.get(folder_path, "FOLD_1"),
            "name": a_title,
            "path": f"{folder_path}/{a_title}",
            "owner": "analyst",
            "subject_area": sa_target,
            "description": f"Ad-hoc analysis {analysis_counter}",
            "last_modified": datetime.now().isoformat(),
            "complexity_score": round(1.0 + (analysis_counter % 4) * 0.8, 2)
        })

        matching_pcs = [pc for pc in pc_lookup if pc[0] == sa_target]
        selected_pcs = matching_pcs[:3]
        for seq, (sa_n, pt_n, pc_n, pc_id) in enumerate(selected_pcs):
            catalog["analysis_columns"].append({
                "analysis_id": a_id,
                "presentation_column_id": pc_id,
                "column_expression": f'"{pt_n}"."{pc_n}"',
                "usage_type": "SELECT",
                "sequence_no": seq + 1
            })

    return catalog


def export_xml_rpd(rpd_data, filename):
    root = ET.Element("OBIEE_REPOSITORY", attrib={
        "name": rpd_data["repository_name"],
        "version": rpd_data["repository_version"],
        "disclaimer": rpd_data["disclaimer"],
        "label": rpd_data["label"]
    })

    sa_elem = ET.SubElement(root, "PresentationLayer")
    for sa in rpd_data["subject_areas"]:
        s_node = ET.SubElement(sa_elem, "SubjectArea", attrib={"name": sa["name"], "id": sa["subject_area_id"]})
        for pt in sa["presentation_tables"]:
            t_node = ET.SubElement(s_node, "PresentationTable", attrib={"name": pt["name"], "id": pt["presentation_table_id"]})
            for pc in pt["presentation_columns"]:
                ET.SubElement(t_node, "PresentationColumn", attrib={
                    "name": pc["name"],
                    "id": pc["presentation_column_id"],
                    "logical_column_id": pc.get("logical_column_id", "")
                })

    bm_elem = ET.SubElement(root, "BusinessModelLayer")
    for bm in rpd_data["business_models"]:
        b_node = ET.SubElement(bm_elem, "BusinessModel", attrib={"name": bm["name"], "id": bm["business_model_id"]})
        for lt in bm["logical_tables"]:
            lt_node = ET.SubElement(b_node, "LogicalTable", attrib={"name": lt["name"], "id": lt["logical_table_id"], "type": lt["table_type"]})
            for lc in lt["logical_columns"]:
                ET.SubElement(lt_node, "LogicalColumn", attrib={
                    "name": lc["name"],
                    "id": lc["logical_column_id"],
                    "aggregation": lc["aggregation_rule"]
                })

    phy_elem = ET.SubElement(root, "PhysicalLayer")
    for pt in rpd_data["physical_tables"]:
        pt_node = ET.SubElement(phy_elem, "PhysicalTable", attrib={"name": pt["name"], "id": pt["physical_table_id"]})
        for pc in pt["physical_columns"]:
            ET.SubElement(pt_node, "PhysicalColumn", attrib={"name": pc["name"], "id": pc["physical_column_id"], "type": pc["data_type"]})

    xml_str = minidom.parseString(ET.tostring(root)).toprettyxml(indent="  ")
    with open(filename, "w") as f:
        f.write(xml_str)


def export_xml_catalog(cat_data, filename):
    root = ET.Element("OBIEE_WEB_CATALOG", attrib={
        "name": cat_data["catalog_name"],
        "disclaimer": cat_data["disclaimer"],
        "label": cat_data["label"]
    })

    folders_node = ET.SubElement(root, "Folders")
    for f in cat_data["folders"]:
        ET.SubElement(folders_node, "Folder", attrib={"path": f["path"], "name": f["name"], "id": f["folder_id"]})

    dash_node = ET.SubElement(root, "Dashboards")
    for d in cat_data["dashboards"]:
        d_elem = ET.SubElement(dash_node, "Dashboard", attrib={"name": d["name"], "path": d["path"], "id": d["dashboard_id"]})
        for da in cat_data["dashboard_analyses"]:
            if da["dashboard_id"] == d["dashboard_id"]:
                ET.SubElement(d_elem, "RefAnalysis", attrib={"analysis_id": da["analysis_id"]})

    ana_node = ET.SubElement(root, "Analyses")
    for a in cat_data["analyses"]:
        a_elem = ET.SubElement(ana_node, "Analysis", attrib={"name": a["name"], "path": a["path"], "id": a["analysis_id"], "subject_area": a["subject_area"]})
        for ac in cat_data["analysis_columns"]:
            if ac["analysis_id"] == a["analysis_id"]:
                ET.SubElement(a_elem, "Column", attrib={"expr": ac["column_expression"], "pc_id": ac["presentation_column_id"]})

    xml_str = minidom.parseString(ET.tostring(root)).toprettyxml(indent="  ")
    with open(filename, "w") as f:
        f.write(xml_str)


def main():
    print("Generating ACME Enterprise Analytics Synthetic Demo Environment...")
    os.makedirs("demo/rpd", exist_ok=True)
    os.makedirs("demo/catalog", exist_ok=True)
    os.makedirs("demo/metadata", exist_ok=True)

    rpd_data = generate_rpd_metadata()
    with open("demo/rpd/acme_enterprise_analytics.rpd.json", "w") as f:
        json.dump(rpd_data, f, indent=2)

    export_xml_rpd(rpd_data, "demo/rpd/acme_enterprise_analytics.xml")
    print("✓ Saved RPD JSON and XML artifacts under demo/rpd/")

    catalog_data = generate_web_catalog_metadata(rpd_data)
    with open("demo/catalog/web_catalog.json", "w") as f:
        json.dump(catalog_data, f, indent=2)

    export_xml_catalog(catalog_data, "demo/catalog/web_catalog_tree.xml")
    print("✓ Saved Web Catalog JSON and XML artifacts under demo/catalog/")

    sa_count = len(rpd_data["subject_areas"])
    bm_count = len(rpd_data["business_models"])
    lt_count = sum(len(bm["logical_tables"]) for bm in rpd_data["business_models"])
    lc_count = sum(len(lc["logical_columns"]) for bm in rpd_data["business_models"] for lc in bm["logical_tables"])
    pt_count = len(rpd_data["physical_tables"])
    pc_count = sum(len(pt["physical_columns"]) for pt in rpd_data["physical_tables"])
    dash_count = len(catalog_data["dashboards"])
    analysis_count = len(catalog_data["analyses"])
    folder_count = len(catalog_data["folders"])

    summary = {
        "generated_at": datetime.now().isoformat(),
        "disclaimer": DEMO_DISCLAIMER,
        "label": DEMO_LABEL,
        "counts": {
            "subject_areas": sa_count,
            "business_models": bm_count,
            "logical_tables": lt_count,
            "logical_columns": lc_count,
            "physical_tables": pt_count,
            "physical_columns": pc_count,
            "dashboards": dash_count,
            "analyses": analysis_count,
            "folders": folder_count
        }
    }

    with open("demo/metadata/summary.json", "w") as f:
        json.dump(summary, f, indent=2)

    print(f"✓ Summary created: {summary['counts']}")

if __name__ == "__main__":
    main()
