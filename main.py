"""
FastAPI MongoDB Employee Management System
Assessment Implementation
"""

from fastapi import FastAPI, HTTPException, Query, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
import pymongo
from pymongo import MongoClient, ASCENDING
import os
from bson import ObjectId

# FastAPI app instance
app = FastAPI(
    title="Employee Management System",
    description="Python + MongoDB Assessment API",
    version="1.0.0"
)

# MongoDB connection
MONGODB_URL = "mongodb://localhost:27017"
DATABASE_NAME = "assessment_db"
COLLECTION_NAME = "employees"

# Initialize MongoDB client
client = MongoClient(MONGODB_URL)
db = client[DATABASE_NAME]
collection = db[COLLECTION_NAME]

# Create index on employee_id for better performance
collection.create_index([("employee_id", ASCENDING)], unique=True)

# Pydantic models
class Employee(BaseModel):
    employee_id: str = Field(..., description="Unique employee identifier")
    name: str = Field(..., description="Employee full name")
    department: str = Field(..., description="Employee department")
    salary: int = Field(..., gt=0, description="Employee salary")
    joining_date: str = Field(..., description="Joining date in YYYY-MM-DD format")
    skills: List[str] = Field(..., description="List of employee skills")
    
    class Config:
        schema_extra = {
            "example": {
                "employee_id": "E123",
                "name": "John Doe",
                "department": "Engineering",
                "salary": 75000,
                "joining_date": "2023-01-15",
                "skills": ["Python", "MongoDB", "APIs"]
            }
        }

class EmployeeUpdate(BaseModel):
    name: Optional[str] = None
    department: Optional[str] = None
    salary: Optional[int] = Field(None, gt=0)
    joining_date: Optional[str] = None
    skills: Optional[List[str]] = None

class DepartmentAvgSalary(BaseModel):
    department: str
    avg_salary: float

# Helper function to convert MongoDB document to dict
def employee_serializer(employee) -> dict:
    return {
        "employee_id": employee["employee_id"],
        "name": employee["name"],
        "department": employee["department"],
        "salary": employee["salary"],
        "joining_date": employee["joining_date"],
        "skills": employee["skills"]
    }

# Health check endpoint
@app.get("/")
async def root():
    return {"message": "Employee Management System API is running!"}

# Section 2: Core CRUD APIs

@app.post("/employees", status_code=status.HTTP_201_CREATED)
async def create_employee(employee: Employee):
    """
    Create a new employee record.
    Validates that employee_id is unique.
    """
    try:
        # Check if employee_id already exists
        existing_employee = collection.find_one({"employee_id": employee.employee_id})
        if existing_employee:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Employee with ID {employee.employee_id} already exists"
            )
        
        # Insert new employee
        employee_dict = employee.dict()
        result = collection.insert_one(employee_dict)
        
        if result.acknowledged:
            return {
                "message": "Employee created successfully",
                "employee_id": employee.employee_id
            }
        else:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to create employee"
            )
            
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error: {str(e)}"
        )

@app.get("/employees/{employee_id}")
async def get_employee(employee_id: str):
    """
    Fetch employee details by employee_id.
    Returns 404 if employee not found.
    """
    try:
        employee = collection.find_one({"employee_id": employee_id})
        if not employee:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Employee with ID {employee_id} not found"
            )
        
        return employee_serializer(employee)
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error: {str(e)}"
        )

@app.put("/employees/{employee_id}")
async def update_employee(employee_id: str, employee_update: EmployeeUpdate):
    """
    Update employee details.
    Allows partial updates (only provided fields are updated).
    """
    try:
        # Check if employee exists
        existing_employee = collection.find_one({"employee_id": employee_id})
        if not existing_employee:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Employee with ID {employee_id} not found"
            )
        
        # Prepare update data (exclude None values)
        update_data = {k: v for k, v in employee_update.dict().items() if v is not None}
        
        if not update_data:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No valid fields provided for update"
            )
        
        # Update employee
        result = collection.update_one(
            {"employee_id": employee_id},
            {"$set": update_data}
        )
        
        if result.matched_count == 0:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Employee with ID {employee_id} not found"
            )
        
        return {
            "message": "Employee updated successfully",
            "employee_id": employee_id,
            "updated_fields": list(update_data.keys())
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error: {str(e)}"
        )

