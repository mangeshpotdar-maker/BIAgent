from sqlalchemy import create_engine, Column, String, Integer, Float, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.orm import declarative_base, sessionmaker
import datetime

Base = declarative_base()

class RPDRepository(Base):
    __tablename__ = "rpd_repository"
    repository_id = Column(String, primary_key=True)
    repository_name = Column(String)
    repository_version = Column(String)
    source_file = Column(String)
    source_hash = Column(String)
    imported_at = Column(DateTime, default=datetime.datetime.utcnow)
    extraction_status = Column(String)
    extraction_message = Column(Text)

class CatalogImport(Base):
    __tablename__ = "catalog_import"
    catalog_id = Column(String, primary_key=True)
    catalog_name = Column(String)
    source_file = Column(String)
    source_hash = Column(String)
    imported_at = Column(DateTime, default=datetime.datetime.utcnow)
    extraction_status = Column(String)
    extraction_message = Column(Text)

class MetadataExtractionRun(Base):
    __tablename__ = "metadata_extraction_run"
    extraction_run_id = Column(String, primary_key=True)
    rpd_file = Column(String)
    catalog_file = Column(String)
    started_at = Column(DateTime)
    completed_at = Column(DateTime)
    status = Column(String)
    rpd_objects_extracted = Column(Integer)
    catalog_objects_extracted = Column(Integer)
    relationships_created = Column(Integer)
    issues_detected = Column(Integer)
    extraction_version = Column(String)

class SubjectArea(Base):
    __tablename__ = "subject_area"
    subject_area_id = Column(String, primary_key=True)
    repository_id = Column(String, ForeignKey("rpd_repository.repository_id"))
    name = Column(String)
    description = Column(Text)
    business_model_id = Column(String)
    object_path = Column(String)
    is_enabled = Column(Boolean, default=True)

class PresentationTable(Base):
    __tablename__ = "presentation_table"
    presentation_table_id = Column(String, primary_key=True)
    subject_area_id = Column(String, ForeignKey("subject_area.subject_area_id"))
    name = Column(String)
    description = Column(Text)
    display_order = Column(Integer)

class PresentationColumn(Base):
    __tablename__ = "presentation_column"
    presentation_column_id = Column(String, primary_key=True)
    presentation_table_id = Column(String, ForeignKey("presentation_table.presentation_table_id"))
    name = Column(String)
    description = Column(Text)
    data_type = Column(String)
    logical_column_id = Column(String)
    display_order = Column(Integer)
    is_measure = Column(Boolean, default=False)

class BusinessModel(Base):
    __tablename__ = "business_model"
    business_model_id = Column(String, primary_key=True)
    repository_id = Column(String, ForeignKey("rpd_repository.repository_id"))
    name = Column(String)
    description = Column(Text)

class LogicalTable(Base):
    __tablename__ = "logical_table"
    logical_table_id = Column(String, primary_key=True)
    business_model_id = Column(String, ForeignKey("business_model.business_model_id"))
    name = Column(String)
    description = Column(Text)
    table_type = Column(String)
    logical_level = Column(String)

class LogicalColumn(Base):
    __tablename__ = "logical_column"
    logical_column_id = Column(String, primary_key=True)
    logical_table_id = Column(String, ForeignKey("logical_table.logical_table_id"))
    name = Column(String)
    description = Column(Text)
    formula = Column(Text)
    data_type = Column(String)
    aggregation_rule = Column(String)
    is_measure = Column(Boolean, default=False)
    is_calculated = Column(Boolean, default=False)

class LogicalJoin(Base):
    __tablename__ = "logical_join"
    logical_join_id = Column(String, primary_key=True)
    business_model_id = Column(String, ForeignKey("business_model.business_model_id"))
    left_table_id = Column(String)
    right_table_id = Column(String)
    join_expression = Column(Text)
    join_type = Column(String)
    cardinality = Column(String)

class PhysicalDatabase(Base):
    __tablename__ = "physical_database"
    physical_database_id = Column(String, primary_key=True)
    repository_id = Column(String, ForeignKey("rpd_repository.repository_id"))
    name = Column(String)
    database_type = Column(String)
    version = Column(String)

