from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import List, Optional


class OperatorBase(BaseModel):
    name: Optional[str] = None
    is_active: bool = True
    load_limit: int = 10


class OperatorCreate(OperatorBase):
    pass


class OperatorUpdate(OperatorBase):
    current_load: Optional[int] = None


class Operator(OperatorBase):
    id: int
    current_load: int
    created_at: datetime

    class Config:
        from_attributes = True


class LeadBase(BaseModel):
    email: EmailStr


class LeadCreate(LeadBase):
    pass


class Lead(LeadBase):
    id: int

    class Config:
        from_attributes = True


class SourceBase(BaseModel):
    name: str
    description: Optional[str] = None


class SourceCreate(SourceBase):
    pass


class Source(SourceBase):
    id: int

    class Config:
        from_attributes = True


class OperatorSourceBase(BaseModel):
    operator_id: int
    source_id: int
    traffic_weight: int = 1


class OperatorSourceCreate(OperatorSourceBase):
    pass


class OperatorSource(OperatorSourceBase):
    id: int

    class Config:
        from_attributes = True


class ContactBase(BaseModel):
    lead_id: int
    source_id: int
    operator_id: Optional[int] = None


class ContactCreate(BaseModel):
    email: EmailStr
    source_id: int


class Contact(ContactBase):
    id: int
    created_at: datetime
    status: str

    class Config:
        from_attributes = True


class ContactResponse(BaseModel):
    id: int
    email: str
    source_name: str
    operator_name: Optional[str]
    created_at: datetime
    status: str


class LeadWithContacts(BaseModel):
    lead: Lead
    contacts: List[ContactResponse]
