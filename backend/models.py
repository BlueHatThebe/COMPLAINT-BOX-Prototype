# models.py
from datetime import datetime
from sqlalchemy import (Column, Integer, String, DateTime, Text, Enum, create_engine, ForeignKey)
from sqlalchemy.orm import declarative_base, relationship, sessionmaker

Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    username = Column(String(80), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(20), default="user")  # 'admin' or 'user'

class Complaint(Base):
    __tablename__ = "complaints"
    id = Column(Integer, primary_key=True)
    text = Column(Text, nullable=False)
    category = Column(String(80), nullable=True)
    status = Column(String(40), default="open")  # open, in_progress, closed
    priority = Column(String(20), default="normal")  # low, normal, high
    assigned_to = Column(String(80), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
