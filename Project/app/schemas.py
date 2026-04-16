from pydantic import BaseModel
from typing import List
class CreateAddress(BaseModel):
    name: str
    address: str
    coordinates: str | None=None
    description: str | None=None

class CreateRoute(BaseModel):
    name: str | None=None
    route: List
    time: str
    employee: List

class CreateEmployee(BaseModel):
    name: str
    secondname: str
    surname: str | None=None
    route_id: int | None=None
    uname: str
    password: str
    title: str

class RouteRequest(BaseModel):
    reference_points: List

