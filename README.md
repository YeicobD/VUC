# Sistema VUC – Ventanilla Única de Correspondencia

Aplicación de escritorio para la gestión de correspondencia del área de Gestión Documental de Fermar.

**Fase 1** del proyecto de transformación digital en Gestión Documental.

## Funcionalidades

- Registro de correspondencia entrante, saliente e interna.
- Generación automática de números de radicado (formato `ENT-2026-00001`).
- Registro automático de fecha y hora de recepción.
- Gestión de remitentes, destinatarios y dependencias.
- Control de estados del trámite con trazabilidad completa (recibido → asignado → en trámite → respondido → archivado).
- Búsqueda avanzada por radicado, asunto, remitente, tipo, estado y dependencia.
- Exportación de reportes a Excel y PDF.
- Estadísticas e indicadores de gestión documental.

## Requisitos

- Python 3.10 o superior (probado con 3.12).
- Windows, macOS o Linux.

## Instalación

```bash
# 1. Clonar o copiar el proyecto en el equipo de recepción

# 2. Crear entorno virtual
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # macOS / Linux

# 3. Instalar dependencias
pip install -r requirements.txt

# 4. Ejecutar la aplicación
python main.py
```

Al primer arranque se crea automáticamente:
- La base de datos SQLite en `data/vuc_fermar.db`.
- El usuario operador inicial (`recepcion`).
- Las dependencias de ejemplo (editar en `main.py` según la estructura real de Fermar).

## Estructura del proyecto

```
vuc_fermar/
├── main.py                      # Punto de entrada
├── requirements.txt
├── data/                        # Base de datos SQLite (se crea sola)
├── reportes_generados/          # Salida de Excel y PDF
└── app/
    ├── config.py                # Configuración central
    ├── database.py              # Conexión SQLAlchemy
    ├── models.py                # Entidades (MER implementado)
    ├── services/
    │   ├── radicacion.py        # Lógica de radicación y estados
    │   ├── consultas.py         # Búsquedas y estadísticas
    │   └── reportes.py          # Exportación Excel / PDF
    └── ui/
        ├── main_window.py       # Ventana principal
        ├── registro_form.py     # Formulario de registro
        ├── consultas_view.py    # Consultas y exportación
        └── estadisticas_view.py # Indicadores de gestión
```

## Arquitectura

Tres capas desacopladas:

1. **Presentación** (CustomTkinter): ventanas y formularios. No contiene lógica de negocio.
2. **Lógica de negocio** (`app/services/`): radicación, estados, consultas, reportes. Independiente de la interfaz — reutilizable en la futura versión web (Fase 2: Archivo Central).
3. **Datos** (SQLAlchemy + SQLite): modelos y persistencia. Migrable a PostgreSQL sin cambiar los servicios.

## Respaldo de datos

La base de datos completa es el archivo `data/vuc_fermar.db`. Para respaldar, basta copiarlo a una ubicación segura (recomendado: diario, al cierre de jornada).

## Personalización para Fermar

- **Dependencias reales**: editar la lista en `main.py` → `crear_datos_iniciales()`.
- **Prefijos de radicado**: editar `PREFIJOS_RADICADO` en `app/config.py`.
- **Datos de la empresa** (encabezados de reportes): editar `EMPRESA` en `app/config.py`.

---

Desarrollado como propuesta de mejora e innovación para el área de Gestión Documental de Fermar.
