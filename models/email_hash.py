from sqlalchemy import Column, String
from db import Base

class EmailHash(Base):
    __tablename__ = "email_hash"
    
    hash = Column(String, primary_key=True)
    message_id = Column(String, nullable=False)
    