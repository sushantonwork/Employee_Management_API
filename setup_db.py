"""
Database Setup Script for Employee Management System
This script creates sample data for testing the API
"""

from pymongo import MongoClient
from datetime import datetime

def setup_database():
    try:
        # Connect to MongoDB
        client = MongoClient("mongodb://localhost:27017")
        db = client["assessment_db"]
        collection = db["employees"]
        
        print("Connected to MongoDB successfully!")
        
        # Sample data
        sample_employees = [
            {
                "employee_id": "E001",
                "name": "Raj Aryan",
                "department": "Engineering",
                "salary": 75000,
                "joining_date": "2023-01-15",
                "skills": ["Python", "MongoDB", "APIs"]
            },
            {
                "employee_id": "E002",
                "name": "Kundan Kumar",
                "department": "HR",
                "salary": 60000,
                "joining_date": "2023-02-20",
                "skills": ["Recruitment", "Communication", "Excel"]
            },
            {
                "employee_id": "E003",
                "name": "Adarsh Kashyap",
                "department": "Engineering",
                "salary": 85000,
                "joining_date": "2022-11-10",
                "skills": ["Python", "Django", "PostgreSQL", "Docker"]
            },
            {
                "employee_id": "E004",
                "name": "Mishra Mukund",
                "department": "Marketing",
                "salary": 55000,
                "joining_date": "2023-03-05",
                "skills": ["Digital Marketing", "SEO", "Analytics"]
            },
            {
                "employee_id": "E005",
                "name": "Tej Pratap",
                "department": "Engineering",
                "salary": 92000,
                "joining_date": "2022-08-12",
                "skills": ["Python", "FastAPI", "AWS", "Microservices"]
            },
            {
                "employee_id": "E006",
                "name": "Ayush Kumar",
                "department": "HR",
                "salary": 65000,
                "joining_date": "2023-01-30",
                "skills": ["HR Management", "Training", "Excel", "Communication"]
            },
            {
                "employee_id": "E007",
                "name": "Dhruv Rawat",
                "department": "Marketing",
                "salary": 58000,
                "joining_date": "2023-04-10",
                "skills": ["Content Marketing", "Social Media", "Analytics", "Python"]
            },
            {
                "employee_id": "E008",
                "name": "Karan",
                "department": "Engineering",
                "salary": 88000,
                "joining_date": "2022-12-01",
                "skills": ["Python", "React", "Node.js", "MongoDB"]
            }
        ]
        
        # Clear existing data
        collection.delete_many({})
        print("Cleared existing data from collection")
        
        # Insert sample data
        result = collection.insert_many(sample_employees)
        
        print(f"Successfully inserted {len(result.inserted_ids)} sample employees")
        
        # Create index on employee_id
        collection.create_index("employee_id", unique=True)
        print("Created unique index on employee_id")
        
        # Display inserted data
        print("\nInserted Employees:")
        for emp in collection.find():
            print(f"- {emp['employee_id']}: {emp['name']} ({emp['department']})")
        
        print("\nDatabase setup completed successfully!")
        
        # Close connection
        client.close()
        
    except Exception as e:
        print(f"Error setting up database: {str(e)}")
        print("Make sure MongoDB is running on localhost:27017")

if __name__ == "__main__":
    setup_database()