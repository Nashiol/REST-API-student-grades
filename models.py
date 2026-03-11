"""
models.py — Database CRUD operations for grade records.
"""
from typing import Optional
from database import get_connection


def row_to_dict(row) -> dict:
    """Convert a sqlite3.Row to a plain dict."""
    return dict(row)


def get_grades_for_student(student_id: str) -> list[dict]:
    """Return all grades for the given student_id, ordered by created_at desc."""
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM grades WHERE student_id = ? ORDER BY created_at DESC",
            (student_id,),
        ).fetchall()
    return [row_to_dict(r) for r in rows]


def add_grade(student_id: str, subject: str, score: float, grade_letter: str) -> dict:
    """Insert a new grade record and return it as a dict."""
    with get_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO grades (student_id, subject, score, grade_letter, created_at)
            VALUES (?, ?, ?, ?, datetime('now'))
            """,
            (student_id, subject, score, grade_letter),
        )
        conn.commit()
        row = conn.execute(
            "SELECT * FROM grades WHERE id = ?", (cursor.lastrowid,)
        ).fetchone()
    return row_to_dict(row)


def get_grade(grade_id: int, student_id: str) -> Optional[dict]:
    """Return a single grade by id & student_id, or None if not found."""
    with get_connection() as conn:
        row = conn.execute(
            "SELECT * FROM grades WHERE id = ? AND student_id = ?",
            (grade_id, student_id),
        ).fetchone()
    return row_to_dict(row) if row else None


def delete_grade(grade_id: int, student_id: str) -> bool:
    """
    Delete a grade by id & student_id.
    Returns True if a row was deleted, False if the row did not exist.
    """
    with get_connection() as conn:
        cursor = conn.execute(
            "DELETE FROM grades WHERE id = ? AND student_id = ?",
            (grade_id, student_id),
        )
        conn.commit()
    return cursor.rowcount > 0
