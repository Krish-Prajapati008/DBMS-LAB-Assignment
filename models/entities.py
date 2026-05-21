"""Shared data models for the Student Performance Analyzer."""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class User:
    id: int
    username: str
    role: str
    is_active: int


@dataclass
class Student:
    id: int
    name: str
    department: str
    marks: float
    user_id: Optional[int]
    enrolled_at: datetime
