"""
Modelos de datos - Sistema VUC Fermar.
Implementa el modelo entidad-relación diseñado en la fase de análisis.
"""
from datetime import datetime, date, time

from sqlalchemy import (
    Column, Integer, String, Date, Time, DateTime, Text, ForeignKey, UniqueConstraint,
)
from sqlalchemy.orm import relationship

from app.database import Base


class Persona(Base):
    """Remitentes y destinatarios (naturales o jurídicos)."""

    __tablename__ = "personas"

    id = Column(Integer, primary_key=True)
    nombre = Column(String(200), nullable=False)
    tipo = Column(String(20), nullable=False, default="natural")  # natural | juridica
    tipo_documento = Column(String(10))  # CC | NIT | CE | PAS | TI
    numero_documento = Column(String(30), index=True)
    empresa = Column(String(200))
    cargo = Column(String(100))
    correo = Column(String(150))
    telefono = Column(String(50))
    direccion = Column(String(250))
    creado_en = Column(DateTime, default=datetime.now)

    enviadas = relationship(
        "Correspondencia", back_populates="remitente",
        foreign_keys="Correspondencia.remitente_id",
    )
    recibidas = relationship(
        "Correspondencia", back_populates="destinatario",
        foreign_keys="Correspondencia.destinatario_id",
    )

    def __repr__(self) -> str:
        return f"<Persona {self.nombre}>"


class Dependencia(Base):
    """Áreas o dependencias de la empresa responsables del trámite."""

    __tablename__ = "dependencias"

    id = Column(Integer, primary_key=True)
    nombre = Column(String(150), nullable=False, unique=True)
    codigo = Column(String(20), nullable=False, unique=True)
    responsable = Column(String(150))
    correo = Column(String(150))
    activa = Column(Integer, default=1)

    correspondencias = relationship("Correspondencia", back_populates="dependencia")

    def __repr__(self) -> str:
        return f"<Dependencia {self.codigo} - {self.nombre}>"


class Usuario(Base):
    """Usuarios operadores del sistema (inicialmente la recepcionista)."""

    __tablename__ = "usuarios"

    id = Column(Integer, primary_key=True)
    nombre = Column(String(150), nullable=False)
    usuario = Column(String(50), nullable=False, unique=True)
    clave_hash = Column(String(255), nullable=False)
    rol = Column(String(30), nullable=False, default="operador")  # operador | admin
    activo = Column(Integer, default=1)
    creado_en = Column(DateTime, default=datetime.now)

    radicados = relationship("Correspondencia", back_populates="usuario")
    tramites = relationship("Tramite", back_populates="usuario")

    def __repr__(self) -> str:
        return f"<Usuario {self.usuario}>"


class Correspondencia(Base):
    """Registro central de correspondencia radicada."""

    __tablename__ = "correspondencias"
    __table_args__ = (
        UniqueConstraint("numero_radicado", name="uq_numero_radicado"),
    )

    id = Column(Integer, primary_key=True)
    numero_radicado = Column(String(30), nullable=False, index=True)
    tipo = Column(String(15), nullable=False, index=True)  # entrante | saliente | interna
    fecha_recepcion = Column(Date, nullable=False, default=date.today, index=True)
    hora_recepcion = Column(Time, nullable=False, default=lambda: datetime.now().time())
    asunto = Column(String(300), nullable=False)
    num_folios = Column(Integer, default=1)
    descripcion_anexos = Column(Text)
    estado = Column(String(20), nullable=False, default="recibido", index=True)
    observaciones = Column(Text)

    remitente_id = Column(Integer, ForeignKey("personas.id"), nullable=False)
    destinatario_id = Column(Integer, ForeignKey("personas.id"))
    dependencia_id = Column(Integer, ForeignKey("dependencias.id"))
    usuario_id = Column(Integer, ForeignKey("usuarios.id"), nullable=False)

    creado_en = Column(DateTime, default=datetime.now)

    remitente = relationship("Persona", back_populates="enviadas", foreign_keys=[remitente_id])
    destinatario = relationship("Persona", back_populates="recibidas", foreign_keys=[destinatario_id])
    dependencia = relationship("Dependencia", back_populates="correspondencias")
    usuario = relationship("Usuario", back_populates="radicados")
    tramites = relationship(
        "Tramite", back_populates="correspondencia",
        cascade="all, delete-orphan", order_by="Tramite.fecha_cambio",
    )

    def __repr__(self) -> str:
        return f"<Correspondencia {self.numero_radicado}>"


class Tramite(Base):
    """Historial de cambios de estado (trazabilidad del trámite)."""

    __tablename__ = "tramites"

    id = Column(Integer, primary_key=True)
    correspondencia_id = Column(Integer, ForeignKey("correspondencias.id"), nullable=False)
    estado_anterior = Column(String(20))
    estado_nuevo = Column(String(20), nullable=False)
    fecha_cambio = Column(DateTime, default=datetime.now, nullable=False)
    observacion = Column(Text)
    usuario_id = Column(Integer, ForeignKey("usuarios.id"), nullable=False)

    correspondencia = relationship("Correspondencia", back_populates="tramites")
    usuario = relationship("Usuario", back_populates="tramites")

    def __repr__(self) -> str:
        return f"<Tramite {self.estado_anterior} -> {self.estado_nuevo}>"
