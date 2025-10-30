# app/crud.py
from sqlalchemy import select, update, delete
from sqlalchemy.exc import IntegrityError
from .models import Employee
from .schemas import EmployeeCreate, EmployeeUpdate
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from uuid import UUID

async def create_employee(db: AsyncSession, data: EmployeeCreate) -> Employee:
    emp = Employee(**data.dict())
    db.add(emp)
    try:
        await db.commit()
        await db.refresh(emp)
        return emp
    except IntegrityError:
        await db.rollback()
        raise

async def get_employee(db: AsyncSession, emp_id: UUID) -> Employee | None:
    q = select(Employee).where(Employee.id == emp_id)
    r = await db.execute(q)
    return r.scalars().first()

async def list_employees(db: AsyncSession, limit: int = 100) -> List[Employee]:
    q = select(Employee).limit(limit)
    r = await db.execute(q)
    return r.scalars().all()

async def update_employee(db: AsyncSession, emp_id: UUID, data: EmployeeUpdate) -> Employee | None:
    q = select(Employee).where(Employee.id == emp_id)
    r = await db.execute(q)
    emp = r.scalars().first()
    if not emp:
        return None
    for k, v in data.dict(exclude_unset=True).items():
        setattr(emp, k, v)
    db.add(emp)
    await db.commit()
    await db.refresh(emp)
    return emp

async def delete_employee(db: AsyncSession, emp_id: UUID) -> bool:
    q = select(Employee).where(Employee.id == emp_id)
    r = await db.execute(q)
    emp = r.scalars().first()
    if not emp:
        return False
    await db.delete(emp)
    await db.commit()
    return True
