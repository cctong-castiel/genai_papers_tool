import sqlite3
import pytest
import os
from datetime import datetime
from unittest.mock import patch, MagicMock
from genai_papers_tool.core.database.sqlite import PaperDatabase

@pytest.fixture
def db_path(tmp_path):
    return str(tmp_path / "test_papers.db")

@pytest.fixture
def paper_db(db_path):
    # Reset singleton for testing
    PaperDatabase._instance = None
    return PaperDatabase(db_path=db_path, table_name="test_papers")

def test_create_table(paper_db):
    # Table creation is handled in __init__
    with sqlite3.connect(paper_db.db_path) as conn:
        cursor = conn.execute(f"SELECT name FROM sqlite_master WHERE type='table' AND name='test_papers'")
        assert cursor.fetchone() is not None

def test_add_paper_and_is_paper_downloaded(paper_db):
    paper_id = "1234.5678"
    title = "Test Paper"
    authors = "Author A, Author B"
    updated = datetime.now().isoformat()
    published = datetime.now().isoformat()
    summary = "Summary"
    comment = "Comment"
    category = "cs.AI"
    pdf_url = "http://example.com/pdf"
    date = datetime.now()

    paper_db.add_paper(paper_id, title, authors, updated, published, summary, comment, category, pdf_url, date)
    
    assert paper_db.is_paper_downloaded(paper_id) is True
    assert paper_db.is_paper_downloaded("non_existent") is False

def test_add_paper_duplicate_id(paper_db):
    paper_id = "1234.5678"
    date = datetime.now()
    paper_db.add_paper(paper_id, "Title", "Authors", "upd", "pub", "sum", "com", "cat", "url", date)
    
    # Adding the same paper again should not raise error due to try-except in add_paper
    # but it should log an error. We can check if it still exists.
    paper_db.add_paper(paper_id, "Title 2", "Authors 2", "upd", "pub", "sum", "com", "cat", "url", date)
    
    info = paper_db.get_paper_info()
    assert paper_id in info
    assert info[paper_id]["title"] == "Title"

def test_get_paper_info(paper_db):
    paper_id = "9999.9999"
    date = datetime.now()
    paper_db.add_paper(paper_id, "Info Paper", "Author X", "upd", "pub", "summary", "comment", "cat", "url", date)
    
    info = paper_db.get_paper_info()
    assert paper_id in info
    assert info[paper_id]["title"] == "Info Paper"
    assert info[paper_id]["authors"] == "Author X"

def test_drop_table(paper_db):
    paper_id = "1111.1111"
    date = datetime.now()
    paper_db.add_paper(paper_id, "Title", "Authors", "upd", "pub", "sum", "com", "cat", "url", date)
    
    paper_db.drop_table()
    
    # After drop and recreate, the table should be empty
    assert paper_db.is_paper_downloaded(paper_id) is False
    with sqlite3.connect(paper_db.db_path) as conn:
        cursor = conn.execute(f"SELECT name FROM sqlite_master WHERE type='table' AND name='test_papers'")
        assert cursor.fetchone() is not None

def test_singleton_behavior(db_path):
    PaperDatabase._instance = None
    db1 = PaperDatabase(db_path=db_path, table_name="table1")
    db2 = PaperDatabase(db_path=db_path, table_name="table2")
    
    assert db1 is db2
    assert db1.table_name == "table1" # Note: __init__ doesn't run again, so table_name remains table1
