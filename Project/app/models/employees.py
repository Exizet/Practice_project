from sqlalchemy import Column, Integer, String, Boolean

from app.Backend.db.db import Base

class Employee(Base):
    __tablename__ = 'employee'

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    secondname = Column(String)
    surname = Column(String)
    uname = Column(String)
    hashed_password = Column(String)
    active_route_id = Column(Integer, default=None)
    routes = Column(String, default=None)
    title = Column(String)
    in_working = Column(Boolean, default=False)
    is_user = Column(Boolean, default=True)
    is_admin = Column(Boolean, default=False)
    is_active = Column(Boolean, default=True)