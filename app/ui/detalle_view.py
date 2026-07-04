"""
Ventana de detalle de radicado - Sistema VUC Fermar.
Muestra la información completa, el historial de trámites (trazabilidad)
y permite cambiar el estado o asignar dependencia.
"""
import customtkinter as ctk
from tkinter import messagebox

from app.database import get_session
from app.models import Correspondencia, Dependencia
from app.services.radicacion import cambiar_estado, asignar_dependencia
from app.config import ESTADOS_TRAMITE, ESTADOS_LABELS, TIPOS_LABELS


class DetalleVentana(ctk.CTkToplevel):
    """Ventana emergente con el detalle completo de un radicado."""

    def __init__(self, master, correspondencia_id: int, usuario_id: int, al_cerrar=None):
        super().__init__(master)
        self.correspondencia_id = correspondencia_id
        self.usuario_id = usuario_id
        self.al_cerrar = al_cerrar

        self.title("Detalle del radicado")
        self.geometry("720x640")
        self.minsize(640, 560)
        self.grab_set()  # Ventana modal

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        self._cargar_dependencias()
        self._construir()

    def _cargar_dependencias(self):
        with get_session() as session:
            deps = session.query(Dependencia).filter(Dependencia.activa == 1).all()
            self.dependencias = {d.nombre: d.id for d in deps}

    # ------------------------------------------------------------------ UI
    def _construir(self):
        with get_session() as session:
            c = (
                session.query(Correspondencia)
                .filter(Correspondencia.id == self.correspondencia_id)
                .first()
            )
            if c is None:
                messagebox.showerror("Error", "El radicado no existe.")
                self.destroy()
                return

            def _persona_texto(p):
                if p is None:
                    return "—"
                if p.numero_documento:
                    return f"{p.nombre} ({p.tipo_documento or 'Doc'} {p.numero_documento})"
                return p.nombre

            datos = {
                "radicado": c.numero_radicado,
                "tipo": TIPOS_LABELS.get(c.tipo, c.tipo),
                "fecha": c.fecha_recepcion.strftime("%Y-%m-%d"),
                "hora": c.hora_recepcion.strftime("%H:%M"),
                "remitente": _persona_texto(c.remitente),
                "destinatario": _persona_texto(c.destinatario),
                "asunto": c.asunto,
                "folios": str(c.num_folios),
                "anexos": c.descripcion_anexos or "—",
                "dependencia": c.dependencia.nombre if c.dependencia else "Sin asignar",
                "estado": c.estado,
                "observaciones": c.observaciones or "—",
            }
            tramites = [
                {
                    "fecha": t.fecha_cambio.strftime("%Y-%m-%d %H:%M"),
                    "anterior": ESTADOS_LABELS.get(t.estado_anterior, t.estado_anterior or "—"),
                    "nuevo": ESTADOS_LABELS.get(t.estado_nuevo, t.estado_nuevo),
                    "observacion": t.observacion or "",
                    "usuario": t.usuario.nombre if t.usuario else "",
                }
                for t in c.tramites
            ]

        # --- Encabezado -------------------------------------------------
        encabezado = ctk.CTkFrame(self, corner_radius=12)
        encabezado.grid(row=0, column=0, sticky="ew", padx=16, pady=(16, 8))
        encabezado.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            encabezado, text=datos["radicado"],
            font=ctk.CTkFont(size=22, weight="bold"),
        ).grid(row=0, column=0, padx=16, pady=(12, 0), sticky="w")

        self.badge_estado = ctk.CTkLabel(
            encabezado, text=ESTADOS_LABELS.get(datos["estado"], datos["estado"]),
            fg_color=self._color_estado(datos["estado"]), corner_radius=8,
            text_color="white", font=ctk.CTkFont(size=12, weight="bold"),
            padx=12, pady=4,
        )
        self.badge_estado.grid(row=0, column=2, padx=16, pady=(12, 0), sticky="e")

        ctk.CTkLabel(
            encabezado,
            text=f"{datos['tipo']}  ·  {datos['fecha']} {datos['hora']}",
            text_color="gray",
        ).grid(row=1, column=0, columnspan=3, padx=16, pady=(0, 12), sticky="w")

        # --- Datos del documento -----------------------------------------
        info = ctk.CTkFrame(self, corner_radius=12)
        info.grid(row=1, column=0, sticky="ew", padx=16, pady=8)
        info.grid_columnconfigure((1, 3), weight=1)

        campos = [
            ("Remitente", datos["remitente"], 0, 0),
            ("Destinatario", datos["destinatario"], 0, 2),
            ("Asunto", datos["asunto"], 1, 0, 3),
            ("Folios", datos["folios"], 2, 0),
            ("Anexos", datos["anexos"], 2, 2),
            ("Dependencia", datos["dependencia"], 3, 0),
            ("Observaciones", datos["observaciones"], 4, 0, 3),
        ]
        for campo in campos:
            etiqueta, valor, fila, col = campo[0], campo[1], campo[2], campo[3]
            colspan = campo[4] if len(campo) > 4 else 1
            ctk.CTkLabel(
                info, text=etiqueta, text_color="gray",
                font=ctk.CTkFont(size=11),
            ).grid(row=fila * 2, column=col, columnspan=colspan, sticky="w", padx=16, pady=(8, 0))
            ctk.CTkLabel(
                info, text=valor, anchor="w", wraplength=600, justify="left",
            ).grid(row=fila * 2 + 1, column=col, columnspan=colspan, sticky="w", padx=16, pady=(0, 4))

        # --- Historial de trámites ----------------------------------------
        historial = ctk.CTkFrame(self, corner_radius=12)
        historial.grid(row=2, column=0, sticky="nsew", padx=16, pady=8)
        historial.grid_columnconfigure(0, weight=1)
        historial.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(
            historial, text="Historial del trámite (trazabilidad)",
            font=ctk.CTkFont(size=14, weight="bold"),
        ).grid(row=0, column=0, sticky="w", padx=16, pady=(12, 4))

        lista = ctk.CTkScrollableFrame(historial, fg_color="transparent")
        lista.grid(row=1, column=0, sticky="nsew", padx=8, pady=(0, 8))

        for t in tramites:
            item = ctk.CTkFrame(lista, corner_radius=8)
            item.pack(fill="x", padx=8, pady=3)
            texto = f"{t['fecha']}   {t['anterior']}  →  {t['nuevo']}"
            ctk.CTkLabel(
                item, text=texto, anchor="w",
                font=ctk.CTkFont(size=12, weight="bold"),
            ).pack(anchor="w", padx=12, pady=(6, 0))
            detalle = t["observacion"] or "Sin observación"
            ctk.CTkLabel(
                item, text=f"{detalle}  ·  {t['usuario']}",
                anchor="w", text_color="gray", font=ctk.CTkFont(size=11),
            ).pack(anchor="w", padx=12, pady=(0, 6))

        # --- Acciones -----------------------------------------------------
        acciones = ctk.CTkFrame(self, corner_radius=12)
        acciones.grid(row=3, column=0, sticky="ew", padx=16, pady=(8, 16))
        acciones.grid_columnconfigure((0, 1, 2), weight=1)

        # Cambiar estado
        estados_disponibles = [
            ESTADOS_LABELS[e] for e in ESTADOS_TRAMITE if e != datos["estado"]
        ]
        self.nuevo_estado = ctk.CTkOptionMenu(acciones, values=estados_disponibles)
        self.nuevo_estado.grid(row=0, column=0, padx=(16, 8), pady=12, sticky="ew")

        self.observacion_cambio = ctk.CTkEntry(
            acciones, placeholder_text="Observación del cambio (opcional)",
        )
        self.observacion_cambio.grid(row=0, column=1, padx=8, pady=12, sticky="ew")

        ctk.CTkButton(
            acciones, text="Cambiar estado", command=self._cambiar_estado,
        ).grid(row=0, column=2, padx=(8, 16), pady=12, sticky="ew")

        # Asignar dependencia (solo visible si está sin asignar)
        if datos["dependencia"] == "Sin asignar" and self.dependencias:
            self.dep_seleccion = ctk.CTkOptionMenu(
                acciones, values=list(self.dependencias.keys()),
            )
            self.dep_seleccion.grid(row=1, column=0, columnspan=2, padx=(16, 8), pady=(0, 12), sticky="ew")
            ctk.CTkButton(
                acciones, text="Asignar dependencia",
                command=self._asignar_dependencia, fg_color="#5A7D2A", hover_color="#46621F",
            ).grid(row=1, column=2, padx=(8, 16), pady=(0, 12), sticky="ew")

    @staticmethod
    def _color_estado(estado: str) -> str:
        colores = {
            "recibido": "#C08A00",
            "asignado": "#2A6FB0",
            "en_tramite": "#7A4FB0",
            "respondido": "#2E8B57",
            "archivado": "#6B7280",
        }
        return colores.get(estado, "#6B7280")

    # ------------------------------------------------------------ acciones
    def _cambiar_estado(self):
        estado_map = {v: k for k, v in ESTADOS_LABELS.items()}
        nuevo = estado_map[self.nuevo_estado.get()]
        observacion = self.observacion_cambio.get().strip() or None

        try:
            with get_session() as session:
                cambiar_estado(
                    session, self.correspondencia_id, nuevo,
                    usuario_id=self.usuario_id, observacion=observacion,
                )
        except Exception as error:
            messagebox.showerror("Error", f"No fue posible cambiar el estado: {error}")
            return

        self._refrescar()

    def _asignar_dependencia(self):
        dep_id = self.dependencias[self.dep_seleccion.get()]
        try:
            with get_session() as session:
                asignar_dependencia(
                    session, self.correspondencia_id, dep_id,
                    usuario_id=self.usuario_id,
                )
        except Exception as error:
            messagebox.showerror("Error", f"No fue posible asignar: {error}")
            return

        self._refrescar()

    def _refrescar(self):
        """Reconstruye la ventana con los datos actualizados."""
        for widget in self.winfo_children():
            widget.destroy()
        self._construir()
        if self.al_cerrar:
            self.al_cerrar()
