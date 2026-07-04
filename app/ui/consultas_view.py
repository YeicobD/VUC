"""
Vista de consultas y reportes - Sistema VUC Fermar.
"""
import customtkinter as ctk
from tkinter import ttk, messagebox

from app.database import get_session
from app.models import Dependencia
from app.services.consultas import buscar_correspondencia
from app.services.reportes import exportar_excel, exportar_pdf
from app.config import ESTADOS_LABELS, TIPOS_LABELS


class ConsultasFrame(ctk.CTkFrame):
    def __init__(self, master, usuario_id: int, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.usuario_id = usuario_id
        self.registros = []
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(3, weight=1)
        self._cargar_dependencias()
        self._construir()
        self._buscar()

    def _cargar_dependencias(self):
        with get_session() as session:
            deps = session.query(Dependencia).all()
            self.dependencias = {d.nombre: d.id for d in deps}

    def _construir(self):
        titulo = ctk.CTkLabel(
            self, text="Consultas y reportes",
            font=ctk.CTkFont(size=20, weight="bold"),
        )
        titulo.grid(row=0, column=0, sticky="w", pady=(0, 12))

        # Barra de filtros
        filtros = ctk.CTkFrame(self)
        filtros.grid(row=1, column=0, sticky="ew", pady=(0, 8))
        filtros.grid_columnconfigure((0, 1, 2, 3), weight=1)

        self.filtro_texto = ctk.CTkEntry(filtros, placeholder_text="Radicado, asunto o remitente")
        self.filtro_texto.grid(row=0, column=0, padx=8, pady=8, sticky="ew")
        self.filtro_texto.bind("<Return>", lambda e: self._buscar())

        self.filtro_tipo = ctk.CTkOptionMenu(
            filtros, values=["Todos"] + list(TIPOS_LABELS.values()),
        )
        self.filtro_tipo.grid(row=0, column=1, padx=8, pady=8, sticky="ew")

        self.filtro_estado = ctk.CTkOptionMenu(
            filtros, values=["Todos"] + list(ESTADOS_LABELS.values()),
        )
        self.filtro_estado.grid(row=0, column=2, padx=8, pady=8, sticky="ew")

        self.filtro_dependencia = ctk.CTkOptionMenu(
            filtros, values=["Todas"] + list(self.dependencias.keys()),
        )
        self.filtro_dependencia.grid(row=0, column=3, padx=8, pady=8, sticky="ew")

        botones = ctk.CTkFrame(self, fg_color="transparent")
        botones.grid(row=2, column=0, sticky="ew", pady=(0, 8))

        ctk.CTkButton(botones, text="Buscar", command=self._buscar, width=120).pack(side="left", padx=(0, 8))
        ctk.CTkButton(
            botones, text="Exportar Excel", command=self._exportar_excel,
            width=140, fg_color="#1D6F42", hover_color="#155230",
        ).pack(side="left", padx=(0, 8))
        ctk.CTkButton(
            botones, text="Exportar PDF", command=self._exportar_pdf,
            width=140, fg_color="#B02E2E", hover_color="#8A2222",
        ).pack(side="left")

        self.contador = ctk.CTkLabel(botones, text="", text_color="gray")
        self.contador.pack(side="right")

        # Tabla de resultados (ttk.Treeview)
        contenedor = ctk.CTkFrame(self)
        contenedor.grid(row=3, column=0, sticky="nsew")
        contenedor.grid_columnconfigure(0, weight=1)
        contenedor.grid_rowconfigure(0, weight=1)

        columnas = ("radicado", "tipo", "fecha", "remitente", "asunto", "dependencia", "estado")
        self.tabla = ttk.Treeview(contenedor, columns=columnas, show="headings", height=15)

        anchos = {"radicado": 130, "tipo": 80, "fecha": 90, "remitente": 180,
                  "asunto": 280, "dependencia": 140, "estado": 100}
        encabezados = {"radicado": "Radicado", "tipo": "Tipo", "fecha": "Fecha",
                       "remitente": "Remitente", "asunto": "Asunto",
                       "dependencia": "Dependencia", "estado": "Estado"}

        for col in columnas:
            self.tabla.heading(col, text=encabezados[col])
            self.tabla.column(col, width=anchos[col], anchor="w")

        scroll = ttk.Scrollbar(contenedor, orient="vertical", command=self.tabla.yview)
        self.tabla.configure(yscrollcommand=scroll.set)
        self.tabla.grid(row=0, column=0, sticky="nsew", padx=(8, 0), pady=8)
        scroll.grid(row=0, column=1, sticky="ns", pady=8, padx=(0, 8))

        # Doble clic sobre una fila abre el detalle del radicado
        self.tabla.bind("<Double-1>", self._abrir_detalle)

        ayuda = ctk.CTkLabel(
            self, text="Doble clic sobre un radicado para ver el detalle y gestionar el trámite",
            text_color="gray", font=ctk.CTkFont(size=11),
        )
        ayuda.grid(row=4, column=0, sticky="w", pady=(4, 0))

    # ------------------------------------------------------------ acciones
    def _abrir_detalle(self, event=None):
        seleccion = self.tabla.selection()
        if not seleccion:
            return
        indice = self.tabla.index(seleccion[0])
        correspondencia = self.registros[indice]

        from app.ui.detalle_view import DetalleVentana
        DetalleVentana(
            self, correspondencia.id,
            usuario_id=self.usuario_id,
            al_cerrar=self._buscar,
        )

    def _filtros_actuales(self) -> dict:
        tipo_map = {v: k for k, v in TIPOS_LABELS.items()}
        estado_map = {v: k for k, v in ESTADOS_LABELS.items()}

        tipo = tipo_map.get(self.filtro_tipo.get())
        estado = estado_map.get(self.filtro_estado.get())
        dependencia_id = self.dependencias.get(self.filtro_dependencia.get())
        texto = self.filtro_texto.get().strip() or None

        return {
            "texto": texto,
            "tipo": tipo,
            "estado": estado,
            "dependencia_id": dependencia_id,
        }

    def _buscar(self):
        with get_session() as session:
            self.registros = buscar_correspondencia(session, **self._filtros_actuales())

        self.tabla.delete(*self.tabla.get_children())
        for c in self.registros:
            self.tabla.insert("", "end", values=(
                c.numero_radicado,
                TIPOS_LABELS.get(c.tipo, c.tipo),
                c.fecha_recepcion.strftime("%Y-%m-%d"),
                c.remitente.nombre if c.remitente else "",
                c.asunto,
                c.dependencia.nombre if c.dependencia else "Sin asignar",
                ESTADOS_LABELS.get(c.estado, c.estado),
            ))
        self.contador.configure(text=f"{len(self.registros)} resultados")

    def _exportar_excel(self):
        if not self.registros:
            messagebox.showinfo("Exportar", "No hay resultados para exportar.")
            return
        ruta = exportar_excel(self.registros)
        messagebox.showinfo("Exportar", f"Archivo generado:\n{ruta}")

    def _exportar_pdf(self):
        if not self.registros:
            messagebox.showinfo("Exportar", "No hay resultados para exportar.")
            return
        ruta = exportar_pdf(self.registros)
        messagebox.showinfo("Exportar", f"Archivo generado:\n{ruta}")
