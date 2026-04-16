from sqlalchemy import Column, Integer, String, Boolean

from app.Backend.db.db import Base

class Address(Base):
    __tablename__ = 'address'

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    address = Column(String)
    coordinates = Column(String, default=None)
    description = Column(String, default=None)
    is_active = Column(Boolean, default=True)
