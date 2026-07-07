"""
Ventana principal - Sistema VUC Fermar.
Navegación lateral + área de contenido intercambiable.
"""
import customtkinter as ctk

from app.config import EMPRESA
from app.ui.registro_form import RegistroFrame
from app.ui.consultas_view import ConsultasFrame
from app.ui.estadisticas_view import EstadisticasFrame

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")


class MainWindow(ctk.CTk):
    def __init__(self, usuario: dict):
        super().__init__()
        self.usuario = usuario
        self.usuario_id = usuario["id"]

        self.title(f"{EMPRESA['sistema']} - {EMPRESA['nombre']}")
        self.geometry("1200x720")
        self.minsize(1000, 640)

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self._crear_sidebar()
        self._crear_contenido()
        self.mostrar_registro()

    # ------------------------------------------------------------------ UI
    def _crear_sidebar(self):
        self.sidebar = ctk.CTkFrame(self, width=220, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_rowconfigure(6, weight=1)

        titulo = ctk.CTkLabel(
            self.sidebar, text="VUC\nFermar",
            font=ctk.CTkFont(size=22, weight="bold"), justify="left",
        )
        titulo.grid(row=0, column=0, padx=20, pady=(24, 4), sticky="w")

        subtitulo = ctk.CTkLabel(
            self.sidebar, text=EMPRESA["area"],
            font=ctk.CTkFont(size=12), text_color="gray",
        )
        subtitulo.grid(row=1, column=0, padx=20, pady=(0, 24), sticky="w")

        self.btn_registro = self._boton_nav("Registrar correspondencia", self.mostrar_registro, 2)
        self.btn_consultas = self._boton_nav("Consultas y reportes", self.mostrar_consultas, 3)
        self.btn_estadisticas = self._boton_nav("Estadísticas", self.mostrar_estadisticas, 4)

        if self.usuario["rol"] == "admin":
            self.btn_admin = self._boton_nav("Administración", self.mostrar_admin, 5)

        sesion = ctk.CTkLabel(
            self.sidebar,
            text=f"Sesión: {self.usuario['nombre']}\nRol: {self.usuario['rol']}",
            font=ctk.CTkFont(size=11), text_color="gray", justify="left",
        )
        sesion.grid(row=7, column=0, padx=20, pady=(0, 4), sticky="sw")

        version = ctk.CTkLabel(
            self.sidebar, text="v1.0 - Fase 1",
            font=ctk.CTkFont(size=11), text_color="gray",
        )
        version.grid(row=8, column=0, padx=20, pady=(0, 16), sticky="w")

    def _boton_nav(self, texto: str, comando, fila: int) -> ctk.CTkButton:
        boton = ctk.CTkButton(
            self.sidebar, text=texto, command=comando,
            anchor="w", height=40, corner_radius=8,
            fg_color="transparent", text_color=("gray10", "gray90"),
            hover_color=("gray85", "gray25"),
        )
        boton.grid(row=fila, column=0, padx=12, pady=4, sticky="ew")
        return boton

    def _crear_contenido(self):
        self.contenido = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self.contenido.grid(row=0, column=1, sticky="nsew", padx=16, pady=16)
        self.contenido.grid_columnconfigure(0, weight=1)
        self.contenido.grid_rowconfigure(0, weight=1)
        self.frame_actual = None

    def _cambiar_frame(self, frame_cls, **kwargs):
        if self.frame_actual is not None:
            self.frame_actual.destroy()
        self.frame_actual = frame_cls(self.contenido, usuario_id=self.usuario_id, **kwargs)
        self.frame_actual.grid(row=0, column=0, sticky="nsew")

    # ---------------------------------------------------------- navegación
    def mostrar_registro(self):
        self._cambiar_frame(RegistroFrame)

    def mostrar_consultas(self):
        self._cambiar_frame(ConsultasFrame)

    def mostrar_estadisticas(self):
        self._cambiar_frame(EstadisticasFrame)

    def mostrar_admin(self):
        from app.ui.admin_view import AdminFrame
        self._cambiar_frame(AdminFrame)
