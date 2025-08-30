import uuid
from sqlalchemy import Column, Text, ARRAY, BigInteger, Integer
from sqlalchemy.dialects.postgresql import UUID
from db import Base

class Communication(Base):
    __tablename__ = 'communication'

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    appeal_id = Column(BigInteger, nullable=True)
    content = Column(Text, nullable=False)
    sent_to = Column(Text, nullable=False)
    cc = Column(Text, nullable=True)
    bcc = Column(Text, nullable=True)
    status_code = Column(Integer, nullable=False)
    message_id = Column(Text, nullable=True)
    action = Column(Text, nullable=True)
