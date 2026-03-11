"""
app.py — Flask application factory and route definitions.

Endpoints:
  GET    /students/<student_id>/grades            — list grades
  POST   /students/<student_id>/grades            — add grade
  DELETE /students/<student_id>/grades/<grade_id> — delete grade
"""
from flask import Flask, jsonify, request, Response
from database import init_db
from models import get_grades_for_student, add_grade, get_grade, delete_grade
from validation import validate_grade_input


def create_app(testing: bool = False) -> Flask:
    """Application factory — create and configure the Flask app."""
    app = Flask(__name__)
    app.config["TESTING"] = testing

    # Initialise the database (creates grades.db and table if absent)
    with app.app_context():
        init_db()

    # ------------------------------------------------------------------ #
    #  Routes                                                              #
    # ------------------------------------------------------------------ #

    @app.get("/")
    def root():
        """Root endpoint - API info."""
        return jsonify({
            "message": "Student Grades API",
            "version": "1.0",
            "endpoints": {
                "GET /students/<student_id>/grades": "List all grades for a student",
                "POST /students/<student_id>/grades": "Add a new grade (body: {subject, score})",
                "DELETE /students/<student_id>/grades/<grade_id>": "Delete a grade"
            }
        }), 200

    @app.get("/students/<string:student_id>/grades")
    def list_grades(student_id: str):
        """Return all grades for a student."""
        grades = get_grades_for_student(student_id)
        return jsonify({"student_id": student_id, "grades": grades}), 200

    @app.post("/students/<string:student_id>/grades")
    def create_grade(student_id: str):
        """Add a new grade record for a student."""
        # Require JSON Content-Type
        if not request.is_json:
            return (
                jsonify(
                    {
                        "error": "Bad Request",
                        "message": "Content-Type must be application/json.",
                    }
                ),
                400,
            )

        data = request.get_json(silent=True)
        if data is None:
            return (
                jsonify(
                    {
                        "error": "Bad Request",
                        "message": "Request body contains invalid JSON.",
                    }
                ),
                400,
            )

        result = validate_grade_input(data)
        if result["errors"]:
            return (
                jsonify({"error": "Validation Error", "messages": result["errors"]}),
                422,
            )

        cleaned = result["cleaned"]
        grade = add_grade(
            student_id=student_id,
            subject=cleaned["subject"],
            score=cleaned["score"],
            grade_letter=cleaned["grade_letter"],
        )
        return jsonify(grade), 201

    @app.delete("/students/<string:student_id>/grades/<int:grade_id>")
    def remove_grade(student_id: str, grade_id: int):
        """Delete a specific grade record."""
        deleted = delete_grade(grade_id=grade_id, student_id=student_id)
        if not deleted:
            return (
                jsonify(
                    {
                        "error": "Not Found",
                        "message": (
                            f"Grade with id {grade_id} not found for student '{student_id}'."
                        ),
                    }
                ),
                404,
            )
        return Response(status=204)

    # ------------------------------------------------------------------ #
    #  Global error handlers                                               #
    # ------------------------------------------------------------------ #

    @app.errorhandler(400)
    def bad_request(e):
        return jsonify({"error": "Bad Request", "message": str(e)}), 400

    @app.errorhandler(404)
    def not_found(e):
        return jsonify({"error": "Not Found", "message": str(e)}), 404

    @app.errorhandler(405)
    def method_not_allowed(e):
        return jsonify({"error": "Method Not Allowed", "message": str(e)}), 405

    @app.errorhandler(500)
    def internal_error(e):
        return jsonify({"error": "Internal Server Error", "message": str(e)}), 500

    return app


# Entry point when running directly
if __name__ == "__main__":
    flask_app = create_app()
    flask_app.run(debug=True)
