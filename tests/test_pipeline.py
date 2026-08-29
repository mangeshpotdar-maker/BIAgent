import pytest
from backend.app.engine.db_loader import populate_database_from_demo, SessionLocal
from backend.app.models.schema import SubjectArea, CatalogDashboard, RepositoryIssue, PhysicalTable
from backend.app.engine.nl_query_service import NaturalLanguageQueryService

@pytest.fixture(scope="module")
def setup_database():
    populate_database_from_demo()
    db = SessionLocal()
    yield db
    db.close()

def test_subject_area_extraction(setup_database):
    db = setup_database
    count = db.query(SubjectArea).count()
    assert count >= 5

def test_dashboard_extraction(setup_database):
    db = setup_database
    count = db.query(CatalogDashboard).count()
    assert count >= 15

def test_unused_object_detection(setup_database):
    db = setup_database
    unused = db.query(RepositoryIssue).filter(RepositoryIssue.issue_type == "UNUSED_OBJECT").all()
    assert len(unused) > 0

def test_duplicate_detection(setup_database):
    db = setup_database
    dups = db.query(RepositoryIssue).filter(RepositoryIssue.issue_type == "POTENTIAL_DUPLICATE").all()
    assert len(dups) > 0

def test_nl_query_service(setup_database):
    db = setup_database
    service = NaturalLanguageQueryService(db)
    res = service.query("Give me an overview of the repository")
    assert res["intent"] == "REPOSITORY_OVERVIEW"
    assert "health_score" in res["data"]
