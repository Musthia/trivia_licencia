# -*- coding: utf-8 -*-
"""
trivia_moto.py
==============

Módulo de trivia visual sobre señales de tránsito para la licencia de moto.

Fuente de datos
---------------
* ``recursos/senales.json``: 140 señales con su definición técnica.
* ``recursos/señales/imageN.png``: imagen asociada a cada señal.

La aplicación muestra una señal y pide elegir su definición técnica entre
cuatro opciones. Los distractores se eligen preferentemente de la misma
categoría para que la pregunta no sea trivial. Cada respuesta muestra la
definición exacta tomada del JSON y la señal de origen.

No requiere dependencias externas: usa ``tkinter`` y ``PhotoImage``, que
soporta PNG de forma nativa.

Ejecutar::

    python trivia_moto.py
"""

from __future__ import annotations

import json
import random
import tkinter as tk
from dataclasses import dataclass
from pathlib import Path
from tkinter import messagebox, ttk
from typing import Iterable, Sequence

BASE_DIR = Path(__file__).resolve().parent
CARPETA_RECURSOS = BASE_DIR / "recursos"
SENALES_JSON = CARPETA_RECURSOS / "senales.json"

COLOR_FONDO = "#f4f6f9"
COLOR_HEADER = "#0f3d5e"
COLOR_TEXTO = "#1f2937"
COLOR_SUAVE = "#64748b"
COLOR_BORDE = "#cbd5e1"
COLOR_OK = "#166534"
COLOR_OK_BG = "#dcfce7"
COLOR_MAL = "#b91c1c"
COLOR_MAL_BG = "#fee2e2"
COLOR_OPCION = "#ffffff"

CATEGORIAS: tuple[str, ...] = (
    "Prohibición",
    "Velocidad",
    "Circulación",
    "Advertencia",
    "Información",
)


@dataclass(frozen=True)
class Senal:
    """Una señal del banco, con su imagen resuelta a una ruta absoluta."""

    id: int
    significado: str
    imagen: Path
    categoria: str


@dataclass(frozen=True)
class Pregunta:
    """Pregunta preparada para una ronda."""

    senal: Senal
    opciones: tuple[str, ...]
    indice_correcto: int


def _normalizar(texto: str) -> str:
    return " ".join(texto.casefold().split())


def categoria_de(id_senal: int) -> str:
    """Agrupa las señales por bloques del banco de 140 imágenes."""

    if 1 <= id_senal <= 25:
        return "Prohibición"
    if 26 <= id_senal <= 55:
        return "Velocidad"
    if 56 <= id_senal <= 78:
        return "Circulación"
    if 79 <= id_senal <= 130:
        return "Advertencia"
    if 131 <= id_senal <= 140:
        return "Información"
    return "Otras"


def _resolver_imagen(valor: object, base: Path, id_senal: int) -> Path:
    """Resuelve rutas relativas del JSON aunque se ejecute desde otra carpeta."""

    if isinstance(valor, str) and valor.strip():
        crudo = valor.strip().replace("\\", "/")
        ruta = Path(crudo)
        candidatas = [ruta] if ruta.is_absolute() else [
            base / ruta,
            base / "señales" / ruta.name,
            BASE_DIR / ruta,
        ]
        for candidata in candidatas:
            if candidata.is_file():
                return candidata.resolve()
        return candidatas[0]

    # Tolerancia por si el JSON no trae la clave "imagen".
    for extension in (".png", ".jpg", ".jpeg"):
        candidata = base / "señales" / f"image{id_senal}{extension}"
        if candidata.is_file():
            return candidata.resolve()
    return base / "señales" / f"image{id_senal}.png"


