# 📚 Student Grades REST API

A simple, well-structured REST API for managing student grades, built with **Python + Flask** and documented with an **OpenAPI 3.0 (Swagger)** spec.

---

## Features

- 3 RESTful endpoints: list, add, and delete grades
- SQLite database — no external DB setup required
- Input validation with descriptive per-field error messages
- Consistent JSON error responses (400, 404, 422)
- Full OpenAPI spec (`openapi.yaml`)
- pytest test suite with 15+ test cases

---

## Project Structure

```
student-grades/
├── openapi.yaml        # OpenAPI / Swagger contract
├── app.py              # Flask application & routes
├── database.py         # SQLite init & connection helper
├── models.py           # CRUD functions
├── validation.py       # Input validation & score-to-letter
├── requirements.txt    # Python dependencies
├── README.md           # This file
└── tests/
    └── test_api.py     # pytest test suite
```

---

## Getting Started

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Run the development server

```bash
python app.py
```

The API will be available at `http://127.0.0.1:5000`.

---

## API Endpoints

### `GET /students/{student_id}/grades`

Retrieve all grades for a student.

**Response 200**
```json
{
  "student_id": "S001",
  "grades": [
    {
      "id": 1,
      "student_id": "S001",
      "subject": "Mathematics",
      "score": 85.5,
      "grade_letter": "B",
      "created_at": "2026-03-10T17:00:00"
    }
  ]
}
```

---

### `POST /students/{student_id}/grades`

Add a new grade for a student.

**Request body** (`application/json`)
```json
{
  "subject": "Mathematics",
  "score": 85.5
}
```

| Field | Type | Required | Constraints |
|-------|------|----------|-------------|
| `subject` | string | ✅ | Non-empty |
| `score` | number | ✅ | 0 – 100 |

**Response 201** — the created grade object  
**Response 422** — validation errors

```json
{
  "error": "Validation Error",
  "messages": {
    "score": "Field 'score' must be between 0 and 100."
  }
}
```

---

### `DELETE /students/{student_id}/grades/{grade_id}`

Remove a grade record.

**Response 204** — deleted (no content)  
**Response 404** — grade not found for that student

---

## Letter Grade Scale

| Score | Letter |
|-------|--------|
| 90–100 | A |
| 80–89 | B |
| 70–79 | C |
| 60–69 | D |
| 0–59 | F |

---

## Example curl Commands

```bash
# Add a grade
curl -X POST http://127.0.0.1:5000/students/S001/grades \
  -H "Content-Type: application/json" \
  -d "{\"subject\": \"Mathematics\", \"score\": 85.5}"

# List grades
curl http://127.0.0.1:5000/students/S001/grades

# Delete a grade (replace 1 with the actual id)
curl -X DELETE http://127.0.0.1:5000/students/S001/grades/1
```

---

## Running Tests

```bash
pytest tests/ -v
```

---

## OpenAPI / Swagger Spec

The full API contract is in [`openapi.yaml`](./openapi.yaml).  
You can paste its contents into [editor.swagger.io](https://editor.swagger.io) to explore the interactive documentation.
