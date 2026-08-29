# OBIEE / OAS Repository Intelligence — Metadata Schema Specification

This document defines the relational metadata database schema stored in SQLite.

## Table Definitions

### RPD_REPOSITORY
- `repository_id` (STRING, Primary Key)
- `repository_name` (STRING)
- `repository_version` (STRING)
- `source_file` (STRING)
- `source_hash` (STRING)
- `imported_at` (DATETIME)
- `extraction_status` (STRING)
- `extraction_message` (TEXT)

### CATALOG_IMPORT
- `catalog_id` (STRING, Primary Key)
- `catalog_name` (STRING)
- `source_file` (STRING)
- `source_hash` (STRING)
- `imported_at` (DATETIME)
- `extraction_status` (STRING)
- `extraction_message` (TEXT)

### METADATA_EXTRACTION_RUN
- `extraction_run_id` (STRING, Primary Key)
- `rpd_file` (STRING)
- `catalog_file` (STRING)
- `started_at` (DATETIME)
- `completed_at` (DATETIME)
- `status` (STRING)
- `rpd_objects_extracted` (INTEGER)
- `catalog_objects_extracted` (INTEGER)
- `relationships_created` (INTEGER)
- `issues_detected` (INTEGER)
- `extraction_version` (STRING)
