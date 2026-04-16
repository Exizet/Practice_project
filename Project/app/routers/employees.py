import json
from fastapi import APIRouter, Depends, status, HTTPException, Request
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from typing import Annotated
from sqlalchemy import insert, select, update
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from passlib.context import CryptContext

from app.Backend.db.db_depends import get_db
from app.schemas import CreateEmployee
from app.models.employees import Employee
from app.models.route import Route
from app.routers.login import get_current_user

router = APIRouter(prefix= '/employees', tags= ['employees'])
templates = Jinja2Templates(directory="app/Frontend/tamplates")
router.mount("/js", StaticFiles(directory="app\Frontend\js"), name="js")
bcrypt_context = CryptContext(schemes=['bcrypt'], deprecated='auto')

@router.get('/')
async def get_employees_page(db: Annotated[Session, Depends(get_db)], request: Request, get_user = Depends(get_current_user)):
    if get_user.get('is_admin'):
        employees = db.scalars(select(Employee).where(Employee.is_active == True)).all()
        routes = db.scalars(select(Route).where(Route.is_active == True)).all()
        for employee in employees:
            if employee.routes:
                route_list = json.loads(employee.routes)
                ed_list = []
                for route in routes:
                    if route.id in route_list:
                        ed_list.append(f'{route.name} ({route.time})')
                employee.routes = ed_list
        return templates.TemplateResponse('employee.html', {'request': request, 'employees': employees})
    else:
        return RedirectResponse('/login/')
@router.get('/{employee_id}')
async def get_employee_info(db: Annotated[Session, Depends(get_db)], employee_id: int):
    employee = db.scalar(select(Employee).where(Employee.is_active == True, Employee.id == employee_id))
    return employee
@router.get('/get_employees')
async def get_employees(db: Annotated[Session, Depends(get_db)]):
    employee = db.scalars(select(Employee).where(Employee.is_active == True)).all()
    return employee

@router.post('/')
async def create_employee(db: Annotated[Session, Depends(get_db)], create_employee: CreateEmployee):
    db.execute(insert(Employee).values(
        name= create_employee.name,
        secondname= create_employee.secondname,
        surname = create_employee.surname,
        uname = create_employee.uname,
        hashed_password= bcrypt_context.hash(create_employee.password),
        title= create_employee.title
    ))
    db.commit()
    return{
        'status_code': status.HTTP_201_CREATED,
        'transaction': "Successful"
    }

@router.put('/{employee_id}')
async def update_employee(db: Annotated[Session, Depends(get_db)],update_employee: CreateEmployee, employee_id: int):
    employee = db.scalar(select(Employee).where(Employee.is_active == True, Employee.id == employee_id))
    if employee is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="There is no Employee ID"
        )

    db.execute(update(Employee).where(Employee.id == employee_id).values(
        name=update_employee.name,
        secondname=update_employee.secondname,
        surname=update_employee.surname,
        uname=update_employee.uname,
        hashed_password=bcrypt_context.hash(update_employee.password),
        title=update_employee.title
    ))
    db.commit()
    return {
        'status_code': status.HTTP_200_OK,
        'transaction': "Successful update"
    }

@router.delete('/{employee_id}')
async def delete_employee(db: Annotated[Session, Depends(get_db)], employee_id: int):
    employee = db.scalar(select(Employee).where(Employee.is_active == True, Employee.id == employee_id))
    if employee is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="There is no Employee ID"
        )

    db.execute(update(Employee).where(Employee.id == employee_id).values(is_active = False))
    db.commit()
    return{
        'status_code': status.HTTP_200_OK,
        'transaction': 'Employee delete successful'
    }