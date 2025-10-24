"""
Configuração do banco de dados
"""
import os
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from .config import settings

# Configuração do engine do SQLAlchemy
if settings.DATABASE_URL.startswith("sqlite"):
    # Para desenvolvimento local com SQLite
    engine = create_engine(
        settings.DATABASE_URL,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
else:
    # Para PostgreSQL em produção
    engine = create_engine(
        settings.DATABASE_URL,
        pool_pre_ping=True,
        pool_recycle=300,
    )

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    """Dependency para obter sessão do banco de dados"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def create_tables():
    """Criar todas as tabelas no banco de dados"""
    from .models import Base
    Base.metadata.create_all(bind=engine)


def drop_tables():
    """Remover todas as tabelas do banco de dados"""
    from .models import Base
    Base.metadata.drop_all(bind=engine)
