"""
Servicio de consultas y estadísticas - Sistema VUC Fermar.
"""
from datetime import date

from sqlalchemy import func, or_
from sqlalchemy.orm import Session, joinedload

from app.models import Correspondencia, Persona, Dependencia


def buscar_correspondencia(
    session: Session,
    *,
    radicado: str | None = None,
    texto: str | None = None,
    tipo: str | None = None,
    estado: str | None = None,
    dependencia_id: int | None = None,
    fecha_desde: date | None = None,
    fecha_hasta: date | None = None,
    limite: int = 200,
) -> list[Correspondencia]:
    """Búsqueda avanzada con filtros combinables."""
    query = (
        session.query(Correspondencia)
        .options(
            joinedload(Correspondencia.remitente),
            joinedload(Correspondencia.destinatario),
            joinedload(Correspondencia.dependencia),
        )
    )

    if radicado:
        query = query.filter(Correspondencia.numero_radicado.ilike(f"%{radicado.strip()}%"))
    if texto:
        patron = f"%{texto.strip()}%"
        query = query.join(
            Persona, Correspondencia.remitente_id == Persona.id
        ).filter(
            or_(
                Correspondencia.asunto.ilike(patron),
                Persona.nombre.ilike(patron),
            )
        )
    if tipo:
        query = query.filter(Correspondencia.tipo == tipo)
    if estado:
        query = query.filter(Correspondencia.estado == estado)
    if dependencia_id:
        query = query.filter(Correspondencia.dependencia_id == dependencia_id)
    if fecha_desde:
        query = query.filter(Correspondencia.fecha_recepcion >= fecha_desde)
    if fecha_hasta:
        query = query.filter(Correspondencia.fecha_recepcion <= fecha_hasta)

    return query.order_by(Correspondencia.creado_en.desc()).limit(limite).all()


def estadisticas_generales(session: Session, year: int | None = None) -> dict:
    """Indicadores básicos de gestión documental."""
    year = year or date.today().year
    base = session.query(Correspondencia).filter(
        func.strftime("%Y", Correspondencia.fecha_recepcion) == str(year)
    )

    total = base.count()

    por_tipo = dict(
        session.query(Correspondencia.tipo, func.count(Correspondencia.id))
        .filter(func.strftime("%Y", Correspondencia.fecha_recepcion) == str(year))
        .group_by(Correspondencia.tipo)
        .all()
    )

    por_estado = dict(
        session.query(Correspondencia.estado, func.count(Correspondencia.id))
        .filter(func.strftime("%Y", Correspondencia.fecha_recepcion) == str(year))
        .group_by(Correspondencia.estado)
        .all()
    )

    por_dependencia = (
        session.query(Dependencia.nombre, func.count(Correspondencia.id))
        .join(Correspondencia, Correspondencia.dependencia_id == Dependencia.id)
        .filter(func.strftime("%Y", Correspondencia.fecha_recepcion) == str(year))
        .group_by(Dependencia.nombre)
        .order_by(func.count(Correspondencia.id).desc())
        .all()
    )

    por_mes = dict(
        session.query(
            func.strftime("%m", Correspondencia.fecha_recepcion),
            func.count(Correspondencia.id),
        )
        .filter(func.strftime("%Y", Correspondencia.fecha_recepcion) == str(year))
        .group_by(func.strftime("%m", Correspondencia.fecha_recepcion))
        .all()
    )

    respondidos = por_estado.get("respondido", 0) + por_estado.get("archivado", 0)
    tasa_respuesta = round(respondidos / total * 100, 1) if total else 0.0
    sin_asignar = por_estado.get("recibido", 0)

    return {
        "year": year,
        "total": total,
        "por_tipo": por_tipo,
        "por_estado": por_estado,
        "por_dependencia": por_dependencia,
        "por_mes": por_mes,
        "tasa_respuesta": tasa_respuesta,
        "sin_asignar": sin_asignar,
    }
