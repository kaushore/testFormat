from pydantic import BaseModel, EmailStr, Field

class EmailAckSchema(BaseModel):
    appeal_id: str = Field(..., description="ID of the appeal for which the email acknowledgment is sent")
    email_id_hash: str = Field(..., description="ID of the email message being acknowledged")

class InvalidEmailSchema(BaseModel):
    reason: str = Field(..., description="Reason for the invalidating the appeal email")
    email_id_hash: str = Field(..., description="Hash of the email ID to be invalidated")

class MoreInfoEmailSchema(BaseModel):
    appeal_id: str = Field(..., description="ID of the appeal for which more information is requested")
    email: EmailStr = Field(..., description="Email address to send the request")
    subject: str = Field(default="Request for More Information", description="Subject of the email")
    body: str = Field(..., description="Body of the email requesting more information")
    cc: list[EmailStr] = Field(default=[], description="List of CC email addresses")
    bcc: list[EmailStr] = Field(default=[], description="List of BCC email addresses")
    additional_info_state: bool = Field(default=False, description="Indicates if the email is sent for additional information")

class MessageResponse(BaseModel):
    message: str = Field(..., description="Human-readable status message")

class FetchEmailsResponse(BaseModel):
    message: str = Field(..., description="Status message")
    files: list[str] = Field(default_factory=list, description="Uploaded file blob paths")
