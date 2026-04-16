import json
from fastapi import APIRouter, Depends, status, HTTPException, Request
from sqlalchemy.orm import Session
from fastapi.responses import RedirectResponse
from typing import Annotated
from sqlalchemy import insert, select, update
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles

from app.Backend.db.db_depends import get_db
from app.schemas import CreateRoute, RouteRequest
from app.models.route import Route
from app.models.address import Address
from app.models.employees import Employee
from app.routers.login import get_current_user

router = APIRouter(prefix= '/routes', tags= ['create_route'])
templates = Jinja2Templates(directory="app/Frontend/tamplates")
router.mount("/js", StaticFiles(directory="app\Frontend\js"), name="js")

@router.get('/')
async def get_routes_page(db: Annotated[Session, Depends(get_db)], request: Request, get_user = Depends(get_current_user)):
    if get_user.get('is_user'):
        employee = db.scalar(select(Employee).where(Employee.is_active == True, Employee.id == get_user.get('id')))
        route_list = json.loads(employee.routes)
        routes = db.scalars(select(Route).where(Route.is_active == True).where(Route.id.in_(route_list))).all()
        for route in routes:
            route.route = json.loads(route.route)
        return templates.TemplateResponse('route.html', {'request': request, 'routes': routes, 'employee': employee})
    else:
        return RedirectResponse('/login/')

@router.put('/{route_id}')
async def edit_status(db: Annotated[Session, Depends(get_db)],route_id: int, get_user = Depends(get_current_user)):
    employee = db.scalar(select(Employee).where(Employee.is_active == True, Employee.id == get_user.get('id')))
    if employee is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="There is no Employee ID"
        )

    db.execute(update(Employee).where(Employee.id == get_user.get('id')).values(
        in_working=True,
        active_route_id=route_id
    ))
    db.commit()
    return {
        'status_code': status.HTTP_200_OK,
        'transaction': "Successful update"
    }

@router.put('/end/{route_id}')
async def edit_status(db: Annotated[Session, Depends(get_db)],route_id: int, get_user = Depends(get_current_user)):
    employee = db.scalar(select(Employee).where(Employee.is_active == True, Employee.id == get_user.get('id')))
    if employee is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="There is no Employee ID"
        )

    db.execute(update(Employee).where(Employee.id == get_user.get('id')).values(
        in_working=False,
        active_route_id=None
    ))
    db.commit()
    return {
        'status_code': status.HTTP_200_OK,
        'transaction': "Successful update"
    }
