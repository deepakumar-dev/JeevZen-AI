"""
JeevZen AI - Database Management

Handles analysis history, dashboard statistics,
search, filtering and saved report retrieval.

Database: SQLite
"""

import sqlite3
import json
from pathlib import Path
from datetime import datetime, timedelta


# --------------------------------------------------
# PROJECT DATABASE LOCATION
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

# Keep the existing database filename to preserve history.
DATABASE_PATH = BASE_DIR / "data" / "jeevshield.db"


# --------------------------------------------------
# DATABASE CONNECTION
# --------------------------------------------------

def get_connection():
    """Create and return a database connection."""

    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row

    return connection


# --------------------------------------------------
# INITIALIZE DATABASE
# --------------------------------------------------

def initialize_database():
    """Create the analysis history table if it does not exist."""

    connection = get_connection()

    try:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS analysis_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                module TEXT NOT NULL,
                input_summary TEXT,
                risk_level TEXT,
                verdict TEXT,
                result_json TEXT,
                created_at TEXT NOT NULL
            )
        """)

        connection.commit()

    finally:
        connection.close()


# --------------------------------------------------
# SAVE ANALYSIS
# --------------------------------------------------

def save_analysis(module, input_summary, risk_level, verdict, result):
    """Save one AI analysis result permanently."""

    connection = get_connection()

    try:
        result_json = json.dumps(
            result,
            ensure_ascii=False,
            default=str
        )

        connection.execute("""
            INSERT INTO analysis_history (
                module,
                input_summary,
                risk_level,
                verdict,
                result_json,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            module,
            input_summary,
            risk_level,
            verdict,
            result_json,
            datetime.now().astimezone().isoformat(timespec="seconds")
        ))

        connection.commit()

    finally:
        connection.close()


# --------------------------------------------------
# GET ANALYSIS HISTORY
# --------------------------------------------------

def get_analysis_history(limit=100):
    """Retrieve the latest saved analyses."""

    connection = get_connection()

    try:
        rows = connection.execute("""
            SELECT *
            FROM analysis_history
            ORDER BY id DESC
            LIMIT ?
        """, (limit,)).fetchall()

        return [dict(row) for row in rows]

    finally:
        connection.close()


# --------------------------------------------------
# ANALYSIS SUMMARY
# --------------------------------------------------

def get_analysis_summary():
    """Get analysis counts grouped by risk level."""

    connection = get_connection()

    try:
        rows = connection.execute("""
            SELECT risk_level, COUNT(*) AS total
            FROM analysis_history
            GROUP BY risk_level
        """).fetchall()

        return {
            row["risk_level"] or "Unknown": row["total"]
            for row in rows
        }

    finally:
        connection.close()


# --------------------------------------------------
# DASHBOARD STATISTICS
# --------------------------------------------------

def get_dashboard_stats(days=7):
    """Return totals, risk/module counts and daily activity."""

    days = max(1, min(int(days), 90))

    connection = get_connection()

    try:
        total_row = connection.execute("""
            SELECT COUNT(*) AS total
            FROM analysis_history
        """).fetchone()

        risk_rows = connection.execute("""
            SELECT risk_level, COUNT(*) AS total
            FROM analysis_history
            GROUP BY risk_level
        """).fetchall()

        module_rows = connection.execute("""
            SELECT module, COUNT(*) AS total
            FROM analysis_history
            GROUP BY module
            ORDER BY total DESC, module ASC
        """).fetchall()

        daily_rows = connection.execute("""
            SELECT date(created_at) AS analysis_date, COUNT(*) AS total
            FROM analysis_history
            WHERE date(created_at) >= date('now', ?)
            GROUP BY date(created_at)
            ORDER BY analysis_date ASC
        """, (f"-{days - 1} days",)).fetchall()

        daily_lookup = {
            row["analysis_date"]: row["total"]
            for row in daily_rows
            if row["analysis_date"]
        }

        today = datetime.now().date()

        daily_trend = []

        for offset in range(days - 1, -1, -1):

            day = today - timedelta(days=offset)
            day_key = day.isoformat()

            daily_trend.append({
                "date": day.strftime("%d %b"),
                "total": daily_lookup.get(day_key, 0),
            })

        return {
            "total_analyses": total_row["total"] if total_row else 0,

            "risk_counts": {
                (row["risk_level"] or "UNKNOWN").strip().upper(): row["total"]
                for row in risk_rows
            },

            "module_counts": {
                row["module"] or "Unknown": row["total"]
                for row in module_rows
            },

            "daily_trend": daily_trend,
        }

    finally:
        connection.close()


# --------------------------------------------------
# SEARCH AND FILTER ANALYSIS HISTORY
# --------------------------------------------------

def search_analysis_history(
    search_text="",
    module="All",
    risk_level="All",
    limit=500,
):
    """Search and filter saved reports without changing stored records."""

    limit = max(1, min(int(limit), 2000))

    conditions = []
    parameters = []

    # Module filter
    if module and module != "All":

        conditions.append("module = ?")
        parameters.append(module)

    # Risk level filter
    if risk_level and risk_level != "All":

        if risk_level == "UNKNOWN":

            conditions.append(
                "(risk_level IS NULL OR TRIM(risk_level) = '' "
                "OR UPPER(risk_level) IN (?, ?))"
            )

            parameters.extend(["UNKNOWN", "NOT AVAILABLE"])

        else:

            conditions.append("UPPER(risk_level) = ?")
            parameters.append(str(risk_level).upper())

    # Search text
    search_text = (search_text or "").strip()

    if search_text:

        conditions.append("""
            (
                module LIKE ?
                OR input_summary LIKE ?
                OR verdict LIKE ?
                OR result_json LIKE ?
            )
        """)

        pattern = f"%{search_text}%"

        parameters.extend([
            pattern,
            pattern,
            pattern,
            pattern
        ])

    # Build WHERE clause
    where_clause = (
        "WHERE " + " AND ".join(conditions)
        if conditions
        else ""
    )

    connection = get_connection()

    try:

        rows = connection.execute(
            f"""
                SELECT *
                FROM analysis_history
                {where_clause}
                ORDER BY id DESC
                LIMIT ?
            """,
            (*parameters, limit),
        ).fetchall()

        return [dict(row) for row in rows]

    finally:
        connection.close()