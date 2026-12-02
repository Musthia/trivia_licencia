import tkinter as tk
from tkinter import messagebox, ttk
import random
import math


class GeneradorNormativaCorrientes:
    """
    Motor dinámico que construye preguntas en tiempo real y entrega
    el código vectorial necesario para renderizar cada señal vial.
    """
    def __init__(self):
        self.velocidades = [
            {"via": "calles urbanas", "max": 40, "art": "Art. 51 inc. a) Ley 24.449"},
            {"via": "avenidas urbanas", "max": 60, "art": "Art. 51 inc. a) Ley 24.449"},
            {"via": "encrucijadas urbanas sin semáforos", "max": 30, "art": "Art. 51 inc. e) Ley 24.449"},
            {"via": "zonas escolares en horario de entrada/salida", "max": 20, "art": "Art. 51 inc. e) Ley 24.449"},
            {"via": "rutas nacionales (como RN 12 o RN 14) para motos", "max": 110, "art": "Art. 51 inc. b) Ley 24.449"},
            {"via": "autopistas para motocicletas", "max": 130, "art": "Art. 51 inc. c) Ley 24.449"}
        ]

        self.alcoholemia = [
            {"contexto": "motocicletas en ejido urbano de Corrientes Capital", "limite": "0,2 g/l", "art": "Ordenanza Municipal / Art. 48 Ley 24.449"},
            {"contexto": "conductores principiantes (primeros 6 meses)", "limite": "0,0 g/l (Alcohol Cero)", "art": "Art. 13 y 48 Ley 24.449"},
            {"contexto": "motocicletas en Rutas Nacionales (RN 12 / RN 14)", "limite": "0,0 g/l (Alcohol Cero)", "art": "Ley Nacional N° 27.714"}
        ]

        self.clases_motos = [
            {"subclase": "A 1.1", "desc": "ciclomotores de hasta 50 cc", "edad": 16, "art": "Disp. ANSV 20/19 y Art. 11 Ley 24.449"},
            {"subclase": "A 1.2", "desc": "motocicletas de hasta 150 cc (o 11 kW)", "edad": 17, "art": "Disp. ANSV 20/19 y Art. 11 Ley 24.449"},
            {"subclase": "A 1.3", "desc": "motocicletas de más de 150 cc y hasta 300 cc", "edad": 18, "art": "Disp. ANSV 20/19 (requiere 2 años en A 1.2 o +21 años)"}
        ]

        self.requisitos_moto = [
            {"item": "el casco reglamentario", "regla": "es obligatorio y debe estar homologado y debidamente abrochado tanto para el conductor como para el acompañante", "art": "Art. 40 inc. j) Ley 24.449"},
            {"item": "los espejos retrovisores", "regla": "deben ser dos (uno de cada lado) y estar fijos en condiciones de uso", "art": "Art. 30 y 40 Ley 24.449"},
            {"item": "la luz baja delantera", "regla": "debe permanecer encendida las 24 horas en rutas y vías multicarril, sin importar la luz natural", "art": "Art. 47 inc. a) Ley 24.449"},
            {"item": "la placa de dominio (patente)", "regla": "debe estar colocada en el lugar reglamentario, limpia, legible y sin aditamentos", "art": "Art. 40 inc. d) Ley 24.449"}
        ]

        self.senales_viales = [
            {
                "codigo": "PARE",
                "nombre": "PARE (R.27)",
                "tipo": "Reglamentaria (de prioridad)",
                "forma_color": "octogonal de fondo rojo con letras y borde blanco",
                "accion": "detener por completo la marcha de la moto antes de la línea de detención, aunque no vengan vehículos",
                "art": "Anexo L Decreto 779/95 - Señales Reglamentarias"
            },
            {
                "codigo": "CEDA",
                "nombre": "CEDA EL PASO (R.28)",
                "tipo": "Reglamentaria (de prioridad)",
                "forma_color": "triangular equilátera con vértice hacia abajo, fondo blanco y borde rojo",
                "accion": "disminuir la velocidad y ceder el paso a los vehículos que circulan por la vía transversal, deteniéndose si es necesario",
                "art": "Anexo L Decreto 779/95 - Señales Reglamentarias"
            },
            {
                "codigo": "CONTRAMANO",
                "nombre": "CONTRAMANO (R.2)",
                "tipo": "Reglamentaria (de prohibición)",
                "forma_color": "circular de fondo rojo con una franja horizontal blanca en el centro",
                "accion": "no ingresar bajo ningún concepto, ya que indica circulación en sentido contrario",
                "art": "Anexo L Decreto 779/95 - Señales Reglamentarias"
            },
            {
                "codigo": "NO_ADELANTAR",
                "nombre": "PROHIBIDO ADELANTAR (R.17)",
                "tipo": "Reglamentaria (de prohibición)",
                "forma_color": "circular de fondo blanco, borde rojo y dos vehículos paralelos (uno rojo y otro negro)",
                "accion": "mantenerse en su carril sin sobrepasar a otros vehículos hasta que finalice la restricción",
                "art": "Anexo L Decreto 779/95 - Señales Reglamentarias"
            },
            {
                "codigo": "NO_GIRAR_U",
                "nombre": "PROHIBIDO GIRAR EN U (R.6)",
                "tipo": "Reglamentaria (de prohibición)",
                "forma_color": "circular de fondo blanco, borde y banda diagonal roja con flecha curva invertida",
                "accion": "continuar la marcha sin realizar maniobras de retorno sobre la misma calzada",
                "art": "Anexo L Decreto 779/95 - Señales Reglamentarias"
            },
            {
                "codigo": "CURVA",
                "nombre": "CURVA PELIGROSA (P.7)",
                "tipo": "Preventiva (de advertencia)",
                "forma_color": "romboidal (cuadrada con diagonal vertical) de fondo amarillo y flecha curva negra",
                "accion": "reducir la velocidad con anticipación y extremar la precaución al inclinarse en la trazada",
                "art": "Anexo L Decreto 779/95 - Señales Preventivas"
            },
            {
                "codigo": "ESCUELA",
                "nombre": "ZONA ESCOLAR (P.24)",
                "tipo": "Preventiva (de advertencia)",
                "forma_color": "romboidal de fondo amarillo con siluetas de escolares en negro",
                "accion": "reducir la velocidad a no más de 20 km/h en horarios de entrada o salida y estar atento al cruce de peatones",
                "art": "Anexo L Decreto 779/95 y Art. 51 Ley 24.449"
            },
            {
                "codigo": "VEL_MAX_40",
                "nombre": "VELOCIDAD MÁXIMA 40 KM/H (R.15)",
                "tipo": "Reglamentaria (de restricción)",
                "forma_color": "circular de fondo blanco, borde rojo y número 40 en color negro",
                "accion": "circular sin superar los 40 km/h en el tramo señalizado",
                "art": "Anexo L Decreto 779/95 - Señales Reglamentarias"
            }
        ]

    def generar_pregunta(self, filtro="Todos los módulos"):
        mapa_modulos = {
            "Señales Viales": self._gen_senales_viales,
            "Velocidades": self._gen_velocidad,
            "Alcoholemia": self._gen_alcoholemia,
            "Licencia Moto A 1.2": self._gen_licencia_moto,
            "Seguridad y Requisitos": self._gen_seguridad_moto,
            "Reglas y Principiantes": self._gen_principiante_y_prioridad
        }

        if filtro in mapa_modulos:
            return mapa_modulos[filtro]()
        else:
            generador_elegido = random.choice(list(mapa_modulos.values()))
            return generador_elegido()

    def _gen_velocidad(self):
        dato = random.choice(self.velocidades)
        correcta = dato["max"]
        posibles = [v for v in [20, 30, 40, 50, 60, 80, 90, 110, 120, 130] if v != correcta]
        distractores = random.sample(posibles, 3)

        opciones_num = distractores + [correcta]
        random.shuffle(opciones_num)

        opciones = [f"{v} km/h" for v in opciones_num]
        indice_correcto = opciones_num.index(correcta)

        return {
            "categoria": "Velocidades",
            "grafico": "ICONO_VELOCIDAD",
            "pregunta": f"Según la normativa vigente, ¿cuál es el límite máximo de velocidad permitido en {dato['via']}?",
            "opciones": opciones,
            "correcta": indice_correcto,
            "explicacion": f"Fundamento ({dato['art']}): El límite máximo reglamentario en {dato['via']} es de {correcta} km/h."
        }

    def _gen_alcoholemia(self):
        dato = random.choice(self.alcoholemia)
        correcta = dato["limite"]
        pool = ["0,0 g/l (Alcohol Cero)", "0,2 g/l", "0,5 g/l", "0,8 g/l", "1,0 g/l"]
        distractores = random.sample([x for x in pool if x != correcta], 3)

        opciones = distractores + [correcta]
        random.shuffle(opciones)

        return {
            "categoria": "Alcoholemia",
            "grafico": "ICONO_ALCOHOL",
            "pregunta": f"En la provincia de Corrientes, ¿cuál es la tolerancia máxima de alcohol en sangre para {dato['contexto']}?",
            "opciones": opciones,
            "correcta": opciones.index(correcta),
            "explicacion": f"Fundamento ({dato['art']}): Para {dato['contexto']}, el límite legal vigente es {correcta}."
        }

    def _gen_licencia_moto(self):
        dato = random.choice(self.clases_motos)
        tipo_pregunta = random.choice(["edad", "clase"])

        if tipo_pregunta == "edad":
            correcta = f"{dato['edad']} años"
            pool = ["16 años", "17 años", "18 años", "21 años"]
            distractores = [x for x in pool if x != correcta]
            opciones = distractores + [correcta]
            random.shuffle(opciones)
            return {
                "categoria": "Licencia Moto A 1.2",
                "grafico": "ICONO_LICENCIA",
                "pregunta": f"¿Cuál es la edad mínima requerida para tramitar la subclase {dato['subclase']} ({dato['desc']})?",
                "opciones": opciones,
                "correcta": opciones.index(correcta),
                "explicacion": f"Fundamento ({dato['art']}): Se requiere tener al menos {dato['edad']} años (menores de 18 con autorización legal)."
            }
        else:
            correcta = f"Subclase {dato['subclase']}"
            pool = ["Subclase A 1.1", "Subclase A 1.2", "Subclase A 1.3", "Subclase A 1.4"]
