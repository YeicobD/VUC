"""
Sistema VUC - Fermar
Punto de entrada de la aplicación.
"""
from app.database import init_db, get_session
from app.models import Usuario, Dependencia


def crear_datos_iniciales():
    """Crea el usuario operador y dependencias de ejemplo si no existen."""
    with get_session() as session:
        if session.query(Usuario).count() == 0:
            session.add(Usuario(
                nombre="Recepcionista VUC",
                usuario="recepcion",
                clave_hash="cambiar_en_produccion",
                rol="operador",
            ))
        if session.query(Dependencia).count() == 0:
            dependencias = [
                ("Gerencia General", "GG"),
                ("Gestión Documental", "GD"),
                ("Recursos Humanos", "RH"),
                ("Contabilidad", "CO"),
                ("Producción", "PR"),
                ("Compras", "CM"),
            ]
            for nombre, codigo in dependencias:
                session.add(Dependencia(nombre=nombre, codigo=codigo))


def main():
    init_db()
    crear_datos_iniciales()

    from app.ui.main_window import MainWindow
    app = MainWindow(usuario_id=1)
    app.mainloop()


if __name__ == "__main__":
    main()