class PhysicalTable(Base):
    __tablename__ = "physical_table"
    physical_table_id = Column(String, primary_key=True)
    physical_database_id = Column(String, ForeignKey("physical_database.physical_database_id"))
    schema_name = Column(String)
    name = Column(String)
    alias_name = Column(String)
    description = Column(Text)
    table_type = Column(String)

class PhysicalColumn(Base):
    __tablename__ = "physical_column"
    physical_column_id = Column(String, primary_key=True)
    physical_table_id = Column(String, ForeignKey("physical_table.physical_table_id"))
    name = Column(String)
    data_type = Column(String)
    nullable = Column(Boolean, default=True)
    description = Column(Text)

class ConnectionPool(Base):
    __tablename__ = "connection_pool"
    connection_pool_id = Column(String, primary_key=True)
    physical_database_id = Column(String, ForeignKey("physical_database.physical_database_id"))
    name = Column(String)
    data_source = Column(String)
    username = Column(String)
    password_masked = Column(String)
    timeout_seconds = Column(Integer)
    max_connections = Column(Integer)

class CatalogFolder(Base):
    __tablename__ = "catalog_folder"
    folder_id = Column(String, primary_key=True)
    catalog_id = Column(String, ForeignKey("catalog_import.catalog_id"))
    parent_folder_id = Column(String)
    path = Column(String)
    name = Column(String)
    owner = Column(String)
    permissions = Column(String)

class CatalogDashboard(Base):
    __tablename__ = "catalog_dashboard"
    dashboard_id = Column(String, primary_key=True)
    catalog_id = Column(String, ForeignKey("catalog_import.catalog_id"))
    folder_id = Column(String)
    name = Column(String)
    path = Column(String)
    owner = Column(String)
    description = Column(Text)
    last_modified = Column(DateTime)

class CatalogAnalysis(Base):
    __tablename__ = "catalog_analysis"
    analysis_id = Column(String, primary_key=True)
    catalog_id = Column(String, ForeignKey("catalog_import.catalog_id"))
    folder_id = Column(String)
    name = Column(String)
    path = Column(String)
    owner = Column(String)
    subject_area = Column(String)
    description = Column(Text)
    last_modified = Column(DateTime)
    complexity_score = Column(Float)

class CatalogDashboardAnalysis(Base):
    __tablename__ = "catalog_dashboard_analysis"
    id = Column(Integer, primary_key=True, autoincrement=True)
    dashboard_id = Column(String)
    analysis_id = Column(String)
    page_name = Column(String)
    section_name = Column(String)

class CatalogAnalysisColumn(Base):
    __tablename__ = "catalog_analysis_column"
    id = Column(Integer, primary_key=True, autoincrement=True)
    analysis_id = Column(String)
    presentation_column_id = Column(String)
    column_expression = Column(String)
    usage_type = Column(String)
    sequence_no = Column(Integer)

class ColumnLineage(Base):
    __tablename__ = "column_lineage"
    lineage_id = Column(String, primary_key=True)
    presentation_column_id = Column(String)
    logical_column_id = Column(String)
    physical_column_id = Column(String)
    relationship_type = Column(String)
    confidence_score = Column(Float)
    lineage_expression = Column(Text)
    lineage_status = Column(String)

class ObjectRelationship(Base):
    __tablename__ = "object_relationship"
    relationship_id = Column(String, primary_key=True)
    source_type = Column(String)
    source_id = Column(String)
    target_type = Column(String)
    target_id = Column(String)
    relationship_type = Column(String)
    confidence_score = Column(Float)

class RepositoryIssue(Base):
    __tablename__ = "repository_issue"
    issue_id = Column(String, primary_key=True)
    repository_id = Column(String)
    object_type = Column(String)
    object_id = Column(String)
    severity = Column(String)
    issue_type = Column(String)
    description = Column(Text)
    confidence_score = Column(Float)
    detected_at = Column(DateTime, default=datetime.datetime.utcnow)

class ObjectStatistics(Base):
    __tablename__ = "object_statistics"
    id = Column(Integer, primary_key=True, autoincrement=True)
    object_type = Column(String)
    object_id = Column(String)
    usage_count = Column(Integer, default=0)
    dependency_count = Column(Integer, default=0)
    downstream_count = Column(Integer, default=0)
    complexity_score = Column(Float, default=1.0)
    health_score = Column(Float, default=100.0)
    calculated_at = Column(DateTime, default=datetime.datetime.utcnow)
