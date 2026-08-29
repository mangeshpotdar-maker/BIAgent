# OBIEE / OAS Repository Intelligence — Architecture Overview

## 1. Executive Summary
The **OBIEE / OAS Repository Intelligence** platform converts complex Oracle Business Intelligence Enterprise Edition (OBIEE) and Oracle Analytics Server (OAS) RPD binary/XML metadata and Web Catalog structures into a high-performance BI Metadata Intelligence Layer.

It provides data lineage, impact analysis, health scoring, natural-language query intelligence, search, and repository issue identification.

---

## 2. End-to-End Pipeline Architecture

```text
+-------------------+      +-------------------+
|     DEMO RPD      |      | DEMO WEB CATALOG  |
| (XML/Binary/Fixt) |      | (Web Catalog Xml) |
+---------+---------+      +---------+---------+
          |                          |
          +------------+-------------+
                       |
                       v
            [ Validation Layer ]
                       |
                       v
         [ Metadata Extraction Engine ]
                       |
                       v
        [ Structured Metadata DB (SQLite) ]
                       |
                       v
           [ Relationship Engine ]
                       |
                       v
             [ Lineage Engine ]
                       |
                       v
    [ Repository Intelligence & Health Engine ]
                       |
           +-----------+-----------+
           |                       |
           v                       v
     [ Search API ]       [ AI / Natural Language ]
           |                       |
           +-----------+-----------+
                       |
                       v
       [ React + TypeScript Web Dashboard ]
```
