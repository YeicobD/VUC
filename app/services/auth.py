"""
Servicio de autenticación y gestión de usuarios - Sistema VUC Fermar.
Contraseñas cifradas con PBKDF2 (hashlib, sin dependencias externas).
"""
import hashlib
import secrets

from sqlalchemy.orm import Session

from app.models import Usuario

_ITERACIONES = 100_000


def hash_clave(clave: str) -> str:
    """Genera un hash seguro: sal aleatoria + PBKDF2-SHA256."""
    sal = secrets.token_hex(16)
    hash_ = hashlib.pbkdf2_hmac(
        "sha256", clave.encode(), sal.encode(), _ITERACIONES
    ).hex()
    return f"{sal}${hash_}"


def verificar_clave(clave: str, clave_hash: str) -> bool:
    """Verifica una contraseña contra su hash almacenado."""
    try:
        sal, hash_almacenado = clave_hash.split("$")
    except ValueError:
        return False  # Hash con formato inválido (p. ej. datos antiguos)
    hash_calculado = hashlib.pbkdf2_hmac(
        "sha256", clave.encode(), sal.encode(), _ITERACIONES
    ).hex()
    return secrets.compare_digest(hash_calculado, hash_almacenado)


def autenticar(session: Session, usuario: str, clave: str) -> Usuario | None:
    """Retorna el usuario si las credenciales son válidas y está activo."""
    u = (
        session.query(Usuario)
        .filter(Usuario.usuario == usuario.strip().lower(), Usuario.activo == 1)
        .first()
    )
    if u and verificar_clave(clave, u.clave_hash):
        return u
    return None


def crear_usuario(
    session: Session,
    nombre: str,
    usuario: str,
    clave: str,
    rol: str = "operador",
) -> Usuario:
    """Crea un nuevo usuario con la contraseña cifrada."""
    if not nombre.strip() or not usuario.strip():
        raise ValueError("Nombre y usuario son obligatorios.")
    if len(clave) < 6:
        raise ValueError("La contraseña debe tener al menos 6 caracteres.")
    if rol not in ("operador", "admin"):
        raise ValueError("Rol inválido.")

    usuario = usuario.strip().lower()
    if session.query(Usuario).filter(Usuario.usuario == usuario).first():
        raise ValueError(f"El usuario '{usuario}' ya existe.")

    nuevo = Usuario(
        nombre=nombre.strip(),
        usuario=usuario,
        clave_hash=hash_clave(clave),
        rol=rol,
    )
    session.add(nuevo)
    session.flush()
    return nuevo


def cambiar_clave(session: Session, usuario_id: int, clave_nueva: str) -> None:
    """Restablece la contraseña de un usuario."""
    if len(clave_nueva) < 6:
        raise ValueError("La contraseña debe tener al menos 6 caracteres.")
    u = session.get(Usuario, usuario_id)
    if u is None:
        raise ValueError("El usuario no existe.")
    u.clave_hash = hash_clave(clave_nueva)
    session.flush()


def activar_desactivar(session: Session, usuario_id: int, activo: bool) -> None:
    """Activa o desactiva un usuario (no se eliminan para conservar trazabilidad)."""
    u = session.get(Usuario, usuario_id)
    if u is None:
        raise ValueError("El usuario no existe.")
    u.activo = 1 if activo else 0
    session.flush()
