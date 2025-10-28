#!/usr/bin/env python3
"""
Mock API server for testing the Account Management Chatbot
This simulates a real account management service with sample data
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import uvicorn
from datetime import datetime
import uuid

app = FastAPI(title="Mock Account Management Service", version="1.0.0")

# Sample data
users_db = [
    {
        "id": "user_1",
        "email": "john.doe@example.com",
        "name": "John Doe",
        "created_at": "2024-01-15T10:30:00Z"
    },
    {
        "id": "user_2", 
        "email": "jane.smith@example.com",
        "name": "Jane Smith",
        "created_at": "2024-01-20T14:45:00Z"
    }
]

accounts_db = [
    {
        "id": "acc_1",
        "user_id": "user_1",
        "account_type": "checking",
        "balance": 1250.50,
        "created_at": "2024-01-15T10:35:00Z"
    },
    {
        "id": "acc_2",
        "user_id": "user_1", 
        "account_type": "savings",
        "balance": 5000.00,
        "created_at": "2024-01-15T10:36:00Z"
    },
    {
        "id": "acc_3",
        "user_id": "user_2",
        "account_type": "checking", 
        "balance": 750.25,
        "created_at": "2024-01-20T14:50:00Z"
    }
]

# Pydantic models
class CreateUserRequest(BaseModel):
    email: str
    name: str
    password: Optional[str] = None

class UpdateUserRequest(BaseModel):
    email: Optional[str] = None
    name: Optional[str] = None

class CreateAccountRequest(BaseModel):
    user_id: str
    account_type: str
    initial_balance: Optional[float] = 0.0

# API endpoints
@app.get("/")
async def root():
    return {"message": "Mock Account Management Service", "version": "1.0.0"}

@app.get("/swagger.json")
async def get_swagger():
    """Return the Swagger specification"""
    import json
    from pathlib import Path
    
    swagger_file = Path("sample_swagger.json")
    if swagger_file.exists():
        with open(swagger_file, 'r') as f:
            return json.load(f)
    else:
        return {"error": "Swagger file not found"}

@app.get("/users")
async def get_users(limit: int = 10, offset: int = 0):
    """Get all users"""
    return users_db[offset:offset + limit]

@app.post("/users")
async def create_user(user_data: CreateUserRequest):
    """Create a new user"""
    # Check if email already exists
    if any(user["email"] == user_data.email for user in users_db):
        raise HTTPException(status_code=400, detail="Email already exists")
    
    new_user = {
        "id": f"user_{len(users_db) + 1}",
        "email": user_data.email,
        "name": user_data.name,
        "created_at": datetime.now().isoformat() + "Z"
    }
    
    users_db.append(new_user)
    return new_user

@app.get("/users/{user_id}")
async def get_user(user_id: str):
    """Get user by ID"""
    user = next((user for user in users_db if user["id"] == user_id), None)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@app.put("/users/{user_id}")
async def update_user(user_id: str, user_data: UpdateUserRequest):
    """Update user"""
    user = next((user for user in users_db if user["id"] == user_id), None)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    if user_data.email:
        user["email"] = user_data.email
    if user_data.name:
        user["name"] = user_data.name
    
    return user

@app.delete("/users/{user_id}")
async def delete_user(user_id: str):
    """Delete user"""
    global users_db
    users_db = [user for user in users_db if user["id"] != user_id]
    return {"message": "User deleted successfully"}

@app.get("/accounts")
async def get_accounts(user_id: Optional[str] = None):
    """Get all accounts, optionally filtered by user_id"""
    if user_id:
        return [acc for acc in accounts_db if acc["user_id"] == user_id]
    return accounts_db

@app.post("/accounts")
async def create_account(account_data: CreateAccountRequest):
    """Create a new account"""
    # Check if user exists
    if not any(user["id"] == account_data.user_id for user in users_db):
        raise HTTPException(status_code=400, detail="User not found")
    
    new_account = {
        "id": f"acc_{len(accounts_db) + 1}",
        "user_id": account_data.user_id,
        "account_type": account_data.account_type,
        "balance": account_data.initial_balance,
        "created_at": datetime.now().isoformat() + "Z"
    }
    
    accounts_db.append(new_account)
    return new_account

@app.get("/accounts/{account_id}/balance")
async def get_account_balance(account_id: str):
    """Get account balance"""
    account = next((acc for acc in accounts_db if acc["id"] == account_id), None)
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    
    return {
        "account_id": account_id,
        "balance": account["balance"],
        "currency": "USD"
    }

if __name__ == "__main__":
    print("🚀 Starting Mock Account Management Service...")
    print("📡 Server will be available at: http://localhost:8000")
    print("📋 Swagger UI available at: http://localhost:8000/docs")
    print("🛑 Press Ctrl+C to stop the server")
    
    uvicorn.run(app, host="0.0.0.0", port=8000)
