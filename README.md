# OBIEE / OAS REPOSITORY INTELLIGENCE POC

An enterprise BI metadata intelligence layer and natural-language observability platform for Oracle Business Intelligence Enterprise Edition (OBIEE) and Oracle Analytics Server (OAS) RPD repositories and Web Catalogs.

> **DEMO / SYNTHETIC DATA DISCLAIMER**
> Synthetic RPD fixture used because Oracle RPD creation tooling is not available in this environment. All metadata and demo objects are clearly labelled **DEMO / SYNTHETIC — NOT PRODUCTION DATA**.

---

## 1. Pipeline Architecture

```text
DEMO RPD (acme_enterprise_analytics) + DEMO WEB CATALOG (web_catalog)
                           ↓
                   VALIDATION LAYER
                           ↓
              METADATA EXTRACTION ENGINE
                           ↓
             STRUCTURED METADATA DATABASE (SQLite)
                           ↓
                   RELATIONSHIP ENGINE
                           ↓
                     LINEAGE ENGINE
                           ↓
             REPOSITORY INTELLIGENCE & HEALTH
                           ↓
                  SEARCH & AI QUERY API
                           ↓
             REACT + TYPESCRIPT DASHBOARD
```

---

## 2. Quick Start / How to Run

### Step 1: Install Dependencies & Setup Database
```bash
# Install Python backend dependencies
pip install fastapi uvicorn sqlalchemy pydantic pytest

# Install Node.js frontend dependencies
cd frontend && npm install && cd ..
```

### Step 2: Generate Demo Metadata & Populate Database
```bash
# Generate synthetic RPD and Web Catalog JSON/XML fixtures
python3 demo/generate_demo_data.py

# Populate SQLite metadata database and run intelligence engines
python3 tests/run_acceptance_test.py
```

### Step 3: Build & Start Application
```bash
# Build frontend static distribution
cd frontend && ./node_modules/.bin/vite build && cd ..

# Start backend FastAPI server
PYTHONPATH=. python3 -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 &

# Start static web server for frontend UI
cd frontend/dist && python3 -m http.server 3000 &
```

Open your browser at [http://localhost:3000](http://localhost:3000).

---

## 3. Key Capabilities Demonstrated

1. **Executive Dashboard & Architecture Overview**: Dynamic KPIs calculating Subject Areas (5), Dashboards (20), Analyses (105), Logical Tables (18), Logical Columns (110), Physical Tables (14), Physical Columns (99), and Repository Health Score (77/100).
2. **Global Metadata Search**: Search for terms like `Revenue`, `Customer`, or `FACT_SALES`.
3. **Ask Repository Intelligence AI**: Natural language query engine supporting repository overview, column lineage, impact analysis, unused objects, and duplicate detection.
4. **End-to-End Lineage Visualizer**: Traces `Net Revenue` from physical column `FACT_SALES.NET_AMOUNT` up through presentation layer and analyses to executive dashboards.
5. **Impact Analysis Simulation**: Evaluates downstream impacts on dashboards, analyses, and subject areas when modifying target physical tables like `FACT_SALES`.
6. **Repository Health & Quality Detector**: Identifies missing metadata descriptions, broken mappings, unused legacy tables (`FACT_LEGACY_SALES`), and duplicate analysis names.
7. **Demo Environment Reset**: Recreates the entire dataset on demand from source fixtures.
8. **Automated Acceptance Test Dashboard**: Displays 100% pass rate across all pipeline acceptance tests.
