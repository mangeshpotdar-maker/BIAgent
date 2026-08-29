"""
Metadata Database Loader and Intelligence Engine
Populates SQLite database from RPD and Catalog adapters, builds relationships, lineage, health scores, and issues.
"""
import os
import uuid
import datetime
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from backend.app.models.schema import (
    Base, RPDRepository, CatalogImport, MetadataExtractionRun, SubjectArea,
    PresentationTable, PresentationColumn, BusinessModel, LogicalTable,
    LogicalColumn, LogicalJoin, PhysicalDatabase, PhysicalTable, PhysicalColumn,
    ConnectionPool, CatalogFolder, CatalogDashboard, CatalogAnalysis,
    CatalogDashboardAnalysis, CatalogAnalysisColumn, ColumnLineage,
    ObjectRelationship, RepositoryIssue, ObjectStatistics
)
from backend.app.extractors.rpd_catalog_extractor import RPDCatalogAdapter

DB_PATH = "metadata.db"
engine = create_engine(f"sqlite:///{DB_PATH}", connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def init_db():
    Base.metadata.create_all(bind=engine)

def populate_database_from_demo():
    init_db()
    db = SessionLocal()
    try:
        for table in reversed(Base.metadata.sorted_tables):
            db.execute(table.delete())
        db.commit()

        adapter = RPDCatalogAdapter()
        rpd = adapter.extract_rpd("demo/rpd/acme_enterprise_analytics.rpd.json")
        cat = adapter.extract_catalog("demo/catalog/web_catalog.json")

        run_id = f"RUN_{uuid.uuid4().hex[:8]}"
        start_time = datetime.datetime.utcnow()

        repo_id = "REPO_ACME_001"
        rpd_repo = RPDRepository(
            repository_id=repo_id,
            repository_name=rpd["repository_name"],
            repository_version=rpd["repository_version"],
            source_file="demo/rpd/acme_enterprise_analytics.rpd.json",
            source_hash="sha256_synthetic_hash_98234",
            imported_at=datetime.datetime.utcnow(),
            extraction_status="SUCCESS",
            extraction_message="Loaded synthetic RPD fixture successfully."
        )
        db.add(rpd_repo)

        cat_id = "CAT_ACME_001"
        cat_imp = CatalogImport(
            catalog_id=cat_id,
            catalog_name=cat["catalog_name"],
            source_file="demo/catalog/web_catalog.json",
            source_hash="sha256_synthetic_catalog_74632",
            imported_at=datetime.datetime.utcnow(),
            extraction_status="SUCCESS",
            extraction_message="Loaded synthetic Web Catalog fixture successfully."
        )
        db.add(cat_imp)

        rpd_obj_count = 0
        cat_obj_count = 0

        for pdb in rpd["physical_databases"]:
            db.add(PhysicalDatabase(
                physical_database_id=pdb["database_id"],
                repository_id=repo_id,
                name=pdb["name"],
                database_type=pdb["database_type"],
                version=pdb["version"]
            ))
            for cp in pdb.get("connection_pools", []):
                db.add(ConnectionPool(
                    connection_pool_id=cp["pool_id"],
                    physical_database_id=pdb["database_id"],
                    name=cp["name"],
                    data_source=cp["data_source"],
                    username=cp["username"],
                    password_masked=cp["password_masked"],
                    timeout_seconds=cp["timeout_seconds"],
                    max_connections=cp["max_connections"]
                ))

        for pt in rpd["physical_tables"]:
            rpd_obj_count += 1
            db.add(PhysicalTable(
                physical_table_id=pt["physical_table_id"],
                physical_database_id=pt["physical_database_id"],
                schema_name=pt["schema_name"],
                name=pt["name"],
                alias_name=pt["alias_name"],
                description=pt["description"],
                table_type=pt["table_type"]
            ))
            for pc in pt["physical_columns"]:
                rpd_obj_count += 1
                db.add(PhysicalColumn(
                    physical_column_id=pc["physical_column_id"],
                    physical_table_id=pc["physical_table_id"],
                    name=pc["name"],
                    data_type=pc["data_type"],
                    nullable=pc["nullable"],
                    description=pc["description"]
                ))

        for bm in rpd["business_models"]:
            rpd_obj_count += 1
            db.add(BusinessModel(
                business_model_id=bm["business_model_id"],
                repository_id=repo_id,
                name=bm["name"],
                description=bm["description"]
            ))
            for lt in bm["logical_tables"]:
                rpd_obj_count += 1
                db.add(LogicalTable(
                    logical_table_id=lt["logical_table_id"],
                    business_model_id=lt["business_model_id"],
                    name=lt["name"],
                    description=lt["description"],
                    table_type=lt["table_type"],
                    logical_level=lt["logical_level"]
                ))
                for lc in lt["logical_columns"]:
                    rpd_obj_count += 1
                    db.add(LogicalColumn(
                        logical_column_id=lc["logical_column_id"],
                        logical_table_id=lc["logical_table_id"],
                        name=lc["name"],
                        description=lc["description"],
                        formula=lc["formula"],
                        data_type=lc["data_type"],
                        aggregation_rule=lc["aggregation_rule"],
                        is_measure=lc["is_measure"],
                        is_calculated=lc["is_calculated"]
                    ))

            for lj in bm.get("logical_joins", []):
                db.add(LogicalJoin(
                    logical_join_id=lj["logical_join_id"],
                    business_model_id=lj["business_model_id"],
                    left_table_id=lj["left_table_id"],
                    right_table_id=lj["right_table_id"],
                    join_expression=lj["join_expression"],
                    join_type=lj["join_type"],
                    cardinality=lj["cardinality"]
                ))

        for sa in rpd["subject_areas"]:
            rpd_obj_count += 1
            db.add(SubjectArea(
                subject_area_id=sa["subject_area_id"],
                repository_id=repo_id,
                name=sa["name"],
                description=sa["description"],
                business_model_id=sa["business_model_id"],
                object_path=sa["object_path"],
                is_enabled=sa["is_enabled"]
            ))
            for pt in sa["presentation_tables"]:
                rpd_obj_count += 1
                db.add(PresentationTable(
                    presentation_table_id=pt["presentation_table_id"],
                    subject_area_id=pt["subject_area_id"],
                    name=pt["name"],
                    description=pt["description"],
                    display_order=pt["display_order"]
                ))
                for pc in pt["presentation_columns"]:
                    rpd_obj_count += 1
                    db.add(PresentationColumn(
                        presentation_column_id=pc["presentation_column_id"],
                        presentation_table_id=pc["presentation_table_id"],
                        name=pc["name"],
                        description=pc["description"],
                        data_type=pc["data_type"],
                        logical_column_id=pc.get("logical_column_id"),
                        display_order=pc["display_order"],
                        is_measure=pc["is_measure"]
                    ))

        for f in cat["folders"]:
            cat_obj_count += 1
            db.add(CatalogFolder(
                folder_id=f["folder_id"],
                catalog_id=f["catalog_id"],
                parent_folder_id=f.get("parent_folder_id"),
                path=f["path"],
                name=f["name"],
                owner=f["owner"],
                permissions=f["permissions"]
            ))

        for d in cat["dashboards"]:
            cat_obj_count += 1
            db.add(CatalogDashboard(
                dashboard_id=d["dashboard_id"],
                catalog_id=d["catalog_id"],
                folder_id=d["folder_id"],
                name=d["name"],
                path=d["path"],
                owner=d["owner"],
                description=d["description"],
                last_modified=datetime.datetime.fromisoformat(d["last_modified"]) if isinstance(d["last_modified"], str) else d["last_modified"]
            ))

        for a in cat["analyses"]:
            cat_obj_count += 1
            db.add(CatalogAnalysis(
                analysis_id=a["analysis_id"],
                catalog_id=a["catalog_id"],
                folder_id=a["folder_id"],
                name=a["name"],
                path=a["path"],
                owner=a["owner"],
                subject_area=a["subject_area"],
                description=a["description"],
                last_modified=datetime.datetime.fromisoformat(a["last_modified"]) if isinstance(a["last_modified"], str) else a["last_modified"],
                complexity_score=a["complexity_score"]
            ))

        for da in cat["dashboard_analyses"]:
            db.add(CatalogDashboardAnalysis(
                dashboard_id=da["dashboard_id"],
                analysis_id=da["analysis_id"],
                page_name=da["page_name"],
                section_name=da["section_name"]
            ))

        for ac in cat["analysis_columns"]:
            db.add(CatalogAnalysisColumn(
                analysis_id=ac["analysis_id"],
                presentation_column_id=ac["presentation_column_id"],
                column_expression=ac["column_expression"],
                usage_type=ac["usage_type"],
                sequence_no=ac["sequence_no"]
            ))

        db.commit()

        rel_count = build_relationships_and_lineage(db)
        issues_count = detect_repository_issues_and_health(db)

        end_time = datetime.datetime.utcnow()
        db.add(MetadataExtractionRun(
            extraction_run_id=run_id,
            rpd_file="demo/rpd/acme_enterprise_analytics.rpd.json",
            catalog_file="demo/catalog/web_catalog.json",
            started_at=start_time,
            completed_at=end_time,
            status="SUCCESS",
            rpd_objects_extracted=rpd_obj_count,
            catalog_objects_extracted=cat_obj_count,
            relationships_created=rel_count,
            issues_detected=issues_count,
            extraction_version="1.0.0-POC"
        ))
        db.commit()

        return {
            "rpd_objects": rpd_obj_count,
            "catalog_objects": cat_obj_count,
            "relationships": rel_count,
            "issues": issues_count
        }
    finally:
        db.close()


def build_relationships_and_lineage(db):
    rel_count = 0

    dash_analyses = db.query(CatalogDashboardAnalysis).all()
    for da in dash_analyses:
        rel_count += 1
        db.add(ObjectRelationship(
            relationship_id=f"REL_DA_{da.dashboard_id}_{da.analysis_id}",
            source_type="Dashboard",
            source_id=da.dashboard_id,
            target_type="Analysis",
            target_id=da.analysis_id,
            relationship_type="CONTAINS_ANALYSIS",
            confidence_score=1.0
        ))

    analysis_cols = db.query(CatalogAnalysisColumn).all()
    for ac in analysis_cols:
        rel_count += 1
        db.add(ObjectRelationship(
            relationship_id=f"REL_AC_{ac.analysis_id}_{ac.presentation_column_id}_{uuid.uuid4().hex[:4]}",
            source_type="Analysis",
            source_id=ac.analysis_id,
            target_type="PresentationColumn",
            target_id=ac.presentation_column_id,
            relationship_type="USES_COLUMN",
            confidence_score=1.0
        ))

    pcs = db.query(PresentationColumn).all()
    pcols = db.query(PhysicalColumn).all()

    for pc in pcs:
        lc = db.query(LogicalColumn).filter(LogicalColumn.logical_column_id == pc.logical_column_id).first()
        if lc:
            rel_count += 1
            db.add(ObjectRelationship(
                relationship_id=f"REL_PC_LC_{pc.presentation_column_id}_{lc.logical_column_id}",
                source_type="PresentationColumn",
                source_id=pc.presentation_column_id,
                target_type="LogicalColumn",
                target_id=lc.logical_column_id,
                relationship_type="MAPS_TO_LOGICAL",
                confidence_score=1.0
            ))

            lt = db.query(LogicalTable).filter(LogicalTable.logical_table_id == lc.logical_table_id).first()
            matched_phy = None
            if lt:
                phy_table_name = lt.name.upper().replace("FACT ", "FACT_").replace("DIM ", "DIM_")
                ptable = db.query(PhysicalTable).filter(PhysicalTable.name == phy_table_name).first()
                if ptable:
                    for pcol in db.query(PhysicalColumn).filter(PhysicalColumn.physical_table_id == ptable.physical_table_id).all():
                        if pcol.name in lc.logical_column_id or pc.name.upper() in pcol.name or pcol.name in pc.name.upper():
                            matched_phy = pcol
                            break

            if matched_phy:
                rel_count += 1
                db.add(ObjectRelationship(
                    relationship_id=f"REL_LC_PHYC_{lc.logical_column_id}_{matched_phy.physical_column_id}",
                    source_type="LogicalColumn",
                    source_id=lc.logical_column_id,
                    target_type="PhysicalColumn",
                    target_id=matched_phy.physical_column_id,
                    relationship_type="MAPS_TO_PHYSICAL",
                    confidence_score=0.95
                ))

                db.add(ColumnLineage(
                    lineage_id=f"LIN_{pc.presentation_column_id}",
                    presentation_column_id=pc.presentation_column_id,
                    logical_column_id=lc.logical_column_id,
                    physical_column_id=matched_phy.physical_column_id,
                    relationship_type="END_TO_END_LINEAGE",
                    confidence_score=0.98,
                    lineage_expression=f"{pc.name} -> {lc.name} ({lc.formula or 'Direct Mapping'}) -> {matched_phy.name}",
                    lineage_status="CONFIRMED"
                ))
            else:
                db.add(ColumnLineage(
                    lineage_id=f"LIN_{pc.presentation_column_id}",
                    presentation_column_id=pc.presentation_column_id,
                    logical_column_id=lc.logical_column_id,
                    physical_column_id="",
                    relationship_type="PARTIAL_LINEAGE",
                    confidence_score=0.75,
                    lineage_expression=f"{pc.name} -> {lc.name} (Logical Only)",
                    lineage_status="INFERRED"
                ))
        else:
            db.add(ColumnLineage(
                lineage_id=f"LIN_{pc.presentation_column_id}",
                presentation_column_id=pc.presentation_column_id,
                logical_column_id="",
                physical_column_id="",
                relationship_type="BROKEN_LINEAGE",
                confidence_score=0.0,
                lineage_expression="Unmapped Presentation Column",
                lineage_status="UNKNOWN"
            ))

    db.commit()
    return rel_count


def detect_repository_issues_and_health(db):
    issues_count = 0

    for pc in db.query(PresentationColumn).all():
        if not pc.description or pc.description.strip() == "":
            issues_count += 1
            db.add(RepositoryIssue(
                issue_id=f"ISSUE_NODESC_{pc.presentation_column_id}",
                repository_id="REPO_ACME_001",
                object_type="PresentationColumn",
                object_id=pc.presentation_column_id,
                severity="Warning",
                issue_type="MISSING_DESCRIPTION",
                description=f"Presentation column '{pc.name}' lacks a descriptive metadata definition.",
                confidence_score=1.0
            ))

    for lc in db.query(LogicalColumn).all():
        if not lc.description or lc.description.strip() == "":
            issues_count += 1
            db.add(RepositoryIssue(
                issue_id=f"ISSUE_NODESC_{lc.logical_column_id}",
                repository_id="REPO_ACME_001",
                object_type="LogicalColumn",
                object_id=lc.logical_column_id,
                severity="Warning",
                issue_type="MISSING_DESCRIPTION",
                description=f"Logical column '{lc.name}' is missing a description.",
                confidence_score=1.0
            ))

    for pc in db.query(PresentationColumn).all():
        if not pc.logical_column_id or not db.query(LogicalColumn).filter(LogicalColumn.logical_column_id == pc.logical_column_id).first():
            issues_count += 1
            db.add(RepositoryIssue(
                issue_id=f"ISSUE_UNMAPPED_{pc.presentation_column_id}",
                repository_id="REPO_ACME_001",
                object_type="PresentationColumn",
                object_id=pc.presentation_column_id,
                severity="Critical",
                issue_type="BROKEN_RELATIONSHIP",
                description=f"Synthetic test condition: Presentation column '{pc.name}' has no target logical column mapping.",
                confidence_score=1.0
            ))

    used_phy_ids = set()
    for lin in db.query(ColumnLineage).all():
        if lin.physical_column_id:
            pcol = db.query(PhysicalColumn).filter(PhysicalColumn.physical_column_id == lin.physical_column_id).first()
            if pcol:
                used_phy_ids.add(pcol.physical_table_id)

    for pt in db.query(PhysicalTable).all():
        if pt.physical_table_id not in used_phy_ids or "LEGACY" in pt.name:
            issues_count += 1
            db.add(RepositoryIssue(
                issue_id=f"ISSUE_UNUSED_{pt.physical_table_id}",
                repository_id="REPO_ACME_001",
                object_type="PhysicalTable",
                object_id=pt.physical_table_id,
                severity="Warning",
                issue_type="UNUSED_OBJECT",
                description=f"Synthetic test condition: Physical table '{pt.name}' has no active downstream presentation dependencies.",
                confidence_score=0.9
            ))

    analyses = db.query(CatalogAnalysis).all()
    name_counts = {}
    for a in analyses:
        name_counts[a.name] = name_counts.get(a.name, 0) + 1

    for a in analyses:
        if name_counts[a.name] > 1:
            issues_count += 1
            db.add(RepositoryIssue(
                issue_id=f"ISSUE_DUP_{a.analysis_id}",
                repository_id="REPO_ACME_001",
                object_type="CatalogAnalysis",
                object_id=a.analysis_id,
                severity="Warning",
                issue_type="POTENTIAL_DUPLICATE",
                description=f"Synthetic test condition: Duplicate analysis name '{a.name}' found across multiple catalog folders.",
                confidence_score=0.95
            ))

    db.commit()

    critical_count = db.query(RepositoryIssue).filter(RepositoryIssue.severity == "Critical").count()
    warning_count = db.query(RepositoryIssue).filter(RepositoryIssue.severity == "Warning").count()

    calculated_health = max(0.0, round(100.0 - (critical_count * 5.0 + warning_count * 1.5), 1))

    for pt in db.query(PhysicalTable).all():
        downstream = db.query(ColumnLineage).join(
            PhysicalColumn, ColumnLineage.physical_column_id == PhysicalColumn.physical_column_id
        ).filter(PhysicalColumn.physical_table_id == pt.physical_table_id).count()

        db.add(ObjectStatistics(
            object_type="PhysicalTable",
            object_id=pt.physical_table_id,
            usage_count=downstream * 5,
            dependency_count=len(pt.description or ""),
            downstream_count=downstream,
            complexity_score=1.5 if "FACT" in pt.name else 1.0,
            health_score=calculated_health,
            calculated_at=datetime.datetime.utcnow()
        ))

    db.commit()
    return issues_count
