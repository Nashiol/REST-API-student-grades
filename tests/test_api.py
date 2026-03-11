"""
tests/test_api.py — pytest test suite for the Student Grades API.
"""
import pytest
from app import create_app


@pytest.fixture
def client(tmp_path, monkeypatch):
    """
    Create a test Flask client backed by a temporary SQLite database.
    Each test function gets a fresh, isolated database.
    """
    db_file = str(tmp_path / "test_grades.db")
    monkeypatch.setenv("GRADES_DB", db_file)  # future-proof env override
    import database
    monkeypatch.setattr(database, "DB_PATH", db_file)

    app = create_app(testing=True)
    with app.test_client() as c:
        yield c


# ──────────────────────────────────────────────────────────────────────────────
# Helper
# ──────────────────────────────────────────────────────────────────────────────

def add_grade(client, student_id="S001", subject="Math", score=85.0):
    """Convenience: POST a grade and return the response."""
    return client.post(
        f"/students/{student_id}/grades",
        json={"subject": subject, "score": score},
        content_type="application/json",
    )


# ──────────────────────────────────────────────────────────────────────────────
# GET /students/<id>/grades
# ──────────────────────────────────────────────────────────────────────────────

class TestListGrades:
    def test_empty_list_for_new_student(self, client):
        """A brand-new student should have zero grades."""
        res = client.get("/students/S001/grades")
        assert res.status_code == 200
        body = res.get_json()
        assert body["student_id"] == "S001"
        assert body["grades"] == []

    def test_returns_added_grades(self, client):
        """After adding two grades the list should contain both."""
        add_grade(client, subject="Math", score=90)
        add_grade(client, subject="Science", score=75)
        res = client.get("/students/S001/grades")
        assert res.status_code == 200
        assert len(res.get_json()["grades"]) == 2

    def test_grades_isolated_per_student(self, client):
        """Grades for S001 must not appear when querying S002."""
        add_grade(client, student_id="S001")
        res = client.get("/students/S002/grades")
        assert res.get_json()["grades"] == []


# ──────────────────────────────────────────────────────────────────────────────
# POST /students/<id>/grades
# ──────────────────────────────────────────────────────────────────────────────

class TestAddGrade:
    def test_creates_grade_successfully(self, client):
        """Valid payload should return 201 with the created grade."""
        res = add_grade(client, subject="History", score=72)
        assert res.status_code == 201
        body = res.get_json()
        assert body["subject"] == "History"
        assert body["score"] == 72.0
        assert body["grade_letter"] == "C"
        assert body["student_id"] == "S001"
        assert "id" in body
        assert "created_at" in body

    def test_score_boundary_zero(self, client):
        res = add_grade(client, score=0)
        assert res.status_code == 201
        assert res.get_json()["grade_letter"] == "F"

    def test_score_boundary_100(self, client):
        res = add_grade(client, score=100)
        assert res.status_code == 201
        assert res.get_json()["grade_letter"] == "A"

    def test_missing_subject_returns_422(self, client):
        res = client.post(
            "/students/S001/grades",
            json={"score": 80},
            content_type="application/json",
        )
        assert res.status_code == 422
        body = res.get_json()
        assert "subject" in body["messages"]

    def test_missing_score_returns_422(self, client):
        res = client.post(
            "/students/S001/grades",
            json={"subject": "Art"},
            content_type="application/json",
        )
        assert res.status_code == 422
        assert "score" in res.get_json()["messages"]

    def test_score_out_of_range_returns_422(self, client):
        res = client.post(
            "/students/S001/grades",
            json={"subject": "PE", "score": 110},
            content_type="application/json",
        )
        assert res.status_code == 422

    def test_score_negative_returns_422(self, client):
        res = client.post(
            "/students/S001/grades",
            json={"subject": "PE", "score": -5},
            content_type="application/json",
        )
        assert res.status_code == 422

    def test_wrong_content_type_returns_400(self, client):
        res = client.post(
            "/students/S001/grades",
            data="subject=Math&score=80",
            content_type="application/x-www-form-urlencoded",
        )
        assert res.status_code == 400

    def test_invalid_json_returns_400(self, client):
        res = client.post(
            "/students/S001/grades",
            data="not json",
            content_type="application/json",
        )
        assert res.status_code == 400

    def test_non_string_subject_returns_422(self, client):
        res = client.post(
            "/students/S001/grades",
            json={"subject": 123, "score": 80},
            content_type="application/json",
        )
        assert res.status_code == 422

    def test_empty_subject_returns_422(self, client):
        res = client.post(
            "/students/S001/grades",
            json={"subject": "   ", "score": 80},
            content_type="application/json",
        )
        assert res.status_code == 422


# ──────────────────────────────────────────────────────────────────────────────
# DELETE /students/<id>/grades/<grade_id>
# ──────────────────────────────────────────────────────────────────────────────

class TestDeleteGrade:
    def test_delete_existing_grade_returns_204(self, client):
        """Deleting an existing grade should return 204 No Content."""
        created = add_grade(client).get_json()
        grade_id = created["id"]
        res = client.delete(f"/students/S001/grades/{grade_id}")
        assert res.status_code == 204
        assert res.data == b""

    def test_deleted_grade_no_longer_in_list(self, client):
        """After deletion the grade must not appear in the list."""
        grade_id = add_grade(client).get_json()["id"]
        client.delete(f"/students/S001/grades/{grade_id}")
        grades = client.get("/students/S001/grades").get_json()["grades"]
        assert all(g["id"] != grade_id for g in grades)

    def test_delete_non_existent_grade_returns_404(self, client):
        """Deleting a grade that doesn't exist should return 404."""
        res = client.delete("/students/S001/grades/9999")
        assert res.status_code == 404
        body = res.get_json()
        assert body["error"] == "Not Found"

    def test_delete_grade_belonging_to_other_student_returns_404(self, client):
        """A grade belonging to S002 must not be deletable via the S001 path."""
        grade_id = add_grade(client, student_id="S002").get_json()["id"]
        res = client.delete(f"/students/S001/grades/{grade_id}")
        assert res.status_code == 404
