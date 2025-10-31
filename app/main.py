# app/main.py
import asyncio
from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from .db import engine, Base, get_session
from . import models, crud, schemas
from .auth import router as auth_router, get_current_user

app = FastAPI(title="Cloud Employee API")
app.include_router(auth_router)

@app.on_event("startup")
async def startup():
    # create tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

@app.get("/", tags=["root"])
def read_root():
    return {"message": "Hello from Kaustuv’s FastAPI backend!"}

@app.post("/employees", response_model=schemas.EmployeeOut, status_code=status.HTTP_201_CREATED)
async def create_employee_endpoint(
    payload: schemas.EmployeeCreate,
    db: AsyncSession = Depends(get_session),
    current_user: dict = Depends(get_current_user)
):
    try:
        emp = await crud.create_employee(db, payload)
        return emp
    except Exception as e:
        # uniqueness (email) or other DB errors will bubble up here
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/employees", response_model=list[schemas.EmployeeOut])
async def list_employees_endpoint(db: AsyncSession = Depends(get_session)):
    return await crud.list_employees(db)

@app.get("/employees/{emp_id}", response_model=schemas.EmployeeOut)
async def get_employee_endpoint(emp_id: str, db: AsyncSession = Depends(get_session)):
    from uuid import UUID
    try:
        uid = UUID(emp_id)
    except Exception:
        raise HTTPException(status_code=400, detail="invalid UUID")
    emp = await crud.get_employee(db, uid)
    if not emp:
        raise HTTPException(status_code=404, detail="employee not found")
    return emp

@app.put("/employees/{emp_id}", response_model=schemas.EmployeeOut)
async def update_employee_endpoint(emp_id: str, payload: schemas.EmployeeUpdate, db: AsyncSession = Depends(get_session)):
    from uuid import UUID
    try:
        uid = UUID(emp_id)
    except Exception:
        raise HTTPException(status_code=400, detail="invalid UUID")
    emp = await crud.update_employee(db, uid, payload)
    if not emp:
        raise HTTPException(status_code=404, detail="employee not found")
    return emp

@app.delete("/employees/{emp_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_employee_endpoint(emp_id: str, db: AsyncSession = Depends(get_session)):
    from uuid import UUID
    try:
        uid = UUID(emp_id)
    except Exception:
        raise HTTPException(status_code=400, detail="invalid UUID")
    ok = await crud.delete_employee(db, uid)
    if not ok:
        raise HTTPException(status_code=404, detail="employee not found")
    return None