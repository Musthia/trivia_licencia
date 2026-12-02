import tkinter as tk
from tkinter import messagebox, ttk
import json
import os
import random
import math


class GestorNormativaExterna:
    """
    Carga, valida y consulta el archivo externo normativa_corrientes.json
    para construir preguntas dinámicas y verificar la validez legal de las respuestas.
    """
    def __init__(self, ruta_json="normativa_corrientes.json"):
        self.ruta_json = ruta_json
        self.metadatos = {}
        self.reglas = []
        self.cargar_recurso()

    def cargar_recurso(self):
        if not os.path.exists(self.ruta_json):
            raise FileNotFoundError(
                f"No se encontró el recurso externo '{self.ruta_json}'.\n"
                "Asegúrate de guardar el archivo JSON en la misma carpeta que este programa."
            )

        with open(self.ruta_json, "r", encoding="utf-8") as archivo:
            datos = json.load(archivo)

        self.metadatos = datos.get("metadatos", {})
        reglas_crudas = datos.get("reglas", [])

        # Validación de integridad de cada regla normativa
        self.reglas = []
        campos_obligatorios = {
            "id", "nivel", "norma", "modulo", "grafico",
            "enunciado", "respuesta_correcta", "distractores", "validacion_legal"
        }

        for r in reglas_crudas:
            if campos_obligatorios.issubset(r.keys()) and len(r["distractores"]) >= 3:
                self.reglas.append(r)

        if not self.reglas:
            raise ValueError("El archivo JSON no contiene reglas normativas válidas.")

    def obtener_modulos_disponibles(self):
        modulos = sorted(list({r["modulo"] for r in self.reglas}))
        return ["Todos los módulos"] + modulos

    def construir_pregunta(self, filtro_modulo="Todos los módulos", filtro_nivel="Todos"):
        candidatas = self.reglas

        if filtro_modulo != "Todos los módulos":
            candidatas = [r for r in candidatas if r["modulo"] == filtro_modulo]

        if filtro_nivel != "Todos":
            candidatas = [r for r in candidatas if r["nivel"] == filtro_nivel]

        if not candidatas:
            candidatas = self.reglas

        regla = random.choice(candidatas)

        # Selecciona 3 distractores al azar y mezcla con la respuesta correcta
        distractores = random.sample(regla["distractores"], 3)
        opciones = distractores + [regla["respuesta_correcta"]]
        random.shuffle(opciones)

        return {
            "id": regla["id"],
            "nivel": regla["nivel"],
            "norma": regla["norma"],
            "modulo": regla["modulo"],
            "grafico": regla["grafico"],
            "pregunta": regla["enunciado"],
            "opciones": opciones,
            "correcta": opciones.index(regla["respuesta_correcta"]),
            "respuesta_texto": regla["respuesta_correcta"],
            "validacion_legal": regla["validacion_legal"]
        }

    def validar_respuesta_contra_fuente(self, id_regla, texto_elegido):
        """
        Verifica directamente contra la base normativa cargada si el texto
        elegido coincide con la respuesta oficial registrada.
        """
        for r in self.reglas:
            if r["id"] == id_regla:
                es_valida = (texto_elegido == r["respuesta_correcta"])
                return es_valida, r["norma"], r["validacion_legal"], r["nivel"]
        return False, "Norma no encontrada", "Error de validación", "Desconocido"


