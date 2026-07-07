"""
Panel de administración - Sistema VUC Fermar.
Solo visible para usuarios con rol 'admin':
- Gestión de usuarios (crear, activar/desactivar, restablecer contraseña).
- Gestión de dependencias (crear, activar/desactivar).
- Supervisión de actividad (radicados por usuario).
"""
import customtkinter as ctk
from tkinter import messagebox, simpledialog

from sqlalchemy import func

from app.database import get_session
from app.models import Usuario, Dependencia, Correspondencia
from app.services.auth import crear_usuario, cambiar_clave, activar_desactivar


class AdminFrame(ctk.CTkFrame):
    def __init__(self, master, usuario_id: int, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.usuario_id = usuario_id
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(
            self, text="Administración",
            font=ctk.CTkFont(size=20, weight="bold"),
        ).grid(row=0, column=0, sticky="w", pady=(0, 12))

        self.tabs = ctk.CTkTabview(self)
        self.tabs.grid(row=1, column=0, sticky="nsew")
        self.tabs.add("Usuarios")
        self.tabs.add("Dependencias")
        self.tabs.add("Actividad")

        self._construir_usuarios()
        self._construir_dependencias()
        self._construir_actividad()

    # ================================================== TAB: USUARIOS
    def _construir_usuarios(self):
        tab = self.tabs.tab("Usuarios")
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_rowconfigure(1, weight=1)

        # Formulario de creación
        form = ctk.CTkFrame(tab)
        form.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        form.grid_columnconfigure((0, 1, 2, 3), weight=1)

        self.nuevo_nombre = ctk.CTkEntry(form, placeholder_text="Nombre completo")
        self.nuevo_nombre.grid(row=0, column=0, padx=6, pady=8, sticky="ew")
        self.nuevo_usuario = ctk.CTkEntry(form, placeholder_text="Usuario")
        self.nuevo_usuario.grid(row=0, column=1, padx=6, pady=8, sticky="ew")
        self.nueva_clave = ctk.CTkEntry(form, placeholder_text="Contraseña", show="•")
        self.nueva_clave.grid(row=0, column=2, padx=6, pady=8, sticky="ew")
        self.nuevo_rol = ctk.CTkOptionMenu(form, values=["operador", "admin"], width=110)
        self.nuevo_rol.grid(row=0, column=3, padx=6, pady=8)
        ctk.CTkButton(form, text="Crear usuario", command=self._crear_usuario).grid(
            row=0, column=4, padx=6, pady=8,
        )

        # Lista de usuarios
        self.lista_usuarios = ctk.CTkScrollableFrame(tab, fg_color="transparent")
        self.lista_usuarios.grid(row=1, column=0, sticky="nsew")
        self._refrescar_usuarios()

    def _refrescar_usuarios(self):
        for w in self.lista_usuarios.winfo_children():
            w.destroy()

        with get_session() as session:
            usuarios = session.query(Usuario).order_by(Usuario.id).all()
            datos = [
                {"id": u.id, "nombre": u.nombre, "usuario": u.usuario,
                 "rol": u.rol, "activo": u.activo}
                for u in usuarios
            ]

        for u in datos:
            fila = ctk.CTkFrame(self.lista_usuarios, corner_radius=8)
            fila.pack(fill="x", padx=4, pady=3)

            estado = "Activo" if u["activo"] else "Inactivo"
            color = "#2E8B57" if u["activo"] else "#9CA3AF"
            texto = f"{u['nombre']}   ·   {u['usuario']}   ·   {u['rol']}"

            ctk.CTkLabel(fila, text=texto, anchor="w").pack(
                side="left", padx=12, pady=8,
            )
            ctk.CTkLabel(
                fila, text=estado, text_color="white", fg_color=color,
                corner_radius=6, padx=8, pady=2, font=ctk.CTkFont(size=11),
            ).pack(side="left", padx=6)

            # No permitir desactivarse a sí mismo
            if u["id"] != self.usuario_id:
                accion = "Desactivar" if u["activo"] else "Activar"
                ctk.CTkButton(
                    fila, text=accion, width=90,
                    fg_color="#B02E2E" if u["activo"] else "#2E8B57",
                    command=lambda uid=u["id"], act=u["activo"]: self._toggle_usuario(uid, act),
                ).pack(side="right", padx=6, pady=6)

            ctk.CTkButton(
                fila, text="Restablecer clave", width=130, fg_color="#6B7280",
                command=lambda uid=u["id"], nom=u["nombre"]: self._reset_clave(uid, nom),
            ).pack(side="right", padx=6, pady=6)

    def _crear_usuario(self):
        try:
            with get_session() as session:
                crear_usuario(
                    session,
                    nombre=self.nuevo_nombre.get(),
                    usuario=self.nuevo_usuario.get(),
                    clave=self.nueva_clave.get(),
                    rol=self.nuevo_rol.get(),
                )
        except ValueError as error:
            messagebox.showwarning("Validación", str(error))
            return

        self.nuevo_nombre.delete(0, "end")
        self.nuevo_usuario.delete(0, "end")
        self.nueva_clave.delete(0, "end")
        self._refrescar_usuarios()

    def _toggle_usuario(self, usuario_id: int, activo_actual: int):
        with get_session() as session:
            activar_desactivar(session, usuario_id, not activo_actual)
        self._refrescar_usuarios()

    def _reset_clave(self, usuario_id: int, nombre: str):
        nueva = simpledialog.askstring(
            "Restablecer contraseña",
            f"Nueva contraseña para {nombre} (mínimo 6 caracteres):",
            show="•", parent=self,
        )
        if not nueva:
            return
        try:
            with get_session() as session:
                cambiar_clave(session, usuario_id, nueva)
            messagebox.showinfo("Listo", f"Contraseña de {nombre} actualizada.")
        except ValueError as error:
            messagebox.showwarning("Validación", str(error))

    # ================================================== TAB: DEPENDENCIAS
    def _construir_dependencias(self):
        tab = self.tabs.tab("Dependencias")
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_rowconfigure(1, weight=1)

        form = ctk.CTkFrame(tab)
        form.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        form.grid_columnconfigure((0, 2), weight=1)

        self.dep_nombre = ctk.CTkEntry(form, placeholder_text="Nombre de la dependencia")
        self.dep_nombre.grid(row=0, column=0, padx=6, pady=8, sticky="ew")
        self.dep_codigo = ctk.CTkEntry(form, placeholder_text="Código (ej: GD)", width=110)
        self.dep_codigo.grid(row=0, column=1, padx=6, pady=8)
        self.dep_responsable = ctk.CTkEntry(form, placeholder_text="Responsable (opcional)")
        self.dep_responsable.grid(row=0, column=2, padx=6, pady=8, sticky="ew")
        ctk.CTkButton(form, text="Crear dependencia", command=self._crear_dependencia).grid(
            row=0, column=3, padx=6, pady=8,
        )

        self.lista_deps = ctk.CTkScrollableFrame(tab, fg_color="transparent")
        self.lista_deps.grid(row=1, column=0, sticky="nsew")
        self._refrescar_dependencias()

    def _refrescar_dependencias(self):
        for w in self.lista_deps.winfo_children():
            w.destroy()

        with get_session() as session:
            deps = session.query(Dependencia).order_by(Dependencia.nombre).all()
            datos = [
                {"id": d.id, "nombre": d.nombre, "codigo": d.codigo,
                 "responsable": d.responsable or "—", "activa": d.activa}
                for d in deps
            ]

        for d in datos:
            fila = ctk.CTkFrame(self.lista_deps, corner_radius=8)
            fila.pack(fill="x", padx=4, pady=3)

            texto = f"{d['codigo']}   ·   {d['nombre']}   ·   Responsable: {d['responsable']}"
            ctk.CTkLabel(fila, text=texto, anchor="w").pack(side="left", padx=12, pady=8)

            estado = "Activa" if d["activa"] else "Inactiva"
            color = "#2E8B57" if d["activa"] else "#9CA3AF"
            ctk.CTkLabel(
                fila, text=estado, text_color="white", fg_color=color,
                corner_radius=6, padx=8, pady=2, font=ctk.CTkFont(size=11),
            ).pack(side="left", padx=6)

            accion = "Desactivar" if d["activa"] else "Activar"
            ctk.CTkButton(
                fila, text=accion, width=90,
                fg_color="#B02E2E" if d["activa"] else "#2E8B57",
                command=lambda did=d["id"], act=d["activa"]: self._toggle_dependencia(did, act),
            ).pack(side="right", padx=6, pady=6)

    def _crear_dependencia(self):
        nombre = self.dep_nombre.get().strip()
        codigo = self.dep_codigo.get().strip().upper()
        if not nombre or not codigo:
            messagebox.showwarning("Validación", "Nombre y código son obligatorios.")
            return

        try:
            with get_session() as session:
                existe = session.query(Dependencia).filter(
                    (Dependencia.nombre == nombre) | (Dependencia.codigo == codigo)
                ).first()
                if existe:
                    raise ValueError("Ya existe una dependencia con ese nombre o código.")
                session.add(Dependencia(
                    nombre=nombre, codigo=codigo,
                    responsable=self.dep_responsable.get().strip() or None,
                ))
        except ValueError as error:
            messagebox.showwarning("Validación", str(error))
            return

        self.dep_nombre.delete(0, "end")
        self.dep_codigo.delete(0, "end")
        self.dep_responsable.delete(0, "end")
        self._refrescar_dependencias()

    def _toggle_dependencia(self, dep_id: int, activa_actual: int):
        with get_session() as session:
            d = session.get(Dependencia, dep_id)
            d.activa = 0 if activa_actual else 1
        self._refrescar_dependencias()

    # ================================================== TAB: ACTIVIDAD
    def _construir_actividad(self):
        tab = self.tabs.tab("Actividad")
        tab.grid_columnconfigure(0, weight=1)

        with get_session() as session:
            actividad = (
                session.query(
                    Usuario.nombre,
                    func.count(Correspondencia.id),
                    func.max(Correspondencia.creado_en),
                )
                .outerjoin(Correspondencia, Correspondencia.usuario_id == Usuario.id)
                .group_by(Usuario.id)
                .all()
            )

        ctk.CTkLabel(
            tab, text="Radicados por usuario",
            font=ctk.CTkFont(size=14, weight="bold"),
        ).grid(row=0, column=0, sticky="w", padx=8, pady=(8, 4))

        for i, (nombre, total, ultimo) in enumerate(actividad, start=1):
            fila = ctk.CTkFrame(tab, corner_radius=8)
            fila.grid(row=i, column=0, sticky="ew", padx=8, pady=3)
            fila.grid_columnconfigure(0, weight=1)

            ultimo_texto = ultimo.strftime("%Y-%m-%d %H:%M") if ultimo else "Sin actividad"
            ctk.CTkLabel(fila, text=nombre, anchor="w",
                         font=ctk.CTkFont(weight="bold")).grid(
                row=0, column=0, sticky="w", padx=12, pady=(8, 0))
            ctk.CTkLabel(
                fila, text=f"Total radicados: {total}   ·   Último: {ultimo_texto}",
                anchor="w", text_color="gray",
            ).grid(row=1, column=0, sticky="w", padx=12, pady=(0, 8))
