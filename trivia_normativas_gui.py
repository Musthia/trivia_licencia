# -*- coding: utf-8 -*-
"""
trivia_normativas_gui.py
========================

Interfaz gráfica (tkinter) de TRIVIA de opción múltiple sobre NORMATIVAS
DE TRÁNSITO, siguiendo la arquitectura desacoplada de las guías del proyecto
(``guia_trivia_*.py.txt``):

  * Todas las preguntas se generan a partir de datos REALES extraídos de
    los documentos PDF / Word de la carpeta ``recursos`` (Ley 24.449,
    Ley 27.714, Ley Prov. 5.037, Ord. 3.202, Ord. 7.376, Ord. 7.383,
    Anexo L...).
  * NO hay respuestas inventadas: la corrección se re-verifica al responder
    contra el texto original (``validar_respuesta_contra_fuente``).
  * Cada respuesta muestra el FUNDAMENTO: norma, artículo y cita textual.
  * Filtro por jurisdicción (Nacional / Provincial / Municipal) y por norma.
  * Botón **Recargar normativas**: re-lee ``recursos`` en caliente.
  * Generación dinámica en cada ronda (mezcla de opciones y orden).
  * Las preguntas del Anexo L muestran la imagen de la señal en la ventana
    principal, tomada de los PDF de ``recursos/señales_pdf``.
  * Botón **Trivia de señales**: abre el módulo visual ``trivia_moto.py``
    con las 139 señales y definiciones extraídas de esos PDF.

Ejecutar:  python trivia_normativas_gui.py
"""

from __future__ import annotations

import random
import sys
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk

import normativa_ingesta as ni
import trivia_moto

BASE_DIR = Path(__file__).resolve().parent
CARPETA_RECURSOS = BASE_DIR / "recursos"
CORPUS_JSON = BASE_DIR / "normativa_corpus.json"
BANCO_JSON = BASE_DIR / "banco_preguntas.json"

COLOR_FONDO = "#f4f6f9"
COLOR_HEADER = "#1e3a8a"
COLOR_TEXTO = "#1f2937"
COLOR_OK = "#166534"
COLOR_OK_BG = "#dcfce7"
COLOR_MAL = "#b91c1c"
COLOR_MAL_BG = "#fee2e2"




class TriviaNormativasApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Trivia de Normativas de Tránsito — preguntas verificadas contra la fuente")
        self.root.geometry("940x760")
        self.root.minsize(820, 680)
        self.root.configure(bg=COLOR_FONDO)

        # ---- estado ----
        self.docs: list = []
        self.banco: list = []
        self.todas_preguntas: list = []
        self.mazo: list = []
        self.pregunta_actual = None
        self.puntaje = 0
        self.respondidas = 0
        self.respondiendo = False
        self.rng = random.Random()

        self.filtro_jurisdiccion = tk.StringVar(value="Todas")
        self.filtro_norma = tk.StringVar(value="Todas las normativas")

        # banco visual de señales (PDF oficiales + definiciones extraídas)
        self.senales_imagenes: list = []
        self._foto_pregunta: tk.PhotoImage | None = None
        try:
            self.senales_imagenes = trivia_moto.cargar_senales()
        except Exception:  # noqa: BLE001
            self.senales_imagenes = []

        # ventana independiente del módulo visual de señales
        self.ventana_senales: tk.Toplevel | None = None
        self.app_senales: trivia_moto.TriviaMotoApp | None = None

        self.crear_widgets()
        self.recargar_normativas(inicial=True)

    # ------------------------------------------------------------------
    # UI
    # ------------------------------------------------------------------
    def crear_widgets(self):
        header = tk.Frame(self.root, bg=COLOR_HEADER, pady=10, padx=18)
        header.pack(fill="x")

        tk.Label(
            header, text="⚖  Trivia de Normativas de Tránsito",
            font=("Segoe UI", 14, "bold"), fg="white", bg=COLOR_HEADER,
        ).pack(side="left")

        self.lbl_puntaje = tk.Label(
            header, text="Puntaje: 0 / 0", font=("Segoe UI", 11, "bold"),
            fg="#bfdbfe", bg=COLOR_HEADER,
        )
        self.lbl_puntaje.pack(side="right")

        self.btn_senales = tk.Button(
            header, text="🛵 Trivia de señales", font=("Segoe UI", 9, "bold"),
            bg="#0f766e", fg="white", activebackground="#115e59",
            activeforeground="white", relief="flat", padx=12, pady=4,
            cursor="hand2", command=self.abrir_trivia_senales,
        )
        self.btn_senales.pack(side="right", padx=(0, 14))

        # barra de filtros
        barra = tk.Frame(self.root, bg=COLOR_FONDO, padx=18, pady=8)
        barra.pack(fill="x")

        tk.Label(barra, text="Jurisdicción:", bg=COLOR_FONDO, fg=COLOR_TEXTO,
                 font=("Segoe UI", 10)).pack(side="left")
        self.cmb_jurisdiccion = ttk.Combobox(
            barra, textvariable=self.filtro_jurisdiccion, state="readonly", width=14,
            values=["Todas", "Nacional", "Provincial", "Municipal"],
        )
        self.cmb_jurisdiccion.pack(side="left", padx=(4, 14))
        self.cmb_jurisdiccion.bind("<<ComboboxSelected>>", lambda e: self.nueva_ronda())

        tk.Label(barra, text="Norma:", bg=COLOR_FONDO, fg=COLOR_TEXTO,
                 font=("Segoe UI", 10)).pack(side="left")
        self.cmb_norma = ttk.Combobox(
            barra, textvariable=self.filtro_norma, state="readonly", width=48,
            values=["Todas las normativas"],
        )
        self.cmb_norma.pack(side="left", padx=(4, 14))
        self.cmb_norma.bind("<<ComboboxSelected>>", lambda e: self.nueva_ronda())

        self.btn_recargar = tk.Button(
            barra, text="⟳ Recargar normativas", font=("Segoe UI", 9, "bold"),
            bg="#e5e7eb", fg=COLOR_TEXTO, relief="flat", padx=10, pady=4,
            cursor="hand2", command=lambda: self.recargar_normativas(inicial=False),
        )
        self.btn_recargar.pack(side="left")

        # info de origen de la pregunta
        self.lbl_origen = tk.Label(
            self.root, text="", font=("Segoe UI", 9), fg="#6b7280",
            bg=COLOR_FONDO, anchor="w", padx=18,
        )
        self.lbl_origen.pack(fill="x")

        # pregunta
        frame_main = tk.Frame(self.root, bg=COLOR_FONDO, padx=24, pady=10)
        frame_main.pack(fill="both", expand=True)

        frame_top = tk.Frame(frame_main, bg=COLOR_FONDO)
        frame_top.pack(fill="x")

        self.marco_imagen = tk.Frame(
            frame_top, bg="white", width=140, height=140,
            highlightbackground="#cbd5e1", highlightthickness=1,
        )
        self.marco_imagen.pack(side="left", padx=(0, 14), pady=(0, 8))
        self.marco_imagen.pack_propagate(False)

        self.lbl_imagen_pregunta = tk.Label(
            self.marco_imagen, text="Sin imagen", font=("Segoe UI", 9),
            fg="#94a3b8", bg="white", wraplength=130, justify="center",
        )
        self.lbl_imagen_pregunta.pack(expand=True)

        frame_texto = tk.Frame(frame_top, bg=COLOR_FONDO)
        frame_texto.pack(side="left", fill="x", expand=True)

        self.lbl_tipo = tk.Label(
            frame_texto, text="", font=("Segoe UI", 9, "bold"),
            fg=COLOR_HEADER, bg=COLOR_FONDO, anchor="w",
        )
        self.lbl_tipo.pack(anchor="w")

        self.lbl_pregunta = tk.Label(
            frame_texto, text="", font=("Segoe UI", 12, "bold"), fg=COLOR_TEXTO,
            bg=COLOR_FONDO, wraplength=640, justify="left", anchor="w",
        )
        self.lbl_pregunta.pack(anchor="w", pady=(4, 12))

        self.botones_opciones = []
        for i in range(4):
            btn = tk.Button(
                frame_main, text="", font=("Segoe UI", 11), bg="white", fg=COLOR_TEXTO,
                activebackground="#e5e7eb", relief="solid", bd=1, anchor="w",
                padx=14, pady=9, wraplength=780, justify="left", cursor="hand2",
                command=lambda idx=i: self.verificar_respuesta(idx),
            )
            btn.pack(fill="x", pady=4)
            self.botones_opciones.append(btn)

        # feedback / fundamento
        self.txt_feedback = tk.Text(
            frame_main, height=6, font=("Segoe UI", 10), bg=COLOR_FONDO, fg=COLOR_TEXTO,
            relief="flat", wrap="word", state="disabled", padx=2, pady=4,
        )
        self.txt_feedback.pack(fill="x", pady=(10, 0))
        self.txt_feedback.tag_config("ok", foreground=COLOR_OK)
        self.txt_feedback.tag_config("mal", foreground=COLOR_MAL)
        self.txt_feedback.tag_config("cita", foreground="#374151")

        # pie
        pie = tk.Frame(self.root, bg=COLOR_FONDO, padx=24, pady=10)
        pie.pack(fill="x", side="bottom")

        self.btn_terminar = tk.Button(
            pie, text="Terminar y ver resumen", font=("Segoe UI", 10, "bold"),
            bg=COLOR_MAL, fg="white", activebackground="#991b1b",
            activeforeground="white", relief="flat", padx=14, pady=8,
            cursor="hand2", command=self.terminar_trivia,
        )
        self.btn_terminar.pack(side="left")

        self.btn_siguiente = tk.Button(
            pie, text="Siguiente pregunta →", font=("Segoe UI", 10, "bold"),
            bg=COLOR_HEADER, fg="white", activebackground="#1e40af",
            activeforeground="white", relief="flat", padx=14, pady=8,
            cursor="hand2", state="disabled", command=self.siguiente_pregunta,
        )
        self.btn_siguiente.pack(side="right")

    # ------------------------------------------------------------------
    # Módulo visual de señales
    # ------------------------------------------------------------------
    def abrir_trivia_senales(self):
        """Abre (o recupera) la trivia visual de señales en una ventana propia."""

        if self.ventana_senales is not None:
            try:
                if self.ventana_senales.winfo_exists():
                    self.ventana_senales.deiconify()
                    self.ventana_senales.lift()
                    self.ventana_senales.focus_force()
                    return
            except tk.TclError:
                pass
            self.ventana_senales = None
            self.app_senales = None

        ventana = tk.Toplevel(self.root)
        ventana.withdraw()
        try:
            app = trivia_moto.TriviaMotoApp(ventana)
        except Exception as e:  # noqa: BLE001
            ventana.destroy()
            messagebox.showerror(
                "Trivia de señales",
                f"No se pudo abrir la trivia visual de señales:\n{e}",
            )
            return

        self.ventana_senales = ventana
        self.app_senales = app
        ventana.protocol("WM_DELETE_WINDOW", self.cerrar_trivia_senales)
        ventana.deiconify()
        ventana.lift()
        ventana.focus_force()

    def cerrar_trivia_senales(self):
        if self.ventana_senales is not None:
            try:
                self.ventana_senales.destroy()
            except tk.TclError:
                pass
        self.ventana_senales = None
        self.app_senales = None

    # ------------------------------------------------------------------
    # Carga de normativas + generación
    # ------------------------------------------------------------------
    def recargar_normativas(self, inicial: bool = False):
        self.btn_recargar.config(state="disabled")
        self.root.update_idletasks()
        try:
            self.docs = ni.cargar_normativas_o_corpus(CARPETA_RECURSOS, CORPUS_JSON)
            self.banco = ni.cargar_banco(BANCO_JSON)
        except Exception as e:  # noqa: BLE001
            self.docs = []
            self.banco = []
            messagebox.showerror("Error de ingesta",
                                 f"No se pudieron leer las normativas:\n{e}")
        finally:
            self.btn_recargar.config(state="normal")

        if not self.docs:
            messagebox.showwarning(
                "Sin normativas",
                "No se encontraron PDF/DOCX en 'recursos' ni corpus JSON.\n"
                "Coloca documentos en la carpeta 'recursos' y pulsa 'Recargar normativas'.",
            )
        elif not self.banco:
            messagebox.showwarning(
                "Sin banco de preguntas",
                "No se encontró 'banco_preguntas.json' o está vacío.",
            )

        nombres = ["Todas las normativas"] + sorted(d.nombre for d in self.docs)
        self.cmb_norma.config(values=nombres)
        if self.filtro_norma.get() not in nombres:
            self.filtro_norma.set("Todas las normativas")

        self.regenerar_banco()
        self.nueva_ronda()

    def _docs_filtrados(self) -> list:
        docs = self.docs
        jur = self.filtro_jurisdiccion.get()
        if jur and jur != "Todas":
            docs = [d for d in docs if d.jurisdiccion == jur]
        norma = self.filtro_norma.get()
        if norma and norma != "Todas las normativas":
            docs = [d for d in docs if d.nombre == norma]
        return docs

    def regenerar_banco(self):
        docs = self._docs_filtrados()
        self.todas_preguntas = ni.generar_preguntas(
            docs, self.banco, seed=self.rng.randrange(10**9))
        self.mazo = []

    def nueva_ronda(self):
        self.regenerar_banco()
        self.puntaje = 0
        self.respondidas = 0
        self._actualizar_puntaje()
        self.siguiente_pregunta()

    def siguiente_pregunta(self):
        self.respondiendo = False
        if not self.mazo:
            self.mazo = list(self.todas_preguntas)
            self.rng.shuffle(self.mazo)
        if not self.mazo:
            self.lbl_tipo.config(text="")
            self.lbl_pregunta.config(
                text="No hay preguntas verificables con los filtros actuales.\n"
                     "Cambia de norma/jurisdicción o pulsa 'Recargar normativas'.")
            self.lbl_origen.config(text="")
            self._limpiar_imagen_pregunta()
            for b in self.botones_opciones:
                b.config(text="", state="disabled", bg="white")
            self.btn_siguiente.config(state="disabled")
            self._set_feedback("")
            return

        self.pregunta_actual = self.mazo.pop()
        p = self.pregunta_actual
        self.lbl_pregunta.config(text=p.enunciado)
        art = f" · {p.articulo}" if p.articulo else ""
        jur = f" · {p.jurisdiccion}" if p.jurisdiccion else ""
        self.lbl_origen.config(text=f"Fuente: {p.documento}{art}{jur}")

        senal = self._mostrar_imagen_pregunta(p)
        if senal is not None:
            etiqueta = senal.codigo or f"#{senal.id}"
            self.lbl_tipo.config(
                text=f"Tema: {p.categoria} · imagen: señal {etiqueta}"
            )
            self.lbl_origen.config(
                text=self.lbl_origen.cget("text")
                + " · Imagen: recursos/señales_pdf"
            )
        else:
            self.lbl_tipo.config(text=f"Tema: {p.categoria}")

        self._set_feedback("")
        self.btn_siguiente.config(state="disabled")

        for i, btn in enumerate(self.botones_opciones):
            btn.config(text=f"{i + 1}. {p.opciones[i]}", bg="white",
                       fg=COLOR_TEXTO, state="normal")

    # ------------------------------------------------------------------
    # Respuesta — corrección REAL contra la fuente
    # ------------------------------------------------------------------
    def verificar_respuesta(self, indice_elegido: int):
        if self.respondiendo or self.pregunta_actual is None:
            return
        self.respondiendo = True
        p = self.pregunta_actual

        resultado = ni.validar_respuesta_contra_fuente(p, indice_elegido, self.docs)
        correcta = resultado["correcta"]

        self.respondidas += 1
        if correcta:
            self.puntaje += 1
        self._actualizar_puntaje()

        # pintar botones (la opción correcta se toma de la verificación, no del flag)
        respaldadas = resultado.get("opciones_respaldadas") or []
        indice_ok = respaldadas[0] if len(respaldadas) == 1 else p.correcta
        for i, btn in enumerate(self.botones_opciones):
            btn.config(state="disabled")
            if i == indice_elegido:
                btn.config(bg=COLOR_OK_BG if correcta else COLOR_MAL_BG,
                           fg=COLOR_OK if correcta else COLOR_MAL)
            if not correcta and i == indice_ok:
                btn.config(bg=COLOR_OK_BG, fg=COLOR_OK)

        # feedback con fundamento verificable
        if correcta:
            encabezado = "✔ CORRECTA."
            tag = "ok"
        else:
            encabezado = "✘ INCORRECTA."
            tag = "mal"
        correcta_txt = resultado["correcta_valor"] or p.opciones[p.correcta]
        ver = "✔ opción respaldada por la cita textual de la norma" \
            if resultado["verificacion_textual"] else "⚠ no se pudo verificar textualmente"
        art = f" · {resultado['articulo']}" if resultado["articulo"] else ""
        fundamento = (
            f"Respuesta correcta: {correcta_txt}\n"
            f"Fuente: {resultado['documento']}{art}\n"
            f"Cita textual: «{resultado['fundamento']}»\n"
            f"{ver} · {resultado['detalle']}"
        )
        self._set_feedback(encabezado + "\n" + fundamento, tag_head=tag)
        self.btn_siguiente.config(state="normal")

    def _set_feedback(self, texto: str, tag_head: str | None = None):
        self.txt_feedback.config(state="normal")
        self.txt_feedback.delete("1.0", "end")
        if texto:
            if tag_head and "\n" in texto:
                cabeza, resto = texto.split("\n", 1)
                self.txt_feedback.insert("end", cabeza + "\n", tag_head)
                self.txt_feedback.insert("end", resto, "cita")
            else:
                self.txt_feedback.insert("end", texto, tag_head or "cita")
        self.txt_feedback.config(state="disabled")

    def _actualizar_puntaje(self):
        self.lbl_puntaje.config(text=f"Puntaje: {self.puntaje} / {self.respondidas}")

    # ------------------------------------------------------------------
    # Imagen de la pregunta (señales del Anexo L)
    # ------------------------------------------------------------------
    def _limpiar_imagen_pregunta(self):
        self._foto_pregunta = None
        self.lbl_imagen_pregunta.config(
            image="", text="Sin imagen", fg="#94a3b8"
        )

    def _mostrar_imagen_pregunta(self, pregunta):
        """Muestra la señal PDF asociada a una pregunta del Anexo L."""

        if not self.senales_imagenes:
            self._limpiar_imagen_pregunta()
            return None

        if getattr(pregunta, "categoria", "") != "Señales viales":
            self._limpiar_imagen_pregunta()
            return None

        texto = (
            f"{getattr(pregunta, 'enunciado', '')}\n"
            f"{getattr(pregunta, 'cita', '')}"
        )
        senal = trivia_moto.buscar_senal_por_texto(
            texto, self.senales_imagenes
        )
        if senal is None:
            self._limpiar_imagen_pregunta()
            return None

        try:
            foto = trivia_moto.imagen_tk(
                senal, max_size=130, distorsionar=True
            )
            self._foto_pregunta = foto
            self.lbl_imagen_pregunta.config(
                image=foto, text="", fg=COLOR_TEXTO
            )
            return senal
        except Exception:  # noqa: BLE001
            self._limpiar_imagen_pregunta()
            return None

    # ------------------------------------------------------------------
    def terminar_trivia(self):
        total = self.respondidas
        if total == 0:
            messagebox.showinfo("Resumen", "Todavía no respondiste ninguna pregunta.")
            return
        pct = 100.0 * self.puntaje / total
        messagebox.showinfo(
            "Resumen de la trivia",
            f"Respondidas: {total}\nCorrectas: {self.puntaje}\n"
            f"Efectividad: {pct:.1f}%\n\n"
            "Cada respuesta se verificó contra el texto original de la normativa.",
        )
        self.nueva_ronda()


def main():
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except Exception:
            pass
    root = tk.Tk()
    app = TriviaNormativasApp(root)  # noqa: F841
    root.mainloop()


if __name__ == "__main__":
    main()