class RenderizadorVectorial:
    """Dibuja señales viales e íconos normativos en el Canvas de Tkinter."""
    @staticmethod
    def dibujar(canvas, codigo):
        canvas.delete("all")
        cx, cy = 85, 85

        if not codigo.startswith("ICONO_"):
            canvas.create_rectangle(cx - 4, cy + 50, cx + 4, 168, fill="#64748b", outline="#475569")

        if codigo == "PARE":
            r = 56
            puntos = [
                coord for i in range(8)
                for coord in (cx + r * math.cos(math.radians(22.5 + i * 45)),
                              cy + r * math.sin(math.radians(22.5 + i * 45)))
            ]
            canvas.create_polygon(puntos, fill="#dc2626", outline="#ffffff", width=3)
            r_in = 50
            puntos_in = [
                coord for i in range(8)
                for coord in (cx + r_in * math.cos(math.radians(22.5 + i * 45)),
                              cy + r_in * math.sin(math.radians(22.5 + i * 45)))
            ]
            canvas.create_polygon(puntos_in, fill="#dc2626", outline="#ffffff", width=2)
            canvas.create_text(cx, cy, text="PARE", fill="white", font=("Arial", 20, "bold"))

        elif codigo == "CEDA":
            pts_ext = [cx - 60, cy - 42, cx + 60, cy - 42, cx, cy + 62]
            pts_int = [cx - 42, cy - 31, cx + 42, cy - 31, cx, cy + 40]
            canvas.create_polygon(pts_ext, fill="#dc2626", outline="#991b1b", width=2)
            canvas.create_polygon(pts_int, fill="#ffffff", outline="#ffffff")
            canvas.create_text(cx, cy - 12, text="CEDA EL\nPASO", fill="#1e293b", font=("Arial", 9, "bold"), justify="center")

        elif codigo == "ESCUELA":
            pts = [cx, cy - 58, cx + 58, cy, cx, cy + 58, cx - 58, cy]
            canvas.create_polygon(pts, fill="#facc15", outline="#0f172a", width=3)
            canvas.create_oval(cx - 18, cy - 26, cx - 6, cy - 14, fill="#0f172a", outline="")
            canvas.create_line(cx - 12, cy - 14, cx - 12, cy + 12, width=5, fill="#0f172a")
            canvas.create_line(cx - 12, cy + 10, cx - 20, cy + 28, width=4, fill="#0f172a")
            canvas.create_line(cx - 12, cy + 10, cx - 4, cy + 28, width=4, fill="#0f172a")
            canvas.create_oval(cx + 6, cy - 18, cx + 16, cy - 8, fill="#0f172a", outline="")
            canvas.create_line(cx + 11, cy - 8, cx + 11, cy + 14, width=4, fill="#0f172a")
            canvas.create_line(cx + 11, cy + 12, cx + 4, cy + 28, width=3, fill="#0f172a")
            canvas.create_line(cx + 11, cy + 12, cx + 18, cy + 28, width=3, fill="#0f172a")

        else:
            canvas.create_oval(cx - 58, cy - 58, cx + 58, cy + 58, fill="#e0f2fe", outline="#0284c7", width=3)
            if codigo == "ICONO_VELOCIDAD":
                canvas.create_arc(cx - 38, cy - 30, cx + 38, cy + 45, start=0, extent=180, style="arc", width=7, outline="#0369a1")
                canvas.create_line(cx, cy + 10, cx + 25, cy - 15, width=4, fill="#dc2626")
                canvas.create_oval(cx - 5, cy + 5, cx + 5, cy + 15, fill="#0f172a")
                canvas.create_text(cx, cy + 32, text="KM/H", fill="#0369a1", font=("Arial", 10, "bold"))
            elif codigo == "ICONO_ALCOHOL":
                canvas.create_oval(cx - 35, cy - 35, cx + 35, cy + 35, fill="white", outline="#dc2626", width=5)
                canvas.create_text(cx, cy, text="0.0", fill="#0f172a", font=("Arial", 20, "bold"))
                canvas.create_line(cx - 24, cy - 24, cx + 24, cy + 24, width=4, fill="#dc2626")
            elif codigo == "ICONO_CASCO":
                canvas.create_arc(cx - 34, cy - 30, cx + 34, cy + 34, start=0, extent=200, fill="#0284c7", outline="#0f172a", width=2)
                canvas.create_polygon([cx + 5, cy - 10, cx + 34, cy - 5, cx + 30, cy + 12, cx + 5, cy + 8], fill="#38bdf8", outline="#0f172a")
            elif codigo == "ICONO_LICENCIA":
                canvas.create_rectangle(cx - 38, cy - 24, cx + 38, cy + 24, fill="white", outline="#0284c7", width=2)
                canvas.create_rectangle(cx - 30, cy - 14, cx - 10, cy + 10, fill="#93c5fd", outline="")
                canvas.create_line(cx - 2, cy - 10, cx + 28, cy - 10, width=3, fill="#64748b")
                canvas.create_line(cx - 2, cy, cx + 22, cy, width=3, fill="#64748b")
                canvas.create_text(cx + 12, cy + 13, text="A 1.2", fill="#0284c7", font=("Arial", 9, "bold"))
            else:
                canvas.create_rectangle(cx - 12, cy - 42, cx + 12, cy + 42, fill="#475569", outline="")
                canvas.create_rectangle(cx - 42, cy - 12, cx + 42, cy + 12, fill="#475569", outline="")
                canvas.create_line(cx, cy - 38, cx, cy + 38, fill="white", dash=(4, 4))
                canvas.create_line(cx - 38, cy, cx + 38, cy, fill="white", dash=(4, 4))


class TriviaApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Simulador Normativo Licencia Moto A 1.2 - Corrientes")
        self.root.geometry("780x620")
        self.root.configure(bg="#f4f6f9")
        self.root.resizable(False, False)

        try:
            self.gestor = GestorNormativaExterna("normativa_corrientes.json")
        except Exception as err:
            messagebox.showerror("Error de Recurso Normativo", str(err))
            self.root.destroy()
            return

        self.puntaje = 0
        self.respondidas = 0
        self.pregunta_actual = None

        self.crear_widgets()
        self.cargar_siguiente_pregunta()

    def crear_widgets(self):
        # Barra superior
        frame_top = tk.Frame(self.root, bg="#0f172a", pady=14, padx=20)
        frame_top.pack(fill="x")

        self.lbl_categoria = tk.Label(
            frame_top, text="Módulo: ---", font=("Segoe UI", 11, "bold"),
            fg="#38bdf8", bg="#0f172a"
        )
        self.lbl_categoria.pack(side="left")

        self.lbl_puntaje = tk.Label(
            frame_top, text="Puntaje: 0 / 0 (0%)", font=("Segoe UI", 11, "bold"),
            fg="white", bg="#0f172a"
        )
        self.lbl_puntaje.pack(side="right")

        # Barra de filtros (Módulo, Jurisdicción y Recarga)
        frame_filtro = tk.Frame(self.root, bg="#e2e8f0", pady=8, padx=20)
        frame_filtro.pack(fill="x")

        tk.Label(frame_filtro, text="Tema:", font=("Segoe UI", 9, "bold"), bg="#e2e8f0", fg="#334155").pack(side="left")
        self.combo_modulo = ttk.Combobox(
            frame_filtro, state="readonly", width=22, font=("Segoe UI", 9),
            values=self.gestor.obtener_modulos_disponibles()
        )
        self.combo_modulo.current(0)
