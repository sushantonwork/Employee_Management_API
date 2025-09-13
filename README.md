# Employee Management API

FastAPI + MongoDB REST API for employee CRUD operations with advanced querying.

## Quick Start

1. **Install MongoDB** and start the service
2. **Setup Project:**
   ```bash
   python -m venv venv
   venv\Scripts\activate          # Windows
   # source venv/bin/activate     # Mac/Linux
   pip install fastapi uvicorn pymongo pydantic python-multipart
   ```
3. **Initialize Database:**
   ```bash
   python setup_db.py
   ```
4. **Run API:**
   ```bash
   uvicorn main:app --reload
   ```
5. **Test:** Visit http://localhost:8000/docs

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/employees` | Create employee |
| `GET` | `/employees/{id}` | Get employee |
| `PUT` | `/employees/{id}` | Update employee |
| `DELETE` | `/employees/{id}` | Delete employee |
| `GET` | `/employees?department=X` | Filter by department |
| `GET` | `/employees/avg-salary` | Salary analytics |
| `GET` | `/employees/search?skill=X` | Search by skill |

## Example Usage

**Create Employee:**
```bash
curl -X POST http://localhost:8000/employees \
  -H "Content-Type: application/json" \
  -d '{"employee_id": "E123", "name": "John Doe", "department": "Engineering", "salary": 75000, "joining_date": "2023-01-15", "skills": ["Python"]}'
```

**Get All Employees:**
```bash
curl http://localhost:8000/employees
```

## Features
✅ CRUD operations ✅ Data validation ✅ MongoDB aggregation ✅ Pagination ✅ Auto-generated docs

## Tech Stack
**FastAPI** + **MongoDB** + **Pydantic** + **PyMongo**

## Troubleshooting
- **uvicorn not found:** Use `python -m uvicorn main:app --reload`
- **MongoDB error:** Ensure MongoDB service is running
- **Port 8000 busy:** Add `--port 8001` to uvicorn command
