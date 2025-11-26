from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from database import get_db, create_tables, init_test_data
import schemas
import crud

app = FastAPI(title="Lead Distribution CRM", version="1.0.0")


@app.on_event("startup")
def startup_event():
    create_tables()
    init_test_data()


@app.post("/operators/", response_model=schemas.Operator)
def create_operator(operator: schemas.OperatorCreate, db: Session = Depends(get_db)):
    return crud.create_operator(db, operator)


@app.get("/operators/", response_model=List[schemas.Operator])
def read_operators(db: Session = Depends(get_db)):
    return crud.get_operators(db)


@app.put("/operators/{operator_id}", response_model=schemas.Operator)
def update_operator(operator_id: int, operator: schemas.OperatorUpdate, db: Session = Depends(get_db)):
    return crud.update_operator(db, operator_id, operator.dict(exclude_unset=True))


@app.post("/sources/", response_model=schemas.Source)
def create_source(source: schemas.SourceCreate, db: Session = Depends(get_db)):
    return crud.create_source(db, source)


@app.get("/sources/", response_model=List[schemas.Source])
def read_sources(db: Session = Depends(get_db)):
    return crud.get_sources(db)


@app.post("/operator-sources/", response_model=schemas.OperatorSource)
def create_operator_source(operator_source: schemas.OperatorSourceCreate, db: Session = Depends(get_db)):
    return crud.create_operator_source(db, operator_source)


@app.post("/contacts/")
def create_contact(contact: schemas.ContactCreate, db: Session = Depends(get_db)):
    contact_obj, operator = crud.create_contact(db, contact)

    if not operator:
        raise HTTPException(
            status_code=409,
            detail="Нет доступных операторов для данного источника"
        )

    return {
        "contact_id": contact_obj.id,
        "lead_email": contact.email,
        "operator_id": operator.id,
        "operator_name": operator.name,
        "status": "assigned"
    }


@app.get("/leads/")
def read_leads_with_contacts(db: Session = Depends(get_db)):
    return crud.get_leads_with_contacts(db)


@app.get("/contacts/", response_model=List[schemas.Contact])
def read_contacts(db: Session = Depends(get_db)):
    return crud.get_contacts(db)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
