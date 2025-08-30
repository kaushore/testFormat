import uuid
from sqlalchemy import Column, Text, BigInteger, DateTime, Integer
from sqlalchemy.dialects.postgresql import UUID
from db import Base

class Attachments(Base):
    __tablename__ = 'attachments'

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    appeal_id = Column(BigInteger, nullable=False)
    blob_url = Column(Text, nullable=False)
    date_created = Column(DateTime, nullable=False)
    message_id = Column(Text, nullable=True)
    attachment_type_id = Column(Integer, nullable=False)
    blob_name = Column(Text, nullable=True)
    name = Column(Text, nullable=False)
