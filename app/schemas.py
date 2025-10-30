# app/schemas.py
from pydantic import BaseModel, EmailStr
from typing import Optional
from uuid import UUID
from datetime import datetime

class EmployeeCreate(BaseModel):
    first_name: str
    last_name: str
    email: EmailStr
    position: Optional[str] = None

class EmployeeUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[EmailStr] = None
    position: Optional[str] = None


class EmployeeOut(BaseModel):
    id: UUID
    first_name: str
    last_name: str
    email: EmailStr
    position: Optional[str]
    created_at: datetime

    class Config:
        orm_mode = True