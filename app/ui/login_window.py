"""
Ventana de inicio de sesión - Sistema VUC Fermar.
"""
import customtkinter as ctk

from app.database import get_session
from app.services.auth import autenticar
from app.config import EMPRESA

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")


class LoginWindow(ctk.CTk):
    """Ventana de autenticación. Al validar, guarda el usuario y se cierra."""

    def __init__(self):
        super().__init__()
        self.usuario_autenticado = None

        self.title(f"Iniciar sesión - {EMPRESA['sistema']}")
        self.geometry("420x420")
        self.resizable(False, False)

        contenedor = ctk.CTkFrame(self, corner_radius=16)
        contenedor.pack(expand=True, fill="both", padx=32, pady=32)

        ctk.CTkLabel(
            contenedor, text="VUC",
            font=ctk.CTkFont(size=32, weight="bold"),
        ).pack(pady=(32, 0))
        ctk.CTkLabel(
            contenedor, text=f"{EMPRESA['nombre']} · {EMPRESA['area']}",
            text_color="gray",
        ).pack(pady=(0, 24))

        self.usuario = ctk.CTkEntry(
            contenedor, placeholder_text="Usuario", width=260, height=38,
        )
        self.usuario.pack(pady=6)

        self.clave = ctk.CTkEntry(
            contenedor, placeholder_text="Contraseña", show="•", width=260, height=38,
        )
        self.clave.pack(pady=6)
        self.clave.bind("<Return>", lambda e: self._ingresar())

        ctk.CTkButton(
            contenedor, text="Ingresar", width=260, height=40,
            font=ctk.CTkFont(size=14, weight="bold"),
            command=self._ingresar,
        ).pack(pady=(16, 6))

        self.mensaje = ctk.CTkLabel(contenedor, text="", text_color="#C0392B")
        self.mensaje.pack(pady=(4, 16))

        self.usuario.focus()

    def _ingresar(self):
        nombre_usuario = self.usuario.get()
        clave = self.clave.get()

        if not nombre_usuario or not clave:
            self.mensaje.configure(text="Ingresa usuario y contraseña.")
            return

        with get_session() as session:
            u = autenticar(session, nombre_usuario, clave)
            if u is None:
                self.mensaje.configure(text="Credenciales incorrectas.")
                self.clave.delete(0, "end")
                return
            # Guardar datos simples (no el objeto ORM, para evitar sesiones abiertas)
            self.usuario_autenticado = {
                "id": u.id, "nombre": u.nombre, "usuario": u.usuario, "rol": u.rol,
            }

        self.destroy()
