from fastapi import APIRouter, Depends, status, HTTPException, Request
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from typing import Annotated
from sqlalchemy import insert, select, update
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles

from app.Backend.db.db_depends import get_db
from app.schemas import CreateAddress
from app.models.address import Address
from app.routers.login import get_current_user

router = APIRouter(prefix='/address', tags=['address'])
templates = Jinja2Templates(directory="app/Frontend/tamplates")
router.mount("/js", StaticFiles(directory="app\Frontend\js"), name="js")


@router.get('/')
async def get_address_page(db: Annotated[Session, Depends(get_db)], request: Request, get_user = Depends(get_current_user)):
    if get_user.get('is_admin'):
        address_data = db.scalars(select(Address.address).where(Address.is_active == True)).all()
        address_meta = db.scalars(select(Address).where(Address.is_active == True)).all()

        return templates.TemplateResponse('index.html', {"request": request, 'data': address_data, 'addresses': address_meta})
    else:
        return RedirectResponse('/login/')
    #return address_meta
@router.get('/addresses')
async def get_addresses(db: Annotated[Session, Depends(get_db)]):
    addresses = db.scalars(select(Address).where(Address.is_active == True)).all()
    return addresses


@router.post('/', status_code=status.HTTP_201_CREATED)
async def create_address(db: Annotated[Session, Depends(get_db)], create_address: CreateAddress):
    db.execute(insert(Address).values(
        name = create_address.name,
        address= create_address.address,
        coordinates= create_address.coordinates,
        description= create_address.description
    ))
    db.commit()
    return{
        'status_code': status.HTTP_201_CREATED,
        'transaction': "Successful"
    }


@router.put('/{ad_id}')
async def update_address(db: Annotated[Session, Depends(get_db)], ad_id: int, update_address: CreateAddress):
    address = db.scalar(select(Address).where(Address.is_active == True, Address.id == ad_id))
    if address is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="There is no Address ID"
        )
    db.execute(update(Address).where(Address.id == ad_id).values(
        name= update_address.name,
        address= update_address.address,
        description= update_address.description
    ))
    db.commit()
    return {
        'status_code': status.HTTP_200_OK,
        'transaction': "Successful update"
    }

@router.delete('/{ad_id}')
async def delete_address(db: Annotated[Session, Depends(get_db)], ad_id: int):
    address = db.scalar(select(Address).where(Address.id == ad_id, Address.is_active == True))
    if address is None:
        raise HTTPException(
            status_code= status.HTTP_404_NOT_FOUND,
            detail= "There is not address ID"
        )
    db.execute(update(Address).where(Address.id == ad_id, Address.is_active == True).values(is_active = False))
    db.commit()
    return{
        'status_code': status.HTTP_200_OK,
        'transaction': 'Address delete successful'
    }