def cargar_senales(ruta_json: str | Path | None = None) -> list[Senal]:
    """
    Carga y valida el banco de señales.

    Se ignoran entradas sin definición o sin imagen disponible, y se eliminan
    definiciones duplicadas para que nunca haya dos respuestas correctas
    iguales dentro de una misma pregunta.
    """

    ruta = Path(ruta_json) if ruta_json is not None else SENALES_JSON
    if not ruta.is_file():
        raise FileNotFoundError(f"No se encontró el archivo de señales: {ruta}")

    datos = json.loads(ruta.read_text(encoding="utf-8-sig"))
    if isinstance(datos, dict):
        datos = datos.get("senales") or datos.get("preguntas") or datos.get("items") or []
    if not isinstance(datos, list):
        raise ValueError("senales.json debe contener una lista de señales.")

    base = ruta.parent
    salida: list[Senal] = []
    vistos: set[str] = set()

    for posicion, item in enumerate(datos, start=1):
        if not isinstance(item, dict):
            continue
        significado = str(
            item.get("significado")
            or item.get("definicion")
            or item.get("definición")
            or item.get("nombre")
            or ""
        ).strip()
        if not significado:
            continue
        clave = _normalizar(significado)
        if clave in vistos:
            continue
        vistos.add(clave)

        try:
            id_senal = int(item.get("id", posicion))
        except (TypeError, ValueError):
            id_senal = posicion

        imagen = _resolver_imagen(item.get("imagen"), base, id_senal)
        if not imagen.is_file():
            continue

        salida.append(
            Senal(
                id=id_senal,
                significado=significado,
                imagen=imagen,
                categoria=categoria_de(id_senal),
            )
        )

    if not salida:
        raise RuntimeError(
            "No se pudo cargar ninguna señal. Revisá senales.json y la carpeta "
            "recursos/señales."
        )

    salida.sort(key=lambda senal: senal.id)
    return salida


def _elegir_distractores(
    correcta: Senal,
    grupo: Sequence[Senal],
    todas: Sequence[Senal],
    rng: random.Random,
) -> list[str]:
    """Elige tres definiciones falsas, priorizando la misma categoría."""

    def candidatas(fuente: Iterable[Senal]) -> list[str]:
        valores = [
            senal.significado
            for senal in fuente
            if senal.id != correcta.id
        ]
        rng.shuffle(valores)
        return valores

    opciones = [correcta.significado]
    claves = {_normalizar(correcta.significado)}

    for fuente in (grupo, todas):
        for significado in candidatas(fuente):
            clave = _normalizar(significado)
            if clave in claves:
                continue
            claves.add(clave)
            opciones.append(significado)
            if len(opciones) == 4:
                return opciones

    return opciones


def construir_ronda(
    senales: Sequence[Senal],
    categoria: str = "Todas",
    rng: random.Random | None = None,
    maximo: int | None = None,
) -> list[Pregunta]:
    """Prepara una ronda mezclada con cuatro opciones por señal."""

    generador = rng or random.Random()
    disponibles = [senal for senal in senales if categoria in ("Todas", senal.categoria)]
    if len(disponibles) < 4:
        disponibles = list(senales)

    orden = list(disponibles)
    generador.shuffle(orden)
    if maximo is not None:
        orden = orden[:maximo]

    preguntas: list[Pregunta] = []
    for senal in orden:
        grupo = [otra for otra in disponibles if otra.categoria == senal.categoria]
        opciones = _elegir_distractores(senal, grupo, senales, generador)
        if len(opciones) < 4:
            continue
        generador.shuffle(opciones)
        preguntas.append(
            Pregunta(
                senal=senal,
                opciones=tuple(opciones),
                indice_correcto=opciones.index(senal.significado),
            )
        )
    return preguntas


