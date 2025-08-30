from sqlalchemy import Column, String, UniqueConstraint
from db import Base

class EmailThread(Base):
    __tablename__ = "email_thread"
    id = Column(String, primary_key=True)
    conversationId = Column(String, nullable=False)
    emailId = Column(String, nullable=False)
    internetMessageId = Column(String, nullable=False)
    inReplyTo = Column(String, nullable=True)
    externalEmailId = Column(String, nullable=True)

    __table_args__ = (
        UniqueConstraint('conversationId', 'emailId', name='uq_conversation_email'),
    )
