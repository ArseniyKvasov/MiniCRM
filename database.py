from sqlalchemy import create_engine, Column, Integer, String, Boolean, DateTime, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime

DATABASE_URL = "sqlite:///./crm.db"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


class Operator(Base):
    __tablename__ = "operators"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=True)
    is_active = Column(Boolean, default=True)
    load_limit = Column(Integer, default=10)
    current_load = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)

    operator_sources = relationship("OperatorSource", back_populates="operator", cascade="all, delete")
    contacts = relationship("Contact", back_populates="operator")


class Lead(Base):
    __tablename__ = "leads"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)

    contacts = relationship("Contact", back_populates="lead", cascade="all, delete")


class Source(Base):
    __tablename__ = "sources"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True, nullable=False)
    description = Column(String, nullable=True)

    operator_sources = relationship("OperatorSource", back_populates="source", cascade="all, delete")
    contacts = relationship("Contact", back_populates="source")


class OperatorSource(Base):
    __tablename__ = "operator_sources"

    id = Column(Integer, primary_key=True, index=True)
    operator_id = Column(Integer, ForeignKey("operators.id", ondelete="CASCADE"))
    source_id = Column(Integer, ForeignKey("sources.id", ondelete="CASCADE"))
    traffic_weight = Column(Integer, default=1)

    operator = relationship("Operator", back_populates="operator_sources")
    source = relationship("Source", back_populates="operator_sources")


class Contact(Base):
    __tablename__ = "contacts"

    id = Column(Integer, primary_key=True, index=True)
    lead_id = Column(Integer, ForeignKey("leads.id", ondelete="CASCADE"))
    source_id = Column(Integer, ForeignKey("sources.id", ondelete="CASCADE"))
    operator_id = Column(Integer, ForeignKey("operators.id", ondelete="SET NULL"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    status = Column(String, default="active")  # active, completed, cancelled

    lead = relationship("Lead", back_populates="contacts")
    source = relationship("Source", back_populates="contacts")
    operator = relationship("Operator", back_populates="contacts")


def create_tables():
    Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_test_data():
    db = SessionLocal()
    try:
        if db.query(Operator).count() == 0:
            operators = [
                Operator(name="Оператор 1", is_active=True, load_limit=5, current_load=0),
                Operator(name="Оператор 2", is_active=True, load_limit=8, current_load=0),
                Operator(name="Оператор 3", is_active=True, load_limit=10, current_load=0),
            ]
            db.add_all(operators)

            sources = [
                Source(name="telegram_bot", description="Telegram бот"),
                Source(name="whatsapp_bot", description="WhatsApp бот"),
                Source(name="website_chat", description="Чат на сайте"),
            ]
            db.add_all(sources)

            db.commit()

            operators = db.query(Operator).all()
            sources = db.query(Source).all()

            operator_sources = [
                OperatorSource(operator_id=operators[0].id, source_id=sources[0].id, traffic_weight=10),
                OperatorSource(operator_id=operators[0].id, source_id=sources[1].id, traffic_weight=20),
                OperatorSource(operator_id=operators[0].id, source_id=sources[2].id, traffic_weight=15),

                OperatorSource(operator_id=operators[1].id, source_id=sources[0].id, traffic_weight=30),
                OperatorSource(operator_id=operators[1].id, source_id=sources[1].id, traffic_weight=25),

                OperatorSource(operator_id=operators[2].id, source_id=sources[2].id, traffic_weight=50),
            ]
            db.add_all(operator_sources)
            db.commit()

            print("Тестовые данные созданы")
        else:
            print("База данных инициализирована")

    except Exception as e:
        db.rollback()
        print(f"Ошибка при создании тестовых данных: {e}")
    finally:
        db.close()


if __name__ == "__main__":
    create_tables()
    init_test_data()
    print("База данных запущена")
