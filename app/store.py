import sqlite3
import json
from pathlib import Path

DB_PATH = Path("data/elements.db")

def init_db():
    DB_PATH.parent.mkdir(exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS documents
                 (id INTEGER PRIMARY KEY, filepath TEXT, title TEXT, metadata TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS elements
                 (id INTEGER PRIMARY KEY, document_id INTEGER, element_type TEXT,
                  content TEXT, page INTEGER, source_location TEXT, FOREIGN KEY(document_id) REFERENCES documents(id))''')
    conn.commit()
    conn.close()

def add_document(filepath, title, metadata):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("INSERT INTO documents (filepath, title, metadata) VALUES (?, ?, ?)",
              (filepath, title, json.dumps(metadata)))
    doc_id = c.lastrowid
    conn.commit()
    conn.close()
    return doc_id

def add_element(document_id, element_type, content, page, source_location):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("INSERT INTO elements (document_id, element_type, content, page, source_location) VALUES (?, ?, ?, ?, ?)",
              (document_id, element_type, content, page, source_location))
    conn.commit()
    conn.close()
