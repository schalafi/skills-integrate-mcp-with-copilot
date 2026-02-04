from sqlalchemy import Column, Integer, String, Text
from sqlalchemy.ext.declarative import declarative_base
import json

Base = declarative_base()

class Activity(Base):
    __tablename__ = "activities"

    id = Column(Integer, primary_key=True)
    name = Column(String(200), unique=True, nullable=False)
    description = Column(Text, nullable=True)
    schedule = Column(String(200), nullable=True)
    max_participants = Column(Integer, nullable=True)
    participants_json = Column(Text, nullable=True, default='[]')

    @property
    def participants(self):
        try:
            return json.loads(self.participants_json or "[]")
        except Exception:
            return []

    @participants.setter
    def participants(self, value):
        self.participants_json = json.dumps(value)
