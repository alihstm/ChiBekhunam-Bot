import sqlite3

conn = sqlite3.connect("data/WhatShouldiRead.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS genres (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE,
    count INTEGER,
    description TEXT,
    link TEXT 
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS books (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT,
    author TEXT,
    summary TEXT,
    rating INTEGER,
    link TEXT,
    genre_id INTEGER,
    FOREIGN KEY (genre_id) REFERENCES genres (id)
)
""")

conn.commit()
conn.close()

print("✅ Database and tables created successfully!")

