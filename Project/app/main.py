from fastapi import FastAPI
from app.routers import address, employees, create_route, login, routes
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles

app = FastAPI()
app.mount("/js", StaticFiles(directory="app\Frontend\js"), name="js")
app.include_router(address.router)
app.include_router(create_route.router)
app.include_router(employees.router)
app.include_router(login.router)
app.include_router(routes.router)

@app.get('/')
async def get_start_page() -> dict:
    return{'Message' : "Welcome to my project start page"}