@app.delete("/employees/{employee_id}")
async def delete_employee(employee_id: str):
    """
    Delete employee record.
    Returns success/failure message.
    """
    try:
        result = collection.delete_one({"employee_id": employee_id})
        
        if result.deleted_count == 0:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Employee with ID {employee_id} not found"
            )
        
        return {
            "message": "Employee deleted successfully",
            "employee_id": employee_id
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error: {str(e)}"
        )

# Section 3: Querying & Aggregation

@app.get("/employees")
async def list_employees_by_department(
    department: Optional[str] = Query(None, description="Filter by department"),
    page: int = Query(1, ge=1, description="Page number for pagination"),
    limit: int = Query(10, ge=1, le=100, description="Number of items per page")
):
    """
    List employees by department with pagination.
    Results are sorted by joining_date (newest first).
    """
    try:
        # Build query filter
        query_filter = {}
        if department:
            query_filter["department"] = department
        
        # Calculate skip value for pagination
        skip = (page - 1) * limit
        
        # Get total count for pagination info
        total_count = collection.count_documents(query_filter)
        
        # Fetch employees with sorting and pagination
        employees_cursor = collection.find(query_filter).sort("joining_date", -1).skip(skip).limit(limit)
        employees = [employee_serializer(emp) for emp in employees_cursor]
        
        # Calculate pagination info
        total_pages = (total_count + limit - 1) // limit
        
        return {
            "employees": employees,
            "pagination": {
                "current_page": page,
                "total_pages": total_pages,
                "total_items": total_count,
                "items_per_page": limit,
                "has_next": page < total_pages,
                "has_prev": page > 1
            }
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error: {str(e)}"
        )

@app.get("/employees/avg-salary", response_model=List[DepartmentAvgSalary])
async def get_average_salary_by_department():
    """
    Compute average salary grouped by department using MongoDB aggregation.
    """
    try:
        pipeline = [
            {
                "$group": {
                    "_id": "$department",
                    "avg_salary": {"$avg": "$salary"}
                }
            },
            {
                "$project": {
                    "_id": 0,
                    "department": "$_id",
                    "avg_salary": {"$round": ["$avg_salary", 2]}
                }
            },
            {
                "$sort": {"department": 1}
            }
        ]
        
        results = list(collection.aggregate(pipeline))
        
        return results
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error: {str(e)}"
        )

@app.get("/employees/search")
async def search_employees_by_skill(
    skill: str = Query(..., description="Skill to search for"),
    page: int = Query(1, ge=1, description="Page number for pagination"),
    limit: int = Query(10, ge=1, le=100, description="Number of items per page")
):
    """
    Search employees who have the given skill in their skills array.
    """
    try:
        # Build query to search in skills array
        query_filter = {"skills": {"$in": [skill]}}
        
        # Calculate skip value for pagination
        skip = (page - 1) * limit
        
        # Get total count
        total_count = collection.count_documents(query_filter)
        
        # Fetch employees
        employees_cursor = collection.find(query_filter).sort("name", 1).skip(skip).limit(limit)
        employees = [employee_serializer(emp) for emp in employees_cursor]
        
        # Calculate pagination info
        total_pages = (total_count + limit - 1) // limit
        
        return {
            "skill_searched": skill,
            "employees": employees,
            "pagination": {
                "current_page": page,
                "total_pages": total_pages,
                "total_items": total_count,
                "items_per_page": limit,
                "has_next": page < total_pages,
                "has_prev": page > 1
            }
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error: {str(e)}"
        )

# Additional utility endpoints
@app.get("/employees/stats")
async def get_employee_stats():
    """
    Get basic statistics about employees.
    """
    try:
        total_employees = collection.count_documents({})
        departments = collection.distinct("department")
        all_skills = collection.distinct("skills")
        
        return {
            "total_employees": total_employees,
            "total_departments": len(departments),
            "departments": departments,
            "total_unique_skills": len(all_skills),
            "skills": all_skills
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error: {str(e)}"
        )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)