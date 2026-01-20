"""
Database Helper Module

Provides database functionality for storing and retrieving research data.
"""

import os
import sqlite3
import json
from datetime import datetime
from typing import List, Dict, Optional


class DatabaseHelper:
    """Helper class for managing research data in SQLite database."""

    def __init__(self, db_path=None):
        """
        Initialize the DatabaseHelper.

        Args:
            db_path (str, optional): Path to the SQLite database file.
                                    Defaults to 'research.db' in the current directory.
        """
        self.db_path = db_path or os.getenv('DATABASE_URL', 'research.db')
        # Remove sqlite:/// prefix if present
        if self.db_path.startswith('sqlite:///'):
            self.db_path = self.db_path.replace('sqlite:///', '')

        self._initialize_database()

    def _initialize_database(self):
        """Create the research table if it doesn't exist."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS research (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    topic TEXT NOT NULL,
                    response TEXT NOT NULL,
                    model TEXT,
                    input_tokens INTEGER,
                    output_tokens INTEGER,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            conn.commit()

    def save_research(self, research_data: Dict) -> int:
        """
        Save research data to the database.

        Args:
            research_data (dict): Dictionary containing research information with keys:
                - topic (str): Research topic
                - response (str): Research response
                - model (str): Model used
                - usage (dict): Token usage information

        Returns:
            int: ID of the inserted record
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO research (topic, response, model, input_tokens, output_tokens)
                VALUES (?, ?, ?, ?, ?)
            ''', (
                research_data['topic'],
                research_data['response'],
                research_data.get('model', ''),
                research_data.get('usage', {}).get('input_tokens', 0),
                research_data.get('usage', {}).get('output_tokens', 0)
            ))
            conn.commit()
            return cursor.lastrowid

    def get_recent_research(self, limit: int = 10) -> List[Dict]:
        """
        Retrieve the most recent research records.

        Args:
            limit (int): Maximum number of records to retrieve

        Returns:
            list: List of research records as dictionaries
        """
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute('''
                SELECT id, topic, response, model, input_tokens, output_tokens, created_at
                FROM research
                ORDER BY created_at DESC
                LIMIT ?
            ''', (limit,))

            rows = cursor.fetchall()
            return [dict(row) for row in rows]

    def get_research_by_id(self, research_id: int) -> Optional[Dict]:
        """
        Retrieve a specific research record by ID.

        Args:
            research_id (int): The ID of the research record

        Returns:
            dict: Research record or None if not found
        """
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute('''
                SELECT id, topic, response, model, input_tokens, output_tokens, created_at
                FROM research
                WHERE id = ?
            ''', (research_id,))

            row = cursor.fetchone()
            return dict(row) if row else None

    def search_research(self, keyword: str, limit: int = 10) -> List[Dict]:
        """
        Search for research records containing a keyword in the topic.

        Args:
            keyword (str): Keyword to search for
            limit (int): Maximum number of records to retrieve

        Returns:
            list: List of matching research records
        """
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute('''
                SELECT id, topic, response, model, input_tokens, output_tokens, created_at
                FROM research
                WHERE topic LIKE ?
                ORDER BY created_at DESC
                LIMIT ?
            ''', (f'%{keyword}%', limit))

            rows = cursor.fetchall()
            return [dict(row) for row in rows]

    def delete_research(self, research_id: int) -> bool:
        """
        Delete a research record by ID.

        Args:
            research_id (int): The ID of the research record to delete

        Returns:
            bool: True if deleted, False if not found
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('DELETE FROM research WHERE id = ?', (research_id,))
            conn.commit()
            return cursor.rowcount > 0

    def get_statistics(self) -> Dict:
        """
        Get statistics about the research database.

        Returns:
            dict: Statistics including total records, total tokens, etc.
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()

            # Total records
            cursor.execute('SELECT COUNT(*) FROM research')
            total_records = cursor.fetchone()[0]

            # Total tokens
            cursor.execute('''
                SELECT
                    SUM(input_tokens) as total_input,
                    SUM(output_tokens) as total_output
                FROM research
            ''')
            tokens = cursor.fetchone()

            # Most recent research
            cursor.execute('SELECT created_at FROM research ORDER BY created_at DESC LIMIT 1')
            latest = cursor.fetchone()

            return {
                'total_records': total_records,
                'total_input_tokens': tokens[0] or 0,
                'total_output_tokens': tokens[1] or 0,
                'latest_research': latest[0] if latest else None
            }

    def clear_all_research(self) -> int:
        """
        Delete all research records from the database.

        WARNING: This operation cannot be undone.

        Returns:
            int: Number of records deleted
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('DELETE FROM research')
            deleted_count = cursor.rowcount
            conn.commit()
            return deleted_count
