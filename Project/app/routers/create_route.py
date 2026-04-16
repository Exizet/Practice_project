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

router = APIRouter(prefix= '/create_route', tags= ['create_route'])
templates = Jinja2Templates(directory="app/Frontend/tamplates")
router.mount("/js", StaticFiles(directory="app\Frontend\js"), name="js")



@router.get('/')
async def get_create_route_page(db: Annotated[Session, Depends(get_db)], request: Request, get_user = Depends(get_current_user)):
    if get_user.get('is_admin'):
        employees = db.scalars(select(Employee).where(Employee.is_active == True)).all()
        routes = db.scalars(select(Route).where(Route.is_active == True)).all()
        addresses = db.scalars(select(Address).where(Address.is_active == True)).all()
        #address_data = {}
        for rout in routes:
            rout.route = json.loads(rout.route)
            rout.employee = json.loads(rout.employee)
        return templates.TemplateResponse('create_route.html', {'request': request, 'addresses': addresses, 'routes': routes, 'employees': employees})
    else:
        return RedirectResponse('/routes/')
    #return routes
@router.get('/{route_id}')
async def get_current_route(db: Annotated[Session, Depends(get_db)], route_id: int):
    routes = db.scalars(select(Route).where(Route.is_active == True, Route.id == route_id)).all()
    for rout in routes:
        rout.route = json.loads(rout.route)
    return routes

@router.post('/get_route/')
async def get_route(route_request: RouteRequest):
    return {"rt": route_request.reference_points}


@router.post('/')
async def create_route(db: Annotated[Session, Depends(get_db)], create_route: CreateRoute):
    route_json = json.dumps(create_route.route)
    employees_json = json.dumps(create_route.employee)
    result = db.execute(insert(Route).values(
        name= create_route.name,
        route= route_json,
        time= create_route.time,
        employee= employees_json,
    ).returning(Route.id))
    new_id = result.scalar()
    db.commit()
    employees= db.scalars(select(Employee).where(Employee.is_active==True).where(Employee.id.in_(create_route.employee))).all()
    for employee in employees:
        if employee.routes:
            route_list = json.loads(employee.routes)
        else:
            route_list = []
        route_list.append(new_id)

        db.execute(update(Employee).where(Employee.is_active == True, Employee.id == employee.id).values(
            routes = json.dumps(route_list)
        ))
    db.commit()
    return {
        'status_code': status.HTTP_201_CREATED,
        'transaction': "Successful"
    }

@router.put('/{route_id}')
async def update_route(db: Annotated[Session, Depends(get_db)], route_id: int, update_route: CreateRoute):
    route = db.scalar(select(Route).where(Route.is_active ==True, Route.id == route_id))
    if route is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="There is no Route ID"
        )

    route_json = json.dumps(update_route.route)
    employees_json = json.dumps(update_route.employee)
    db.execute(update(Route).where(Route.id == route_id).values(
        name=update_route.name,
        route=route_json,
        time=update_route.time,
        employee=employees_json,
    ))
    db.commit()
    employees= db.scalars(select(Employee).where(Employee.is_active==True).where(Employee.id.in_(update_route.employee))).all()
    for employee in employees:
        if employee.routes:
            route_list = json.loads(employee.routes)
        else:
            route_list = []
        if route_id not in route_list:
            route_list.append(route_id)

        db.execute(update(Employee).where(Employee.is_active == True, Employee.id == employee.id).values(
            routes=json.dumps(route_list)
        ))
    db.commit()
    employees = db.scalars(
        select(Employee).where(Employee.is_active == True).where(Employee.id.notin_(update_route.employee))).all()
    for employee in employees:
        if employee.routes:
            route_list = json.loads(employee.routes)
            if route_id in route_list:
                route_list.remove(route_id)
            db.execute(update(Employee).where(Employee.is_active == True, Employee.id == employee.id).values(
                routes=json.dumps(route_list)
            ))
    db.commit()
    return {
        'status_code': status.HTTP_200_OK,
        'transaction': "Successful update"
    }

@router.delete('/{route_id}')
async def delete_route(db: Annotated[Session, Depends(get_db)], route_id: int):
    print('heloo')
    route = db.scalar(select(Route).where(Route.id == route_id, Route.is_active == True))
    if route is None:
        raise HTTPException(
            status_code= status.HTTP_404_NOT_FOUND,
            detail= "There is not Route ID"
        )
    db.execute(update(Route).where(Route.id == route_id, Route.is_active == True).values(is_active = False))
    db.commit()
    return{
        'status_code': status.HTTP_200_OK,
        'transaction': 'Route delete successful'
    }

