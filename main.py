import sqlite3
from cryptography.fernet import Fernet
from transformers import pipeline
import markdown
import os

# Initialize DB
conn = sqlite3.connect("journal.db")
cursor = conn.cursor()
cursor.execute("""
    CREATE TABLE IF NOT EXISTS entries (
        id INTEGER PRIMARY KEY,
        encrypted_content BLOB,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
    )
""")
conn.commit()

# Encryption
key = Fernet.generate_key()
cipher = Fernet(key)

# AI Summarization
summarizer = pipeline("summarization", model="facebook/bart-large-cnn")

def encrypt(text):
    return cipher.encrypt(text.encode())

def decrypt(encrypted_text):
    return cipher.decrypt(encrypted_text).decode()

def add_entry(content):
    encrypted = encrypt(content)
    cursor.execute("INSERT INTO entries (encrypted_content) VALUES (?)", (encrypted,))
    conn.commit()

def summarize_entry(entry_id):
    cursor.execute("SELECT encrypted_content FROM entries WHERE id=?", (entry_id,))
    encrypted = cursor.fetchone()[0]
    content = decrypt(encrypted)
    summary = summarizer(content, max_length=130, min_length=30, do_sample=False)
    return summary[0]["summary_text"]

# Example Usage
if __name__ == "__main__":
    add_entry("Today I built an autonomous AI agent. It was challenging but rewarding.")
    print(summarize_entry(1))