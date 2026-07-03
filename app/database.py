"""
Conexión y sesión de base de datos - Sistema VUC Fermar.
"""
from contextlib import contextmanager

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

from app.config import DATABASE_URL

engine = create_engine(DATABASE_URL, echo=False, future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)

Base = declarative_base()


def init_db() -> None:
    """Crea todas las tablas si no existen."""
    # Importar modelos para que queden registrados en Base.metadata
    from app import models  # noqa: F401

    Base.metadata.create_all(bind=engine)


@contextmanager
def get_session():
    """Context manager para sesiones con commit/rollback automático."""
    session = SessionLocal()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
