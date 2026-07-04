"""
Formulario de registro de correspondencia - Sistema VUC Fermar.
"""
import customtkinter as ctk
from tkinter import messagebox

from app.database import get_session
from app.models import Dependencia
from app.services.radicacion import radicar_correspondencia
from app.config import TIPOS_LABELS


class RegistroFrame(ctk.CTkFrame):
    def __init__(self, master, usuario_id: int, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.usuario_id = usuario_id
        self.grid_columnconfigure((0, 1), weight=1)
        self._cargar_dependencias()
        self._construir()

    def _cargar_dependencias(self):
        with get_session() as session:
            deps = session.query(Dependencia).filter(Dependencia.activa == 1).all()
            self.dependencias = {d.nombre: d.id for d in deps}

    def _construir(self):
        titulo = ctk.CTkLabel(
            self, text="Registrar correspondencia",
            font=ctk.CTkFont(size=20, weight="bold"),
        )
        titulo.grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 16))

        # Tipo de correspondencia
        self._label("Tipo de correspondencia *", 1, 0)
        self.tipo = ctk.CTkSegmentedButton(
            self, values=list(TIPOS_LABELS.values()),
        )
        self.tipo.set("Entrante")
        self.tipo.grid(row=2, column=0, sticky="ew", padx=(0, 8), pady=(0, 12))

        # Dependencia
        self._label("Dependencia responsable", 1, 1)
        valores_dep = ["Sin asignar"] + list(self.dependencias.keys())
        self.dependencia = ctk.CTkOptionMenu(self, values=valores_dep)
        self.dependencia.grid(row=2, column=1, sticky="ew", padx=(8, 0), pady=(0, 12))

        # Remitente / Destinatario
        self._label("Remitente *", 3, 0)
        self.remitente = ctk.CTkEntry(self, placeholder_text="Nombre o razón social")
        self.remitente.grid(row=4, column=0, sticky="ew", padx=(0, 8), pady=(0, 12))

        self._label("Destinatario", 3, 1)
        self.destinatario = ctk.CTkEntry(self, placeholder_text="Nombre del destinatario")
        self.destinatario.grid(row=4, column=1, sticky="ew", padx=(8, 0), pady=(0, 12))

        # Documento de identidad (opcional)
        tipos_doc = ["—", "NIT", "CC", "CE", "PAS", "TI"]

        self._label("Documento del remitente (opcional)", 5, 0)
        fila_doc_rem = ctk.CTkFrame(self, fg_color="transparent")
        fila_doc_rem.grid(row=6, column=0, sticky="ew", padx=(0, 8), pady=(0, 12))
        fila_doc_rem.grid_columnconfigure(1, weight=1)
        self.remitente_tipo_doc = ctk.CTkOptionMenu(fila_doc_rem, values=tipos_doc, width=90)
        self.remitente_tipo_doc.grid(row=0, column=0, padx=(0, 8))
        self.remitente_num_doc = ctk.CTkEntry(fila_doc_rem, placeholder_text="Número (NIT o cédula)")
        self.remitente_num_doc.grid(row=0, column=1, sticky="ew")

        self._label("Documento del destinatario (opcional)", 5, 1)
        fila_doc_des = ctk.CTkFrame(self, fg_color="transparent")
        fila_doc_des.grid(row=6, column=1, sticky="ew", padx=(8, 0), pady=(0, 12))
        fila_doc_des.grid_columnconfigure(1, weight=1)
        self.destinatario_tipo_doc = ctk.CTkOptionMenu(fila_doc_des, values=tipos_doc, width=90)
        self.destinatario_tipo_doc.grid(row=0, column=0, padx=(0, 8))
        self.destinatario_num_doc = ctk.CTkEntry(fila_doc_des, placeholder_text="Número (NIT o cédula)")
        self.destinatario_num_doc.grid(row=0, column=1, sticky="ew")

        # Asunto
        self._label("Asunto *", 7, 0)
        self.asunto = ctk.CTkEntry(self, placeholder_text="Descripción breve del documento")
        self.asunto.grid(row=8, column=0, columnspan=2, sticky="ew", pady=(0, 12))

        # Folios / Anexos
        self._label("Número de folios", 9, 0)
        self.folios = ctk.CTkEntry(self, placeholder_text="1")
        self.folios.grid(row=10, column=0, sticky="ew", padx=(0, 8), pady=(0, 12))

        self._label("Anexos", 9, 1)
        self.anexos = ctk.CTkEntry(self, placeholder_text="Ej: 1 CD, 2 planos")
        self.anexos.grid(row=10, column=1, sticky="ew", padx=(8, 0), pady=(0, 12))

        # Observaciones
        self._label("Observaciones", 11, 0)
        self.observaciones = ctk.CTkTextbox(self, height=70)
        self.observaciones.grid(row=12, column=0, columnspan=2, sticky="ew", pady=(0, 16))

        # Botón radicar
        self.btn_radicar = ctk.CTkButton(
            self, text="Radicar correspondencia", height=42,
            font=ctk.CTkFont(size=14, weight="bold"),
            command=self._radicar,
        )
        self.btn_radicar.grid(row=13, column=0, columnspan=2, sticky="ew")

        # Resultado
        self.resultado = ctk.CTkLabel(self, text="", font=ctk.CTkFont(size=13))
        self.resultado.grid(row=14, column=0, columnspan=2, pady=(12, 0))

    def _label(self, texto: str, fila: int, columna: int):
        etiqueta = ctk.CTkLabel(self, text=texto, anchor="w")
        padx = (0, 8) if columna == 0 else (8, 0)
        etiqueta.grid(row=fila, column=columna, sticky="w", padx=padx, pady=(0, 2))

    # ------------------------------------------------------------ acciones
    def _radicar(self):
        tipo_map = {v: k for k, v in TIPOS_LABELS.items()}
        tipo = tipo_map[self.tipo.get()]

        dep_nombre = self.dependencia.get()
        dependencia_id = self.dependencias.get(dep_nombre)

        try:
            folios = int(self.folios.get() or "1")
        except ValueError:
            messagebox.showwarning("Validación", "El número de folios debe ser un número entero.")
            return

        try:
            with get_session() as session:
                tipo_doc_rem = self.remitente_tipo_doc.get()
                tipo_doc_des = self.destinatario_tipo_doc.get()
                correspondencia = radicar_correspondencia(
                    session,
                    tipo=tipo,
                    asunto=self.asunto.get(),
                    remitente_nombre=self.remitente.get(),
                    remitente_tipo_doc=tipo_doc_rem if tipo_doc_rem != "—" else None,
                    remitente_num_doc=self.remitente_num_doc.get() or None,
                    destinatario_nombre=self.destinatario.get() or None,
                    destinatario_tipo_doc=tipo_doc_des if tipo_doc_des != "—" else None,
                    destinatario_num_doc=self.destinatario_num_doc.get() or None,
                    dependencia_id=dependencia_id,
                    num_folios=folios,
                    descripcion_anexos=self.anexos.get() or None,
                    observaciones=self.observaciones.get("1.0", "end").strip() or None,
                    usuario_id=self.usuario_id,
                )
                radicado = correspondencia.numero_radicado
        except ValueError as error:
            messagebox.showwarning("Validación", str(error))
            return
        except Exception as error:
            messagebox.showerror("Error", f"No fue posible radicar: {error}")
            return

        self.resultado.configure(
            text=f"Radicado generado: {radicado}",
            text_color="green",
        )
        self._limpiar()

    def _limpiar(self):
        self.remitente.delete(0, "end")
        self.destinatario.delete(0, "end")
        self.remitente_num_doc.delete(0, "end")
        self.destinatario_num_doc.delete(0, "end")
        self.remitente_tipo_doc.set("—")
        self.destinatario_tipo_doc.set("—")
        self.asunto.delete(0, "end")
        self.folios.delete(0, "end")
        self.anexos.delete(0, "end")
        self.observaciones.delete("1.0", "end")
