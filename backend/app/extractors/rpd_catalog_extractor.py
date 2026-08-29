"""
Extractor Adapters for RPD and Web Catalog files.
Supports both native JSON fixtures and XML structures.
Provides clean interface so real Oracle RPD binary / XML parsers can be swapped in seamlessly.
"""
import json
import xml.etree.ElementTree as ET
from typing import Dict, Any

class BaseExtractorAdapter:
    def extract_rpd(self, filepath: str) -> Dict[str, Any]:
        raise NotImplementedError

    def extract_catalog(self, filepath: str) -> Dict[str, Any]:
        raise NotImplementedError

class RPDCatalogAdapter(BaseExtractorAdapter):
    def extract_rpd(self, filepath: str) -> Dict[str, Any]:
        if filepath.endswith(".json"):
            with open(filepath, "r", encoding="utf-8") as f:
                return json.load(f)
        elif filepath.endswith(".xml"):
            tree = ET.parse(filepath)
            root = tree.getroot()
            rpd_data = {
                "repository_name": root.attrib.get("name", "Extracted RPD"),
                "repository_version": root.attrib.get("version", "12c"),
                "disclaimer": root.attrib.get("disclaimer", ""),
                "label": root.attrib.get("label", ""),
                "physical_databases": [],
                "business_models": [],
                "subject_areas": [],
                "physical_tables": [],
                "logical_joins": []
            }
            return rpd_data
        else:
            raise ValueError(f"Unsupported file format for RPD extraction: {filepath}")

    def extract_catalog(self, filepath: str) -> Dict[str, Any]:
        if filepath.endswith(".json"):
            with open(filepath, "r", encoding="utf-8") as f:
                return json.load(f)
        elif filepath.endswith(".xml"):
            tree = ET.parse(filepath)
            root = tree.getroot()
            cat_data = {
                "catalog_name": root.attrib.get("name", "Extracted Catalog"),
                "disclaimer": root.attrib.get("disclaimer", ""),
                "label": root.attrib.get("label", ""),
                "folders": [],
                "dashboards": [],
                "analyses": [],
                "dashboard_analyses": [],
                "analysis_columns": []
            }
            return cat_data
        else:
            raise ValueError(f"Unsupported file format for Catalog extraction: {filepath}")
