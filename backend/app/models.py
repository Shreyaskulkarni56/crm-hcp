from sqlalchemy import Column, Integer, String, TIMESTAMP, ForeignKey, Text, Date,Time
from sqlalchemy.sql import func
from .database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100))
    email = Column(String(100))
    password_hash = Column(String(255))
    created_at = Column(TIMESTAMP, server_default=func.now())


class HCP(Base):
    __tablename__ = "hcp"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100))
    specialization = Column(String(100))
    hospital = Column(String(150))
    city = Column(String(100))
    contact = Column(String(20))


class Interaction(Base):
    __tablename__ = "interactions"

    id = Column(Integer, primary_key=True, index=True)
    hcp_id = Column(Integer, ForeignKey("hcp.id"))
    rep_id = Column(Integer, ForeignKey("users.id"))
    interaction_date = Column(Date)
    interaction_time = Column(Time)   # ✅ MUST EXIST
    mode = Column(String(10))
    notes = Column(Text)
    summary = Column(Text)