self.combo_modulo.pack(side="left", padx=(5, 15))
self.combo_modulo.bind("<>", lambda e: self.cargar_siguiente_pregunta())
tk.Label(frame_filtro, text="Jurisdicción:", font=("Segoe UI", 9, "bold"), bg="#e2e8f0", fg="#334155").pack(side="left")
self.combo_nivel = ttk.Combobox(
frame_filtro, state="readonly", width=14, font=("Segoe UI", 9),
values=["Todos", "Nacional", "Provincial", "Municipal"]
)
self.combo_nivel.current(0)
self.combo_nivel.pack(side="left", padx=(5, 15))
self.combo_nivel.bind("<>", lambda e: self.cargar_siguiente_pregunta())
btn_recargar = tk.Button(
frame_filtro, text="↻ Recargar JSON", font=("Segoe UI", 8, "bold"),
bg="#475569", fg="white", relief="flat", padx=10, pady=3, cursor="hand2",
command=self.recargar_normativa
)
btn_recargar.pack(side="right")
# Contenedor central
frame_central = tk.Frame(self.root, bg="#f4f6f9", padx=25, pady=18)
frame_central.pack(fill="both", expand=True)
# Panel izquierdo: Gráfico + Etiqueta de Jurisdicción
frame_izq = tk.Frame(frame_central, bg="#f4f6f9")
frame_izq.pack(side="left", anchor="n", padx=(0, 20))
frame_canvas = tk.Frame(frame_izq, bg="white", bd=1, relief="solid", padx=5, pady=5)
frame_canvas.pack()
self.canvas_grafico = tk.Canvas(frame_canvas, width=170, height=170, bg="white", highlightthickness=0)
self.canvas_grafico.pack()
self.lbl_jurisdiccion = tk.Label(
frame_izq, text="Norma: ---", font=("Segoe UI", 8, "bold"),
bg="#dbeafe", fg="#1e40af", pady=4, padx=6, wraplength=175
)
self.lbl_jurisdiccion.pack(fill="x", pady=(8, 0))
# Panel derecho: Pregunta, Opciones y Validación
frame_der = tk.Frame(frame_central, bg="#f4f6f9")
frame_der.pack(side="left", fill="both", expand=True)
self.lbl_pregunta = tk.Label(
frame_der, text="", font=("Segoe UI", 12, "bold"),
fg="#1e293b", bg="#f4f6f9", wraplength=520, justify="left"
)
self.lbl_pregunta.pack(anchor="w", pady=(0, 14))
self.botones_opciones = []
for i in range(4):
btn = tk.Button(
frame_der, text="", font=("Segoe UI", 10),
bg="white", fg="#1e293b", activebackground="#e2e8f0",
relief="solid", bd=1, anchor="w", padx=12, pady=9,
wraplength=490, justify="left", cursor="hand2",
command=lambda idx=i: self.verificar_respuesta(idx)
)
btn.pack(fill="x", pady=4)
self.botones_opciones.append(btn)
self.lbl_feedback = tk.Label(
frame_der, text="", font=("Segoe UI", 9, "bold"),
fg="#334155", bg="#f4f6f9", wraplength=520, justify="left"
)
self.lbl_feedback.pack(anchor="w", pady=(12, 0))
# Barra inferior
frame_bottom = tk.Frame(self.root, bg="#f4f6f9", padx=25, pady=15)
frame_bottom.pack(fill="x", side="bottom")
self.btn_terminar = tk.Button(
frame_bottom, text="Finalizar práctica", font=("Segoe UI", 10, "bold"),
bg="#dc2626", fg="white", activebackground="#b91c1c", activeforeground="white",
relief="flat", padx=15, pady=8, cursor="hand2",
command=self.terminar_trivia
)
self.btn_terminar.pack(side="left")
self.btn_siguiente = tk.Button(
frame_bottom, text="Siguiente consulta normativa ➔", font=("Segoe UI", 10, "bold"),
bg="#0284c7", fg="white", activebackground="#0369a1", activeforeground="white",
relief="flat", padx=15, pady=8, cursor="hand2", state="disabled",
command=self.cargar_siguiente_pregunta
)
self.btn_siguiente.pack(side="right")
def recargar_normativa(self):
try:
self.gestor.cargar_recurso()
self.combo_modulo.config(values=self.gestor.obtener_modulos_disponibles())
messagebox.showinfo(
"Recurso Actualizado",
f"Se recargaron {len(self.gestor.reglas)} reglas normativas verificadas desde el archivo JSON."
)
self.cargar_siguiente_pregunta()
except Exception as err:
messagebox.showerror("Error al recargar JSON", str(err))
def cargar_siguiente_pregunta(self):
modulo = self.combo_modulo.get()
nivel = self.combo_nivel.get()
self.pregunta_actual = self.gestor.construir_pregunta(filtro_modulo=modulo, filtro_nivel=nivel)
RenderizadorVectorial.dibujar(self.canvas_grafico, self.pregunta_actual["grafico"])
self.lbl_categoria.config(text=f"Módulo: {self.pregunta_actual['modulo']} [{self.pregunta_actual['nivel']}]")
self.lbl_jurisdiccion.config(text=f"Fuente: {self.pregunta_actual['norma']}")
self.lbl_pregunta.config(text=self.pregunta_actual["pregunta"])
self.lbl_feedback.config(text="")
self.btn_siguiente.config(state="disabled")
for i, btn in enumerate(self.botones_opciones):
btn.config(
text=f"{i + 1}. {self.pregunta_actual['opciones'][i]}",
bg="white", fg="#1e293b", state="normal"
)
def verificar_respuesta(self, indice_elegido):
self.respondidas += 1
texto_elegido = self.pregunta_actual["opciones"][indice_elegido]
indice_correcto = self.pregunta_actual["correcta"]
# Validación directa contra el archivo JSON externo
es_correcta, norma, validacion, nivel = self.gestor.validar_respuesta_contra_fuente(
self.pregunta_actual["id"], texto_elegido
)
for btn in self.botones_opciones:
btn.config(state="disabled")
if es_correcta:
self.puntaje += 1
self.botones_opciones[indice_elegido].config(bg="#bbf7d0", fg="#14532d")
estado = f"✅ VALIDADO ({nivel} - {norma}):"
color = "#15803d"
else:
self.botones_opciones[indice_elegido].config(bg="#fecaca", fg="#7f1d1d")
self.botones_opciones[indice_correcto].config(bg="#bbf7d0", fg="#14532d")
estado = f"❌ INCORRECTO ({nivel} - {norma}):"
color = "#b91c1c"
pct = (self.puntaje / self.respondidas) * 100
self.lbl_puntaje.config(text=f"Puntaje: {self.puntaje} / {self.respondidas} ({pct:.0f}%)")
self.lbl_feedback.config(text=f"{estado} {validacion}", fg=color)
self.btn_siguiente.config(state="normal")
def terminar_trivia(self):
if self.respondidas == 0:
mensaje = "Aún no respondiste ninguna pregunta.\n¿Deseas salir del simulador?"
else:
porcentaje = (self.puntaje / self.respondidas) * 100
aprobado = "APROBADO (Superas el 80% exigido en Corrientes)" if porcentaje >= 80 else "DESAPROBADO (Necesitas al menos 80%)"
mensaje = (
f"Resultado Final - Licencia Moto A 1.2 (Corrientes)\n"
f"--------------------------------------------------\n"
f"Reglas consultadas: {self.respondidas}\n"
f"Respuestas validadas: {self.puntaje}\n"
f"Efectividad: {porcentaje:.1f}%\n"
f"Estado estimado: {aprobado}\n\n"
f"¿Deseas cerrar la aplicación?"
)
if messagebox.askyesno("Resumen de Validación Normativa", mensaje):
self.root.destroy()
if name == "main":
ventana = tk.Tk()
app = TriviaApp(ventana)
ventana.mainloop()
