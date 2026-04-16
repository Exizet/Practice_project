import json

from sqlalchemy import Column, Integer, String, Boolean

from app.Backend.db.db import Base

class Route(Base):
    __tablename__ = 'route'

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, default=None)
    route = Column(String)
    time = Column(String)
    employee= Column(String)
    is_active = Column(Boolean, default=True)

