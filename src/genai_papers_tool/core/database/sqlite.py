import sqlite3
import logging
from datetime import datetime

from genai_papers_tool.core.database.base import BasePaperDatabase


logger = logging.getLogger(__name__)

# 1. Define how to adapt Python datetime types into SQLite strings
sqlite3.register_adapter(datetime.date, lambda val: val.isoformat())
sqlite3.register_adapter(datetime, lambda val: val.isoformat())

# 2. Define how to convert SQLite strings back into Python types
sqlite3.register_converter("date", lambda val: datetime.date.fromisoformat(val.decode("utf-8")))
sqlite3.register_converter("timestamp", lambda val: datetime.datetime.fromisoformat(val.decode("utf-8")))

class PaperDatabase(BasePaperDatabase):
    _instance = None

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super(PaperDatabase, cls).__new__(cls)
            # Flag to ensure __init__ logic only runs once
            cls._instance._initialized = False
        return cls._instance

    def __init__(self, db_path="papers.db", table_name="papers_index"):
        if self._initialized:
            logger.info("PaperDatabase instance already initialized. Skipping re-initialization.")
            return
        
        self.db_path = db_path
        self.table_name = table_name
        self._create_table()
        self._initialized = True
        logger.info(f"Database initialized at {self.db_path}")

    def _get_connection(self):
        conn = sqlite3.connect(self.db_path, timeout=30)
        conn.execute("PRAGMA journal_mode=WAL;")
        return conn

    def _create_table(self):
        logger.info(f"Creating table {self.table_name} if it does not exist.")
        query = f'''
            CREATE TABLE IF NOT EXISTS {self.table_name} (
                paper_id TEXT PRIMARY KEY,
                title TEXT,
                authors TEXT,
                updated_timestamp TEXT,
                published_timestamp TEXT,
                summary TEXT,
                comment TEXT,
                primary_category TEXT,
                pdf_url TEXT,
                download_date TIMESTAMP
            )
        '''
        with self._get_connection() as conn:
            conn.execute(query)

    def is_paper_downloaded(self, paper_id: str):
        logger.info(f"Checking if paper with ID {paper_id} is downloaded.")
        query = f'SELECT 1 FROM {self.table_name} WHERE paper_id = ?'
        with self._get_connection() as conn:
            cursor = conn.execute(query, (paper_id,))
            return cursor.fetchone() is not None

    def add_paper(self, paper_id: str, title: str, authors: str, updated_timestamp: str, published_timestamp: str, summary: str, comment: str, primary_category: str, pdf_url: str, date: datetime):
        logger.info(f"Adding paper with ID {paper_id} to the database.")
        query = f'INSERT INTO {self.table_name} VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)'
        try:
            with self._get_connection() as conn:
                conn.execute(query, (paper_id, title, authors, updated_timestamp, published_timestamp, summary, comment, primary_category, pdf_url, date))
        except sqlite3.IntegrityError:
            logger.error(f"Paper with ID {paper_id} already exists in the database.")

    def get_paper_info(self):
        logger.info(f"Fetching all paper information from table {self.table_name}.")
        query = f'SELECT * FROM {self.table_name}'
        with self._get_connection() as conn:
            cursor = conn.execute(query)
            return {row[0]: {"title": row[1], "authors": row[2], "updated_timestamp": row[3], "published_timestamp": row[4], "summary": row[5], "comment": row[6], "primary_category": row[7], "pdf_url": row[8], "download_date": row[9]} for row in cursor.fetchall()}

    def drop_table(self):
        """Drops the table and immediately recreates it to prevent 'table not found' errors."""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(f"DROP TABLE IF EXISTS {self.table_name}")
        # Crucial: Re-create the table immediately after dropping
        self._create_table()
        print(f"Table {self.table_name} dropped and recreated.")


if __name__ == "__main__":
    db = PaperDatabase(table_name="papers_index_test")
    db.drop_table()  # Clear the table for testing
    db.add_paper("1234.56789", "Sample Paper", "Author One, Author Two", "2024-06-01", "2024-06-01", "This is a sample paper.", "This is a sample comment.", "cs.CV", "http://example.com/paper.pdf", datetime.now())
    print(db.is_paper_downloaded("1234.56789"))  # Should print True
    print(db.is_paper_downloaded("9876.54321"))  # Should print False