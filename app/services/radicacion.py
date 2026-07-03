"""
Servicio de radicación - Sistema VUC Fermar.
Lógica de negocio para registro de correspondencia y control de estados.
"""
from datetime import date, datetime

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.config import PREFIJOS_RADICADO, ESTADOS_TRAMITE
from app.models import Correspondencia, Tramite, Persona, Dependencia


def generar_numero_radicado(session: Session, tipo: str, fecha: date | None = None) -> str:
    """
    Genera el siguiente número de radicado del año para el tipo dado.
    Formato: ENT-2025-00001
    """
    if tipo not in PREFIJOS_RADICADO:
        raise ValueError(f"Tipo de correspondencia inválido: {tipo}")

    fecha = fecha or date.today()
    prefijo = PREFIJOS_RADICADO[tipo]
    patron = f"{prefijo}-{fecha.year}-%"

    ultimo = (
        session.query(func.max(Correspondencia.numero_radicado))
        .filter(Correspondencia.numero_radicado.like(patron))
        .scalar()
    )

    secuencial = int(ultimo.split("-")[-1]) + 1 if ultimo else 1
    return f"{prefijo}-{fecha.year}-{secuencial:05d}"


def obtener_o_crear_persona(session: Session, nombre: str, **datos) -> Persona:
    """Busca una persona por nombre exacto; si no existe la crea."""
    nombre = nombre.strip()
    persona = session.query(Persona).filter(func.lower(Persona.nombre) == nombre.lower()).first()
    if persona is None:
        persona = Persona(nombre=nombre, **datos)
        session.add(persona)
        session.flush()
    return persona


def radicar_correspondencia(
    session: Session,
    *,
    tipo: str,
    asunto: str,
    remitente_nombre: str,
    usuario_id: int,
    destinatario_nombre: str | None = None,
    dependencia_id: int | None = None,
    num_folios: int = 1,
    descripcion_anexos: str | None = None,
    observaciones: str | None = None,
) -> Correspondencia:
    """
    Radica una nueva correspondencia:
    1. Genera el número de radicado automáticamente.
    2. Registra fecha y hora de recepción.
    3. Crea remitente/destinatario si no existen.
    4. Crea el primer registro de trámite (estado: recibido).
    """
    if not asunto or not asunto.strip():
        raise ValueError("El asunto es obligatorio.")
    if not remitente_nombre or not remitente_nombre.strip():
        raise ValueError("El remitente es obligatorio.")
    if num_folios < 0:
        raise ValueError("El número de folios no puede ser negativo.")

    remitente = obtener_o_crear_persona(session, remitente_nombre)
    destinatario = (
        obtener_o_crear_persona(session, destinatario_nombre)
        if destinatario_nombre and destinatario_nombre.strip()
        else None
    )

    ahora = datetime.now()
    estado_inicial = "asignado" if dependencia_id else "recibido"

    correspondencia = Correspondencia(
        numero_radicado=generar_numero_radicado(session, tipo),
        tipo=tipo,
        fecha_recepcion=ahora.date(),
        hora_recepcion=ahora.time().replace(microsecond=0),
        asunto=asunto.strip(),
        num_folios=num_folios,
        descripcion_anexos=descripcion_anexos,
        estado=estado_inicial,
        observaciones=observaciones,
        remitente_id=remitente.id,
        destinatario_id=destinatario.id if destinatario else None,
        dependencia_id=dependencia_id,
        usuario_id=usuario_id,
    )
    session.add(correspondencia)
    session.flush()

    tramite = Tramite(
        correspondencia_id=correspondencia.id,
        estado_anterior=None,
        estado_nuevo=estado_inicial,
        observacion="Radicación inicial",
        usuario_id=usuario_id,
    )
    session.add(tramite)
    session.flush()

    return correspondencia


def cambiar_estado(
    session: Session,
    correspondencia_id: int,
    nuevo_estado: str,
    usuario_id: int,
    observacion: str | None = None,
) -> Correspondencia:
    """Cambia el estado del trámite y registra el histórico."""
    if nuevo_estado not in ESTADOS_TRAMITE:
        raise ValueError(f"Estado inválido: {nuevo_estado}")

    correspondencia = session.get(Correspondencia, correspondencia_id)
    if correspondencia is None:
        raise ValueError(f"No existe correspondencia con id {correspondencia_id}")

    if correspondencia.estado == nuevo_estado:
        return correspondencia

    tramite = Tramite(
        correspondencia_id=correspondencia.id,
        estado_anterior=correspondencia.estado,
        estado_nuevo=nuevo_estado,
        observacion=observacion,
        usuario_id=usuario_id,
    )
    correspondencia.estado = nuevo_estado
    session.add(tramite)
    session.flush()

    return correspondencia


def asignar_dependencia(
    session: Session,
    correspondencia_id: int,
    dependencia_id: int,
    usuario_id: int,
) -> Correspondencia:
    """Asigna la dependencia responsable y actualiza el estado a 'asignado'."""
    dependencia = session.get(Dependencia, dependencia_id)
    if dependencia is None:
        raise ValueError(f"No existe dependencia con id {dependencia_id}")

    correspondencia = session.get(Correspondencia, correspondencia_id)
    if correspondencia is None:
        raise ValueError(f"No existe correspondencia con id {correspondencia_id}")

    correspondencia.dependencia_id = dependencia_id
    if correspondencia.estado == "recibido":
        cambiar_estado(
            session, correspondencia_id, "asignado", usuario_id,
            observacion=f"Asignada a {dependencia.nombre}",
        )
    session.flush()
    return correspondencia
