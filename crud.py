from sqlalchemy.orm import Session
from database import Operator, Lead, Source, OperatorSource, Contact
from schemas import (
    OperatorCreate, LeadCreate, SourceCreate,
    OperatorSourceCreate, ContactCreate
)
from services.distribution import DistributionService


def create_operator(db: Session, operator: OperatorCreate):
    db_operator = Operator(**operator.dict())
    db.add(db_operator)
    db.commit()
    db.refresh(db_operator)
    return db_operator


def get_operators(db: Session):
    return db.query(Operator).all()


def update_operator(db: Session, operator_id: int, operator_update: dict):
    db_operator = db.query(Operator).filter(Operator.id == operator_id).first()
    if db_operator:
        for key, value in operator_update.items():
            setattr(db_operator, key, value)
        db.commit()
        db.refresh(db_operator)
    return db_operator


def create_source(db: Session, source: SourceCreate):
    db_source = Source(**source.dict())
    db.add(db_source)
    db.commit()
    db.refresh(db_source)
    return db_source


def get_sources(db: Session):
    return db.query(Source).all()


def create_operator_source(db: Session, operator_source: OperatorSourceCreate):
    db_operator_source = OperatorSource(**operator_source.dict())
    db.add(db_operator_source)
    db.commit()
    db.refresh(db_operator_source)
    return db_operator_source


def get_or_create_lead(db: Session, email: str):
    lead = db.query(Lead).filter(Lead.email == email).first()
    if not lead:
        lead = Lead(email=email)
        db.add(lead)
        db.commit()
        db.refresh(lead)
    return lead


def get_leads_with_contacts(db: Session):
    leads = db.query(Lead).all()
    result = []
    for lead in leads:
        contacts_info = []
        for contact in lead.contacts:
            contacts_info.append({
                "id": contact.id,
                "email": lead.email,
                "source_name": contact.source.name,
                "operator_name": contact.operator.name if contact.operator else None,
                "created_at": contact.created_at,
                "status": contact.status
            })
        result.append({
            "lead": lead,
            "contacts": contacts_info
        })
    return result


def create_contact(db: Session, contact_data: ContactCreate):
    lead = get_or_create_lead(db, contact_data.email)

    operator = DistributionService.find_available_operator(db, contact_data.source_id)

    contact = Contact(
        lead_id=lead.id,
        source_id=contact_data.source_id,
        operator_id=operator.id if operator else None,
        status="active" if operator else "no_operator"
    )
    db.add(contact)

    if operator:
        DistributionService.update_operator_load(db, operator.id, 1)

    db.commit()
    db.refresh(contact)
    return contact, operator


def get_contacts(db: Session):
    return db.query(Contact).all()