class TriviaMotoApp:
    """Interfaz tkinter de la trivia visual de señales."""

    def __init__(
        self,
        root: tk.Tk,
        ruta_json: str | Path | None = None,
        rng: random.Random | None = None,
        max_preguntas: int | None = None,
    ):
        self.root = root
        self.ruta_json = Path(ruta_json) if ruta_json is not None else SENALES_JSON
        self.rng = rng or random.Random()
        self.max_preguntas = max_preguntas

        self.senales: list[Senal] = []
        self.preguntas: list[Pregunta] = []
        self.indice = 0
        self.aciertos = 0
        self.respondiendo = False
        self._foto: tk.PhotoImage | None = None

        self.filtro_categoria = tk.StringVar(value="Todas")
        self._crear_widgets()
        self.recargar_senales(inicial=True)

    # ------------------------------------------------------------------
    # Interfaz
    # ------------------------------------------------------------------
    def _crear_widgets(self) -> None:
        self.root.title("Trivia de Señales de Tránsito — Licencia de Moto")
        self.root.geometry("940x740")
        self.root.minsize(820, 680)
        self.root.configure(bg=COLOR_FONDO)

        header = tk.Frame(self.root, bg=COLOR_HEADER, padx=22, pady=12)
        header.pack(fill="x")
        tk.Label(
            header,
            text="🛵  Trivia de Señales de Tránsito",
            font=("Segoe UI", 16, "bold"),
            fg="white",
            bg=COLOR_HEADER,
        ).pack(side="left")
        tk.Label(
            header,
            text="Licencia de moto · definiciones técnicas",
            font=("Segoe UI", 10),
            fg="#bae6fd",
            bg=COLOR_HEADER,
        ).pack(side="left", padx=(14, 0), pady=(4, 0))

        self.lbl_marcador = tk.Label(
            header,
            text="Aciertos: 0 / 0",
            font=("Segoe UI", 11, "bold"),
            fg="#e0f2fe",
            bg=COLOR_HEADER,
        )
        self.lbl_marcador.pack(side="right")

        barra = tk.Frame(self.root, bg=COLOR_FONDO, padx=22, pady=10)
        barra.pack(fill="x")

        tk.Label(
            barra,
            text="Categoría:",
            font=("Segoe UI", 10),
            fg=COLOR_TEXTO,
            bg=COLOR_FONDO,
        ).pack(side="left")

        self.cmb_categoria = ttk.Combobox(
            barra,
            textvariable=self.filtro_categoria,
            state="readonly",
            width=18,
            values=("Todas",) + CATEGORIAS,
        )
        self.cmb_categoria.pack(side="left", padx=(8, 14))
        self.cmb_categoria.bind("<<ComboboxSelected>>", lambda _evento: self.iniciar_ronda())

        self.btn_nueva = tk.Button(
            barra,
            text="Nueva ronda",
            font=("Segoe UI", 10, "bold"),
            bg="#0ea5e9",
            fg="white",
            activebackground="#0284c7",
            activeforeground="white",
            relief="flat",
            padx=14,
            pady=4,
            cursor="hand2",
            command=self.iniciar_ronda,
        )
        self.btn_nueva.pack(side="left")

        self.btn_recargar = tk.Button(
            barra,
            text="Recargar señales",
            font=("Segoe UI", 9),
            bg="#e2e8f0",
            fg=COLOR_TEXTO,
            activebackground="#cbd5e1",
            relief="flat",
            padx=12,
            pady=4,
            cursor="hand2",
            command=self.recargar_senales,
        )
        self.btn_recargar.pack(side="left", padx=(8, 0))

        self.lbl_estado = tk.Label(
            barra,
            text="",
            font=("Segoe UI", 9),
            fg=COLOR_SUAVE,
            bg=COLOR_FONDO,
        )
        self.lbl_estado.pack(side="right")

        cuerpo = tk.Frame(self.root, bg=COLOR_FONDO, padx=22, pady=4)
        cuerpo.pack(fill="both", expand=True)
        cuerpo.columnconfigure(0, weight=0, minsize=310)
        cuerpo.columnconfigure(1, weight=1)
        cuerpo.rowconfigure(0, weight=1)

        # ---- tarjeta de imagen ----
        tarjeta = tk.Frame(
            cuerpo,
            bg="white",
            highlightbackground=COLOR_BORDE,
            highlightthickness=1,
            padx=12,
            pady=12,
        )
        tarjeta.grid(row=0, column=0, sticky="nsew", padx=(0, 18))

        self.lbl_categoria_senal = tk.Label(
            tarjeta,
            text="",
            font=("Segoe UI", 9, "bold"),
            fg=COLOR_SUAVE,
            bg="white",
        )
        self.lbl_categoria_senal.pack(pady=(0, 6))

        marco_imagen = tk.Frame(
            tarjeta,
            bg="#f8fafc",
            width=280,
            height=280,
            highlightbackground="#e2e8f0",
            highlightthickness=1,
        )
        marco_imagen.pack()
        marco_imagen.pack_propagate(False)

        self.lbl_imagen = tk.Label(
            marco_imagen,
            text="Cargando señal…",
            font=("Segoe UI", 11),
            fg=COLOR_SUAVE,
            bg="#f8fafc",
        )
        self.lbl_imagen.pack(expand=True)

        self.lbl_id_senal = tk.Label(
            tarjeta,
            text="",
            font=("Segoe UI", 9),
            fg=COLOR_SUAVE,
            bg="white",
        )
        self.lbl_id_senal.pack(pady=(8, 0))

        # ---- panel de pregunta ----
        panel = tk.Frame(cuerpo, bg=COLOR_FONDO)
        panel.grid(row=0, column=1, sticky="nsew")
        panel.columnconfigure(0, weight=1)

        self.lbl_progreso = tk.Label(
            panel,
            text="",
            font=("Segoe UI", 9),
            fg=COLOR_SUAVE,
            bg=COLOR_FONDO,
            anchor="w",
        )
        self.lbl_progreso.grid(row=0, column=0, sticky="ew")

        self.barra_progreso = ttk.Progressbar(
            panel,
            orient="horizontal",
            mode="determinate",
            maximum=100,
        )
        self.barra_progreso.grid(row=1, column=0, sticky="ew", pady=(2, 14))

        self.lbl_pregunta = tk.Label(
            panel,
            text="¿Cuál es la definición técnica de esta señal?",
            font=("Segoe UI", 15, "bold"),
            fg=COLOR_TEXTO,
            bg=COLOR_FONDO,
            anchor="w",
            justify="left",
            wraplength=520,
        )
        self.lbl_pregunta.grid(row=2, column=0, sticky="ew", pady=(0, 12))

        self.marco_opciones = tk.Frame(panel, bg=COLOR_FONDO)
        self.marco_opciones.grid(row=3, column=0, sticky="ew")
        self.marco_opciones.columnconfigure(0, weight=1)

        self.botones: list[tk.Button] = []
        for posicion in range(4):
            boton = tk.Button(
                self.marco_opciones,
                text="",
                font=("Segoe UI", 10),
                anchor="w",
                justify="left",
                wraplength=500,
                bg=COLOR_OPCION,
                fg=COLOR_TEXTO,
                activebackground="#e0f2fe",
                activeforeground=COLOR_TEXTO,
                disabledforeground=COLOR_SUAVE,
                relief="solid",
                bd=1,
                padx=12,
                pady=8,
                cursor="hand2",
                command=lambda indice=posicion: self.responder(indice),
            )
            boton.grid(row=posicion, column=0, sticky="ew", pady=4)
            self.botones.append(boton)

        self.lbl_resultado = tk.Label(
            panel,
            text="",
            font=("Segoe UI", 11, "bold"),
            fg=COLOR_TEXTO,
            bg=COLOR_FONDO,
            anchor="w",
            justify="left",
            wraplength=520,
        )
        self.lbl_resultado.grid(row=4, column=0, sticky="ew", pady=(12, 2))

        self.lbl_fuente = tk.Label(
            panel,
            text="",
            font=("Segoe UI", 9),
            fg=COLOR_SUAVE,
            bg=COLOR_FONDO,
            anchor="w",
            justify="left",
            wraplength=520,
        )
        self.lbl_fuente.grid(row=5, column=0, sticky="ew")

        self.btn_siguiente = tk.Button(
            panel,
            text="Siguiente señal →",
            font=("Segoe UI", 11, "bold"),
            bg=COLOR_HEADER,
            fg="white",
            activebackground="#155e75",
            activeforeground="white",
            relief="flat",
            padx=22,
            pady=8,
            cursor="hand2",
            command=self.siguiente_pregunta,
        )
        self.btn_siguiente.grid(row=6, column=0, sticky="w", pady=(16, 0))
        self.btn_siguiente.grid_remove()

        self.root.bind("<Key-1>", lambda _evento: self.responder(0))
        self.root.bind("<Key-2>", lambda _evento: self.responder(1))
        self.root.bind("<Key-3>", lambda _evento: self.responder(2))
        self.root.bind("<Key-4>", lambda _evento: self.responder(3))
        self.root.bind("<Return>", lambda _evento: self.siguiente_pregunta())

    # ------------------------------------------------------------------
    # Datos y ronda
    # ------------------------------------------------------------------
    def recargar_senales(self, inicial: bool = False) -> None:
        """Relee el JSON y comienza una ronda nueva."""

        try:
            senales = cargar_senales(self.ruta_json)
        except Exception as exc:
            if inicial:
                self.lbl_estado.config(text="No se pudieron cargar las señales")
            messagebox.showerror("Error al cargar señales", str(exc))
            return

        self.senales = senales
        disponibles = ["Todas"] + [
            categoria for categoria in CATEGORIAS
            if any(senal.categoria == categoria for senal in self.senales)
        ]
        self.cmb_categoria.config(values=disponibles)
        if self.filtro_categoria.get() not in disponibles:
            self.filtro_categoria.set("Todas")

        self.lbl_estado.config(text=f"{len(self.senales)} señales cargadas")
        self.iniciar_ronda()

    def iniciar_ronda(self) -> None:
        if not self.senales:
            return

        self.preguntas = construir_ronda(
            self.senales,
            categoria=self.filtro_categoria.get(),
            rng=self.rng,
            maximo=self.max_preguntas,
        )
        self.indice = 0
        self.aciertos = 0
        self.respondiendo = False

        if not self.preguntas:
            self.lbl_pregunta.config(text="No hay suficientes señales en esta categoría.")
            return

        self.cargar_pregunta()

    def cargar_pregunta(self) -> None:
        if not (0 <= self.indice < len(self.preguntas)):
            return

        self.respondiendo = False
        pregunta = self.preguntas[self.indice]
        senal = pregunta.senal

        self.lbl_categoria_senal.config(text=senal.categoria.upper())
        self.lbl_id_senal.config(text=f"Señal #{senal.id} · recursos/senales.json")
        self.lbl_progreso.config(
            text=f"Pregunta {self.indice + 1} de {len(self.preguntas)}"
        )
        self.barra_progreso.config(
            value=((self.indice + 1) / len(self.preguntas)) * 100
        )
        self.lbl_pregunta.config(text="¿Cuál es la definición técnica de esta señal?")
        self.lbl_resultado.config(text="")
        self.lbl_fuente.config(text="")
        self.btn_siguiente.grid_remove()
        self.btn_siguiente.config(text="Siguiente señal →", command=self.siguiente_pregunta)

        self._mostrar_imagen(senal)

        for posicion, boton in enumerate(self.botones):
            boton.config(
                text=f"{posicion + 1}.  {pregunta.opciones[posicion]}",
                bg=COLOR_OPCION,
                fg=COLOR_TEXTO,
                state="normal",
                relief="solid",
                bd=1,
                cursor="hand2",
            )

        self._actualizar_marcador()

    def _mostrar_imagen(self, senal: Senal) -> None:
        try:
            foto = tk.PhotoImage(file=str(senal.imagen))
            mayor = max(foto.width(), foto.height())
            if mayor <= 150:
                foto = foto.zoom(2)
            while max(foto.width(), foto.height()) > 270:
                foto = foto.subsample(2)
            self._foto = foto
            self.lbl_imagen.config(image=foto, text="")
        except tk.TclError:
            self._foto = None
            self.lbl_imagen.config(
                image="",
                text=f"No se pudo abrir la imagen\n{senal.imagen.name}",
            )

    # ------------------------------------------------------------------
    # Respuestas
    # ------------------------------------------------------------------
    def responder(self, indice_elegido: int) -> None:
        if self.respondiendo or not (0 <= self.indice < len(self.preguntas)):
            return
        if not (0 <= indice_elegido < len(self.botones)):
            return

        self.respondiendo = True
        pregunta = self.preguntas[self.indice]
        correcto = indice_elegido == pregunta.indice_correcto
        if correcto:
            self.aciertos += 1

        for posicion, boton in enumerate(self.botones):
            boton.config(state="disabled", cursor="arrow")
            if posicion == pregunta.indice_correcto:
                boton.config(
                    bg=COLOR_OK_BG,
                    fg=COLOR_OK,
                    disabledforeground=COLOR_OK,
                    relief="solid",
                )
            elif posicion == indice_elegido:
                boton.config(
                    bg=COLOR_MAL_BG,
                    fg=COLOR_MAL,
                    disabledforeground=COLOR_MAL,
                    relief="solid",
                )
            else:
                boton.config(bg="#f1f5f9", fg=COLOR_SUAVE)

        if correcto:
            self.lbl_resultado.config(text="✔  Correcto", fg=COLOR_OK)
        else:
            self.lbl_resultado.config(
                text="✘  Incorrecto. La respuesta correcta está marcada en verde.",
                fg=COLOR_MAL,
            )
        self.lbl_fuente.config(
            text=(
                f"Definición técnica: {pregunta.senal.significado}\n"
                f"Fuente: recursos/senales.json · señal #{pregunta.senal.id} "
                f"({pregunta.senal.categoria})"
            )
        )
        self._actualizar_marcador()

        ultimo = self.indice >= len(self.preguntas) - 1
        self.btn_siguiente.config(
            text="Ver resultado" if ultimo else "Siguiente señal →",
            command=self.siguiente_pregunta,
        )
        self.btn_siguiente.grid()

    def siguiente_pregunta(self) -> None:
        if not self.respondiendo:
            return

        if self.indice < len(self.preguntas) - 1:
            self.indice += 1
            self.cargar_pregunta()
        else:
            self.mostrar_resultado()

    def mostrar_resultado(self) -> None:
        total = len(self.preguntas)
        porcentaje = round((self.aciertos / total) * 100) if total else 0

        if porcentaje >= 85:
            mensaje = "¡Excelente! Estás listo para el examen teórico."
        elif porcentaje >= 70:
            mensaje = "Buen resultado. Repasá las señales que fallaste."
        else:
            mensaje = "Conviene repasar el banco completo antes del examen."

        self.lbl_progreso.config(text="Ronda finalizada")
        self.barra_progreso.config(value=100)
        self.lbl_pregunta.config(text="Resultado de la ronda")
        self.lbl_resultado.config(
            text=f"{self.aciertos} de {total} correctas ({porcentaje}%)\n{mensaje}",
            fg=COLOR_OK if porcentaje >= 70 else COLOR_MAL,
        )
        self.lbl_fuente.config(
            text="Podés jugar otra ronda o cambiar la categoría en la barra superior."
        )

        for boton in self.botones:
            boton.config(text="", state="disabled", bg="#f8fafc", relief="flat")

        self._actualizar_marcador()
        self.btn_siguiente.config(text="Jugar otra vez", command=self.iniciar_ronda)
        self.btn_siguiente.grid()

    def _actualizar_marcador(self) -> None:
        total = len(self.preguntas) if self.preguntas else 0
        self.lbl_marcador.config(text=f"Aciertos: {self.aciertos} / {total}")


def main() -> None:
    root = tk.Tk()
    TriviaMotoApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
