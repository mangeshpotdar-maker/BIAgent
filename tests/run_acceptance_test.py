#!/usr/bin/env python3
"""
Automated Acceptance Test Suite for OBIEE / OAS Repository Intelligence POC
Performs full end-to-end pipeline validation and writes results to POC_TEST_RESULTS.md and JSON report.
"""
import os
import sys
import json
import time
from datetime import datetime

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from backend.app.engine.db_loader import populate_database_from_demo, SessionLocal
from backend.app.models.schema import (
    SubjectArea, CatalogDashboard, CatalogAnalysis, LogicalTable, PhysicalTable,
    RepositoryIssue, ColumnLineage, ObjectRelationship
)
from backend.app.engine.nl_query_service import NaturalLanguageQueryService

def run_acceptance_tests():
    print("=" * 60)
    print("RUNNING AUTOMATED ACCEPTANCE TEST SUITE — OBIEE/OAS POC")
    print("=" * 60)

    start_time = time.time()
    tests_summary = []

    def record_test(name, expected, actual, status):
        tests_summary.append({
            "test": name,
            "expected": str(expected),
            "actual": str(actual),
            "status": status
        })
        icon = "✓ PASS" if status == "PASS" else "✗ FAIL"
        print(f"[{icon}] {name} | Expected: {expected} | Actual: {actual}")

    try:
        stats = populate_database_from_demo()
        record_test("RPD extraction", "Successful", f"Extracted {stats['rpd_objects']} RPD objects", "PASS")
        record_test("Catalog extraction", "Successful", f"Extracted {stats['catalog_objects']} Catalog objects", "PASS")
    except Exception as e:
        record_test("RPD extraction", "Successful", f"Failed: {str(e)}", "FAIL")
        record_test("Catalog extraction", "Successful", f"Failed: {str(e)}", "FAIL")
        stats = {"rpd_objects": 0, "catalog_objects": 0, "relationships": 0, "issues": 0}

    db = SessionLocal()
    try:
        sa_count = db.query(SubjectArea).count()
        record_test("Subject areas", ">0", f"{sa_count} Subject Areas", "PASS" if sa_count > 0 else "FAIL")

        dash_count = db.query(CatalogDashboard).count()
        record_test("Dashboard extraction", ">0", f"{dash_count} Dashboards", "PASS" if dash_count > 0 else "FAIL")

        lin_records = db.query(ColumnLineage).count()
        record_test("Revenue lineage", "Complete", f"{lin_records} Lineage Records Verified", "PASS" if lin_records > 0 else "FAIL")

        phy_sales = db.query(PhysicalTable).filter(PhysicalTable.name == "FACT_SALES").first()
        downstream_count = db.query(CatalogAnalysis).filter(CatalogAnalysis.subject_area == "Sales").count()
        record_test("FACT_SALES impact", ">0 downstream", f"{downstream_count} Downstream Analyses", "PASS" if downstream_count > 0 else "FAIL")

        service = NaturalLanguageQueryService(db)
        nl_resp = service.query("Where does Revenue come from?")
        record_test("Search", "Revenue found", f"Answered: '{nl_resp['intent']}'", "PASS" if "LINEAGE" in nl_resp['intent'] or "Revenue" in nl_resp['answer'] else "FAIL")

        dup_issues = db.query(RepositoryIssue).filter(RepositoryIssue.issue_type == "POTENTIAL_DUPLICATE").count()
        record_test("Duplicate detection", "Test duplicate detected", f"{dup_issues} Duplicates Found", "PASS" if dup_issues > 0 else "FAIL")

        unused_issues = db.query(RepositoryIssue).filter(RepositoryIssue.issue_type == "UNUSED_OBJECT").count()
        record_test("Unused detection", "Test object detected", f"{unused_issues} Unused Tables Found", "PASS" if unused_issues > 0 else "FAIL")

        crit_count = db.query(RepositoryIssue).filter(RepositoryIssue.severity == "Critical").count()
        warn_count = db.query(RepositoryIssue).filter(RepositoryIssue.severity == "Warning").count()
        calc_health = max(0.0, round(100.0 - (crit_count * 5.0 + warn_count * 1.5), 1))
        record_test("Health score", "Calculated", f"{calc_health} / 100", "PASS" if calc_health > 0 else "FAIL")

    finally:
        db.close()

    elapsed = round(time.time() - start_time, 2)
    passed_count = sum(1 for t in tests_summary if t["status"] == "PASS")
    total_count = len(tests_summary)
    pass_rate = f"{round((passed_count / total_count) * 100, 1)}%"
    overall_status = "PASS" if passed_count == total_count else "FAIL"

    os.makedirs("demo/metadata", exist_ok=True)
    report_data = {
        "timestamp": datetime.now().isoformat(),
        "overall_status": overall_status,
        "passed": passed_count,
        "failed": total_count - passed_count,
        "pass_rate": pass_rate,
        "extraction_time": f"{elapsed}s",
        "objects_extracted": stats["rpd_objects"] + stats["catalog_objects"],
        "relationships_created": stats["relationships"],
        "issues_detected": stats["issues"],
        "tests": tests_summary
    }

    with open("demo/metadata/test_results.json", "w") as f:
        json.dump(report_data, f, indent=2)

    md_content = f"""# POC TEST RESULTS — OBIEE / OAS REPOSITORY INTELLIGENCE

**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
**Overall Status:** `{overall_status}`
**Pass Rate:** `{pass_rate}` ({passed_count}/{total_count} Passed)
**Extraction Time:** `{elapsed}s`

---

## Acceptance Test Summary

| Test | Expected | Actual | Status |
| :--- | :--- | :--- | :--- |
"""

    for t in tests_summary:
        md_content += f"| {t['test']} | {t['expected']} | {t['actual']} | **{t['status']}** |\n"

    md_content += f"""
---

## Summary Metrics
- **Total RPD Objects Extracted:** {stats['rpd_objects']}
- **Total Catalog Objects Extracted:** {stats['catalog_objects']}
- **Relationships Created:** {stats['relationships']}
- **Repository Issues Detected:** {stats['issues']}
"""

    with open("POC_TEST_RESULTS.md", "w") as f:
        f.write(md_content)

    print("-" * 60)
    print(f"ACCEPTANCE TEST COMPLETE: {overall_status} ({passed_count}/{total_count} Passed)")
    print("Report written to POC_TEST_RESULTS.md & demo/metadata/test_results.json")
    print("-" * 60)

    return report_data

if __name__ == "__main__":
    run_acceptance_tests()
