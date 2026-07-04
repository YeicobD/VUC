"""
Vista de estadísticas e indicadores - Sistema VUC Fermar.
"""
import customtkinter as ctk

from app.database import get_session
from app.services.consultas import estadisticas_generales
from app.config import ESTADOS_LABELS, TIPOS_LABELS


class EstadisticasFrame(ctk.CTkFrame):
    def __init__(self, master, usuario_id: int, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.usuario_id = usuario_id
        self.grid_columnconfigure((0, 1, 2), weight=1)
        self._construir()

    def _construir(self):
        with get_session() as session:
            stats = estadisticas_generales(session)

        titulo = ctk.CTkLabel(
            self, text=f"Estadísticas de gestión - {stats['year']}",
            font=ctk.CTkFont(size=20, weight="bold"),
        )
        titulo.grid(row=0, column=0, columnspan=3, sticky="w", pady=(0, 16))

        # Tarjetas de indicadores principales
        self._tarjeta("Total radicados", str(stats["total"]), 1, 0)
        self._tarjeta("Tasa de respuesta", f"{stats['tasa_respuesta']}%", 1, 1)
        self._tarjeta("Sin asignar", str(stats["sin_asignar"]), 1, 2)

        # Distribución por tipo
        frame_tipo = self._seccion("Por tipo de correspondencia", 2, 0)
        for tipo, cantidad in stats["por_tipo"].items():
            self._fila_dato(frame_tipo, TIPOS_LABELS.get(tipo, tipo), cantidad, stats["total"])

        # Distribución por estado
        frame_estado = self._seccion("Por estado del trámite", 2, 1)
        for estado, cantidad in stats["por_estado"].items():
            self._fila_dato(frame_estado, ESTADOS_LABELS.get(estado, estado), cantidad, stats["total"])

        # Por dependencia
        frame_dep = self._seccion("Por dependencia", 2, 2)
        for nombre, cantidad in stats["por_dependencia"][:8]:
            self._fila_dato(frame_dep, nombre, cantidad, stats["total"])

        # Gráfica de volumen mensual
        self._grafica_mensual(stats["por_mes"], fila=3)

    def _grafica_mensual(self, por_mes: dict, fila: int):
        """Gráfica de barras del volumen mensual, dibujada con canvas nativo."""
        import tkinter as tk

        frame = ctk.CTkFrame(self, corner_radius=12)
        frame.grid(row=fila, column=0, columnspan=3, sticky="ew", padx=6, pady=(16, 0))

        ctk.CTkLabel(
            frame, text="Volumen mensual de radicados",
            font=ctk.CTkFont(size=14, weight="bold"),
        ).pack(anchor="w", padx=14, pady=(12, 4))

        meses = ["Ene", "Feb", "Mar", "Abr", "May", "Jun",
                 "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]
        valores = [por_mes.get(f"{m:02d}", 0) for m in range(1, 13)]
        maximo = max(valores) if any(valores) else 1

        ancho, alto = 760, 160
        canvas = tk.Canvas(frame, width=ancho, height=alto,
                           bg="#EBEBEB", highlightthickness=0)
        canvas.pack(padx=14, pady=(0, 14))

        margen, base = 20, alto - 28
        ancho_barra = (ancho - 2 * margen) / 12 * 0.6
        paso = (ancho - 2 * margen) / 12

        for i, (mes, valor) in enumerate(zip(meses, valores)):
            x = margen + i * paso + paso / 2
            altura_barra = (valor / maximo) * (base - 30) if maximo else 0
            if valor > 0:
                canvas.create_rectangle(
                    x - ancho_barra / 2, base - altura_barra,
                    x + ancho_barra / 2, base,
                    fill="#2A6FB0", outline="",
                )
                canvas.create_text(x, base - altura_barra - 10,
                                   text=str(valor), font=("Segoe UI", 9, "bold"),
                                   fill="#333333")
            canvas.create_text(x, base + 14, text=mes,
                               font=("Segoe UI", 9), fill="#666666")

    def _tarjeta(self, titulo: str, valor: str, fila: int, columna: int):
        tarjeta = ctk.CTkFrame(self, corner_radius=12)
        tarjeta.grid(row=fila, column=columna, sticky="ew", padx=6, pady=(0, 16))
        ctk.CTkLabel(
            tarjeta, text=valor, font=ctk.CTkFont(size=32, weight="bold"),
        ).pack(pady=(16, 2))
        ctk.CTkLabel(
            tarjeta, text=titulo, font=ctk.CTkFont(size=13), text_color="gray",
        ).pack(pady=(0, 16))

    def _seccion(self, titulo: str, fila: int, columna: int) -> ctk.CTkFrame:
        frame = ctk.CTkFrame(self, corner_radius=12)
        frame.grid(row=fila, column=columna, sticky="nsew", padx=6)
        ctk.CTkLabel(
            frame, text=titulo, font=ctk.CTkFont(size=14, weight="bold"),
        ).pack(anchor="w", padx=14, pady=(12, 6))
        return frame

    def _fila_dato(self, parent, etiqueta: str, cantidad: int, total: int):
        fila = ctk.CTkFrame(parent, fg_color="transparent")
        fila.pack(fill="x", padx=14, pady=2)
        ctk.CTkLabel(fila, text=etiqueta, anchor="w").pack(side="left")
        porcentaje = round(cantidad / total * 100) if total else 0
        ctk.CTkLabel(
            fila, text=f"{cantidad} ({porcentaje}%)", text_color="gray",
        ).pack(side="right")
