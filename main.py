"""
Sistema VUC - Fermar
Punto de entrada de la aplicación.
"""
from app.database import init_db, get_session
from app.models import Usuario, Dependencia
from app.services.auth import hash_clave


def crear_datos_iniciales():
    """Crea los usuarios y dependencias iniciales si la base está vacía."""
    with get_session() as session:
        if session.query(Usuario).count() == 0:
            session.add(Usuario(
                nombre="Administrador",
                usuario="admin",
                clave_hash=hash_clave("admin123"),
                rol="admin",
            ))
            session.add(Usuario(
                nombre="Recepcionista VUC",
                usuario="recepcion",
                clave_hash=hash_clave("recepcion123"),
                rol="operador",
            ))

        if session.query(Dependencia).count() == 0:
            dependencias = [
                ("Gerencia", "GER"),
                ("Gestión Documental", "GD"),
                ("Talento Humano", "TH"),
                ("Contabilidad", "CON"),
                ("Abastecimiento", "ABA"),
                ("Precomisionamiento y Calidad", "PYC"),
                ("Costos", "COS"),
                ("Programación", "PRG"),
                ("Comunicación", "COM"),
                ("Contratación", "CTR"),
                ("Entorno", "ENT"),
                ("Jurídica", "JUR"),
            ]
            for nombre, codigo in dependencias:
                session.add(Dependencia(nombre=nombre, codigo=codigo))


def main():
    init_db()
    crear_datos_iniciales()

    # 1. Autenticación
    from app.ui.login_window import LoginWindow
    login = LoginWindow()
    login.mainloop()

    usuario = login.usuario_autenticado
    if usuario is None:
        return  # Cerró la ventana sin autenticarse

    # 2. Aplicación principal
    from app.ui.main_window import MainWindow
    app = MainWindow(usuario=usuario)
    app.mainloop()


if __name__ == "__main__":
    main()
