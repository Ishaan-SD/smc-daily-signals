import sqlite3
import pandas as pd
from datetime import datetime

class DatabaseManager:
    def __init__(self, db_name="smc_tracker.db"):
        self.conn = sqlite3.connect(db_name, check_same_thread=False)
        self.create_tables()

    # Inside db_manager.py

    def create_tables(self):
        cursor = self.conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS watchlist (
                ticker TEXT PRIMARY KEY,
                asset_class TEXT
            )
        ''')
        
        # Add a UNIQUE constraint to the signal_history table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS signal_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT,
                ticker TEXT,
                signal_type TEXT,
                price REAL,
                UNIQUE(date, ticker, signal_type)
            )
        ''')
        
        # Add a settings table for persistent configurations
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT
            )
        ''')
        self.conn.commit()

    def save_signals(self, signals: list):
        for sig in signals:
            # Change to 'INSERT OR IGNORE'
            self.conn.execute(
                "INSERT OR IGNORE INTO signal_history (date, ticker, signal_type, price) VALUES (?, ?, ?, ?)",
                (sig['date'], sig['ticker'], sig['signal_type'], sig['price'])
            )
        self.conn.commit()

    def add_ticker(self, ticker: str, asset_class: str):
        try:
            self.conn.execute("INSERT INTO watchlist (ticker, asset_class) VALUES (?, ?)", (ticker, asset_class))
            self.conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False # Ticker already exists

    def remove_ticker(self, ticker: str):
        self.conn.execute("DELETE FROM watchlist WHERE ticker = ?", (ticker,))
        self.conn.commit()

    def get_watchlist(self) -> list:
        cursor = self.conn.execute("SELECT ticker FROM watchlist")
        return [row[0] for row in cursor.fetchall()]

    def get_signal_history(self) -> pd.DataFrame:
        query = "SELECT date, ticker, signal_type, price FROM signal_history ORDER BY date DESC"
        return pd.read_sql_query(query, self.conn)

    def get_setting(self, key: str, default: str = "") -> str:
        cursor = self.conn.execute("SELECT value FROM settings WHERE key = ?", (key,))
        row = cursor.fetchone()
        return row[0] if row else default

    def set_setting(self, key: str, value: str):
        self.conn.execute("INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)", (key, value))
        self.conn.commit()