distractores = [x for x in pool if x != correcta]
opciones = distractores + [correcta]
random.shuffle(opciones)
return {
"categoria": "Licencia Moto A 1.2",
"grafico": "ICONO_LICENCIA",
"pregunta": f"¿Qué categoría específica de Licencia Nacional de Conducir habilita a manejar {dato['desc']}?",
"opciones": opciones,
"correcta": opciones.index(correcta),
"explicacion": f"Fundamento ({dato['art']}): La {correcta} corresponde a {dato['desc']}."
}
def _gen_seguridad_moto(self):
dato = random.choice(self.requisitos_moto)
correcta = f"Sí, {dato['regla']}."
distractores = [
"No, solo es exigible cuando se circula por rutas nacionales o de noche.",
"Es opcional dentro del radio urbano si se circula a menos de 30 km/h.",
"Solo es obligatorio si la motocicleta supera los 150 cc de cilindrada."
]
opciones = distractores + [correcta]
random.shuffle(opciones)
return {
"categoria": "Seguridad y Requisitos",
"grafico": "ICONO_CASCO",
"pregunta": f"Respecto a {dato['item']} al circular en una moto de hasta 150 cc, ¿qué establece la Ley 24.449?",
"opciones": opciones,
"correcta": opciones.index(correcta),
"explicacion": f"Fundamento ({dato['art']}): {dato['item'].capitalize()} {dato['regla']}."
}
def _gen_principiante_y_prioridad(self):
casos = [
{
"pregunta": "Al obtener tu primera licencia Clase A 1.2 en Corrientes, ¿por cuánto tiempo revistes condición de 'Principiante'?",
"correcta": "Durante los primeros 6 meses.",
"distractores": [
"Durante los primeros 3 meses.",
"Durante el primer año completo.",
"No aplica a motocicletas de hasta 150 cc."
],
"explicacion": "Art. 13 Ley 24.449: Todo conductor que obtiene su licencia por primera vez es principiante por 6 meses y no puede circular por zonas céntricas de alto tránsito ni autopistas."
},
{
"pregunta": "Llegas en tu moto a una esquina sin semáforos ni carteles en Corrientes y se aproxima un auto por tu derecha. ¿Qué debes hacer?",
"correcta": "Ceder siempre el paso al vehículo que se presenta por la derecha.",
"distractores": [
"Acelerar para pasar primero porque la moto es más ágil.",
"Tocar bocina para avisar que tienes prioridad por ser vehículo menor.",
"Pasar primero si circulas por una calle asfaltada y el auto viene por tierra."
],
"explicacion": "Art. 41 Ley 24.449: La prioridad de paso corresponde siempre al que cruza desde la derecha (salvo excepciones expresas como rotondas o vías ferroviarias)."
}
]
seleccion = random.choice(casos)
opciones = seleccion["distractores"] + [seleccion["correcta"]]
random.shuffle(opciones)
return {
"categoria": "Reglas y Principiantes",
"grafico": "ICONO_CRUCE",
"pregunta": seleccion["pregunta"],
"opciones": opciones,
"correcta": opciones.index(seleccion["correcta"]),
"explicacion": seleccion["explicacion"]
}
def _gen_senales_viales(self):
senal = random.choice(self.senales_viales)
otras_senales = [s for s in self.senales_viales if s["nombre"] != senal["nombre"]]
modo = random.choice(["visual_identificar", "visual_accion", "clasificacion"])
if modo == "visual_identificar":
pregunta = "Observa la señal vial dibujada a la izquierda. ¿Cómo se denomina oficialmente este cartel?"
correcta = senal["nombre"]
distractores = [s["nombre"] for s in random.sample(otras_senales, 3)]
elif modo == "visual_accion":
pregunta = "Observa la señal vial mostrada en pantalla. Como motociclista, ¿qué maniobra debes realizar?"
correcta = f"Debes {senal['accion']}."
distractores = [f"Debes {s['accion']}." for s in random.sample(otras_senales, 3)]
else:
pregunta = f"Observa la señal '{senal['nombre']}'. Según el Decreto 779/95, ¿a qué categoría pertenece?"
correcta = senal["tipo"]
pool_tipos = [
"Reglamentaria (de prioridad)",
"Reglamentaria (de prohibición)",
"Reglamentaria (de restricción)",
"Preventiva (de advertencia)",
"Informativa (de orientación)"
]
distractores = random.sample([t for t in pool_tipos if t != correcta], 3)
opciones = distractores + [correcta]
random.shuffle(opciones)
return {
"categoria": "Señales Viales",
"grafico": senal["codigo"],
"pregunta": pregunta,
"opciones": opciones,
"correcta": opciones.index(correcta),
"explicacion": f"Fundamento ({senal['art']}): '{senal['nombre']}' es una señal {senal['tipo'].lower()} e indica que debes {senal['accion']}."
}
class RenderizadorVectorial:
"""
Dibuja señales de tránsito e íconos normativos usando primitivas vectoriales
en un widget Canvas de Tkinter.
"""
@staticmethod
def dibujar(canvas, codigo):
canvas.delete("all")
cx, cy = 85, 85  # Centro del lienzo (170x170)
# Poste metálico base para señales viales
if not codigo.startswith("ICONO_"):
canvas.create_rectangle(cx - 4, cy + 50, cx + 4, 168, fill="#64748b", outline="#475569")
if codigo == "PARE":
# Octágono regular rojo con borde blanco
r = 56
puntos = []
for i in range(8):
ang = math.radians(22.5 + i * 45)
puntos.extend([cx + r * math.cos(ang), cy + r * math.sin(ang)])
canvas.create_polygon(puntos, fill="#dc2626", outline="#ffffff", width=3)
r_in = 50
puntos_in = []
for i in range(8):
ang = math.radians(22.5 + i * 45)
puntos_in.extend([cx + r_in * math.cos(ang), cy + r_in * math.sin(ang)])
canvas.create_polygon(puntos_in, fill="#dc2626", outline="#ffffff", width=2)
canvas.create_text(cx, cy, text="PARE", fill="white", font=("Arial", 20, "bold"))
elif codigo == "CEDA":
# Triángulo equilátero invertido blanco con borde rojo grueso
pts_ext = [cx - 60, cy - 42, cx + 60, cy - 42, cx, cy + 62]
pts_int = [cx - 42, cy - 31, cx + 42, cy - 31, cx, cy + 40]
canvas.create_polygon(pts_ext, fill="#dc2626", outline="#991b1b", width=2)
canvas.create_polygon(pts_int, fill="#ffffff", outline="#ffffff")
canvas.create_text(cx, cy - 12, text="CEDA EL\nPASO", fill="#1e293b", font=("Arial", 9, "bold"), justify="center")
elif codigo == "CONTRAMANO":
# Círculo rojo con barra blanca horizontal
canvas.create_oval(cx - 55, cy - 55, cx + 55, cy + 55, fill="#dc2626", outline="#991b1b", width=2)
canvas.create_rectangle(cx - 38, cy - 11, cx + 38, cy + 11, fill="#ffffff", outline="")
elif codigo == "NO_ADELANTAR":
# Círculo blanco con borde rojo y dos autos (rojo izquierda, negro derecha)
canvas.create_oval(cx - 55, cy - 55, cx + 55, cy + 55, fill="#ffffff", outline="#dc2626", width=11)
# Auto izquierdo (rojo)
canvas.create_rectangle(cx - 30, cy - 12, cx - 6, cy + 16, fill="#dc2626", outline="")
canvas.create_rectangle(cx - 26, cy - 22, cx - 10, cy - 12, fill="#dc2626", outline="")
# Auto derecho (negro)
canvas.create_rectangle(cx + 6, cy - 12, cx + 30, cy + 16, fill="#0f172a", outline="")
canvas.create_rectangle(cx + 10, cy - 22, cx + 26, cy - 12, fill="#0f172a", outline="")
elif codigo == "NO_GIRAR_U":
# Círculo blanco, borde rojo, flecha en U y barra cruzada
canvas.create_oval(cx - 55, cy - 55, cx + 55, cy + 55, fill="#ffffff", outline="#dc2626", width=11)
canvas.create_arc(cx - 20, cy - 25, cx + 20, cy + 15, start=0, extent=180, style="arc", width=6, outline="#0f172a")
canvas.create_line(cx + 20, cy - 5, cx + 20, cy + 25, width=6, fill="#0f172a")
canvas.create_line(cx - 20, cy - 5, cx - 20, cy + 20, width=6, fill="#0f172a", arrow=tk.LAST, arrowshape=(10, 12, 5))
canvas.create_line(cx - 36, cy - 36, cx + 36, cy + 36, width=9, fill="#dc2626")
elif codigo == "VEL_MAX_40":
# Círculo blanco con borde rojo y número 40
canvas.create_oval(cx - 55, cy - 55, cx + 55, cy + 55, fill="#ffffff", outline="#dc2626", width=11)
canvas.create_text(cx, cy, text="40", fill="#0f172a", font=("Arial", 32, "bold"))
elif codigo == "CURVA":
# Rombo amarillo preventivo con flecha curva
pts = [cx, cy - 58, cx + 58, cy, cx, cy + 58, cx - 58, cy]
canvas.create_polygon(pts, fill="#facc15", outline="#0f172a", width=3)
canvas.create_line(cx - 12, cy + 28, cx - 12, cy + 2, cx + 16, cy - 22, smooth=True, width=7, fill="#0f172a", arrow=tk.LAST, arrowshape=(12, 14, 6))
elif codigo == "ESCUELA":
# Rombo amarillo preventivo con dos siluetas escolares estilizadas
pts = [cx, cy - 58, cx + 58, cy, cx, cy + 58, cx - 58, cy]
canvas.create_polygon(pts, fill="#facc15", outline="#0f172a", width=3)
# Persona 1 (más alta)
canvas.create_oval(cx - 18, cy - 26, cx - 6, cy - 14, fill="#0f172a", outline="")
canvas.create_line(cx - 12, cy - 14, cx - 12, cy + 12, width=5, fill="#0f172a")
canvas.create_line(cx - 12, cy + 10, cx - 20, cy + 28, width=4, fill="#0f172a")
canvas.create_line(cx - 12, cy + 10, cx - 4, cy + 28, width=4, fill="#0f172a")
# Persona 2 (más baja)
canvas.create_oval(cx + 6, cy - 18, cx + 16, cy - 8, fill="#0f172a", outline="")
canvas.create_line(cx + 11, cy - 8, cx + 11, cy + 14, width=4, fill="#0f172a")
canvas.create_line(cx + 11, cy + 12, cx + 4, cy + 28, width=3, fill="#0f172a")
canvas.create_line(cx + 11, cy + 12, cx + 18, cy + 28, width=3, fill="#0f172a")
else:
# Íconos vectoriales temáticos para preguntas teóricas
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
else:  # ICONO_CRUCE
canvas.create_rectangle(cx - 12, cy - 42, cx + 12, cy + 42, fill="#475569", outline="")
canvas.create_rectangle(cx - 42, cy - 12, cx + 42, cy + 12, fill="#475569", outline="")
canvas.create_line(cx, cy - 38, cx, cy + 38, fill="white", dash=(4, 4))
canvas.create_line(cx - 38, cy, cx + 38, cy, fill="white", dash=(4, 4))
class TriviaApp:
def init(self, root):
self.root = root
self.root.title("Simulador Vectorial Licencia Moto A 1.2 - Corrientes")
self.root.geometry("760x580")
self.root.configure(bg="#f4f6f9")
self.root.resizable(False, False)
self.generador = GeneradorNormativaCorrientes()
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
# Barra de filtro
frame_filtro = tk.Frame(self.root, bg="#e2e8f0", pady=8, padx=25)
frame_filtro.pack(fill="x")
tk.Label(
frame_filtro, text="Filtrar por tema:", font=("Segoe UI", 9, "bold"),
bg="#e2e8f0", fg="#334155"
).pack(side="left", padx=(0, 10))
self.combo_modulo = ttk.Combobox(
frame_filtro, state="readonly", width=28, font=("Segoe UI", 9),
values=[
"Todos los módulos",
"Señales Viales",
"Velocidades",
"Alcoholemia",
"Licencia Moto A 1.2",
"Seguridad y Requisitos",
"Reglas y Principiantes"
]
)
self.combo_modulo.current(0)
self.combo_modulo.pack(side="left")
self.combo_modulo.bind("<>", lambda e: self.cargar_siguiente_pregunta())
# Contenedor central (Izquierda: Canvas Vectorial | Derecha: Pregunta y Opciones)
frame_central = tk.Frame(self.root, bg="#f4f6f9", padx=25, pady=18)
frame_central.pack(fill="both", expand=True)
# Panel izquierdo para el gráfico vectorial
frame_canvas = tk.Frame(frame_central, bg="white", bd=1, relief="solid", padx=5, pady=5)
frame_canvas.pack(side="left", anchor="n", padx=(0, 20))
self.canvas_grafico = tk.Canvas(frame_canvas, width=170, height=170, bg="white", highlightthickness=0)
self.canvas_grafico.pack()
# Panel derecho para pregunta y botones
frame_der = tk.Frame(frame_central, bg="#f4f6f9")
frame_der.pack(side="left", fill="both", expand=True)
self.lbl_pregunta = tk.Label(
frame_der, text="", font=("Segoe UI", 12, "bold"),
fg="#1e293b", bg="#f4f6f9", wraplength=500, justify="left"
)
self.lbl_pregunta.pack(anchor="w", pady=(0, 15))
self.botones_opciones = []
for i in range(4):
btn = tk.Button(
frame_der, text="", font=("Segoe UI", 10),
bg="white", fg="#1e293b", activebackground="#e2e8f0",
relief="solid", bd=1, anchor="w", padx=12, pady=9,
wraplength=475, justify="left", cursor="hand2",
command=lambda idx=i: self.verificar_respuesta(idx)
)
btn.pack(fill="x", pady=4)
self.botones_opciones.append(btn)
self.lbl_feedback = tk.Label(
frame_der, text="", font=("Segoe UI", 10, "bold"),
fg="#334155", bg="#f4f6f9", wraplength=500, justify="left"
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
frame_bottom, text="Generar nueva pregunta ➔", font=("Segoe UI", 10, "bold"),
bg="#0284c7", fg="white", activebackground="#0369a1", activeforeground="white",
relief="flat", padx=15, pady=8, cursor="hand2", state="disabled",
command=self.cargar_siguiente_pregunta
)
self.btn_siguiente.pack(side="right")
def cargar_siguiente_pregunta(self):
filtro_actual = self.combo_modulo.get()
self.pregunta_actual = self.generador.generar_pregunta(filtro=filtro_actual)
# Renderizar el gráfico vectorial correspondiente
RenderizadorVectorial.dibujar(self.canvas_grafico, self.pregunta_actual["grafico"])
self.lbl_categoria.config(text=f"Módulo: {self.pregunta_actual['categoria']}")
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
indice_correcto = self.pregunta_actual["correcta"]
for btn in self.botones_opciones:
btn.config(state="disabled")
if indice_elegido == indice_correcto:
self.puntaje += 1
self.botones_opciones[indice_elegido].config(bg="#bbf7d0", fg="#14532d")
estado = "✅ ¡Correcto!"
color = "#15803d"
else:
self.botones_opciones[indice_elegido].config(bg="#fecaca", fg="#7f1d1d")
self.botones_opciones[indice_correcto].config(bg="#bbf7d0", fg="#14532d")
estado = "❌ Incorrecto."
color = "#b91c1c"
pct = (self.puntaje / self.respondidas) * 100
self.lbl_puntaje.config(text=f"Puntaje: {self.puntaje} / {self.respondidas} ({pct:.0f}%)")
self.lbl_feedback.config(
text=f"{estado} {self.pregunta_actual['explicacion']}",
fg=color
)
self.btn_siguiente.config(state="normal")
def terminar_trivia(self):
if self.respondidas == 0:
mensaje = "Aún no respondiste ninguna pregunta.\n¿Deseas salir del simulador?"
else:
porcentaje = (self.puntaje / self.respondidas) * 100
aprobado = "APROBADO (Superas el 80% exigido en el CEL)" if porcentaje >= 80 else "DESAPROBADO (Necesitas al menos 80%)"
mensaje = (
f"Resultado Final - Licencia Moto A 1.2 (Corrientes)\n"
f"--------------------------------------------------\n"
f"Preguntas respondidas: {self.respondidas}\n"
f"Aciertos: {self.puntaje}\n"
f"Efectividad: {porcentaje:.1f}%\n"
f"Estado estimado: {aprobado}\n\n"
f"¿Deseas cerrar la aplicación?"
)
if messagebox.askyesno("Resumen del Examen", mensaje):
self.root.destroy()
if name == "main":
ventana = tk.Tk()
app = TriviaApp(ventana)
ventana.mainloop()
