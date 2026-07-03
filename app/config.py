"""
Configuración central del Sistema VUC - Fermar.
"""
from pathlib import Path

# Directorio base de la aplicación
BASE_DIR = Path(__file__).resolve().parent.parent

# Directorio de datos (base de datos y respaldos)
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

# Directorio de salida para reportes
REPORTS_DIR = BASE_DIR / "reportes_generados"
REPORTS_DIR.mkdir(exist_ok=True)

# Ruta de la base de datos SQLite
DATABASE_PATH = DATA_DIR / "vuc_fermar.db"
DATABASE_URL = f"sqlite:///{DATABASE_PATH}"

# Información de la empresa (para encabezados de reportes)
EMPRESA = {
    "nombre": "Fermar",
    "area": "Gestión Documental",
    "sistema": "Ventanilla Única de Correspondencia (VUC)",
}

# Prefijos de radicado por tipo de correspondencia
PREFIJOS_RADICADO = {
    "entrante": "ENT",
    "saliente": "SAL",
    "interna": "INT",
}

# Estados válidos del trámite (en orden de flujo)
ESTADOS_TRAMITE = [
    "recibido",
    "asignado",
    "en_tramite",
    "respondido",
    "archivado",
]

# Etiquetas legibles para la interfaz
ESTADOS_LABELS = {
    "recibido": "Recibido",
    "asignado": "Asignado",
    "en_tramite": "En trámite",
    "respondido": "Respondido",
    "archivado": "Archivado",
}

TIPOS_LABELS = {
    "entrante": "Entrante",
    "saliente": "Saliente",
    "interna": "Interna",
}
