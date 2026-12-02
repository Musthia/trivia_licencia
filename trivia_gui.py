import tkinter as tk
from tkinter import messagebox
import random

# Banco de preguntas basado en la Ley Nacional de Tránsito N° 24.449
PREGUNTAS = [
    {
        "categoria": "Velocidades",
        "pregunta": "¿Cuál es la velocidad máxima permitida en calles urbanas (salvo señalización en contrario)?",
        "opciones": ["30 km/h", "40 km/h", "50 km/h", "60 km/h"],
        "correcta": 1,
        "explicacion": "Art. 51: En zona urbana, el límite máximo en calles es de 40 km/h."
    },
    {
        "categoria": "Velocidades",
        "pregunta": "¿Cuál es la velocidad máxima en avenidas urbanas (salvo señalización en contrario)?",
        "opciones": ["40 km/h", "50 km/h", "60 km/h", "70 km/h"],
        "correcta": 2,
        "explicacion": "Art. 51: En zona urbana, el límite máximo en avenidas es de 60 km/h."
    },
    {
        "categoria": "Velocidades",
        "pregunta": "¿Cuál es la velocidad máxima al cruzar una encrucijada urbana sin semáforos?",
        "opciones": ["20 km/h", "30 km/h", "40 km/h", "La de la arteria por la que circula"],
        "correcta": 1,
        "explicacion": "Art. 51 inc. e): En encrucijadas urbanas sin semáforo, la máxima nunca debe superar los 30 km/h."
    },
    {
        "categoria": "Velocidades",
        "pregunta": "¿Cuál es la velocidad máxima permitida frente a escuelas durante horarios de entrada y salida?",
        "opciones": ["10 km/h", "20 km/h", "30 km/h", "40 km/h"],
        "correcta": 1,
        "explicacion": "Art. 51 inc. e): En proximidad de establecimientos escolares, la máxima es de 20 km/h."
    },
    {
        "categoria": "Velocidades",
        "pregunta": "¿Cuál es la velocidad máxima en autopistas para automóviles y motocicletas?",
        "opciones": ["110 km/h", "120 km/h", "130 km/h", "140 km/h"],
        "correcta": 2,
        "explicacion": "Art. 51 inc. c): En autopistas, el límite máximo es de 130 km/h para autos y motos."
    },
    {
        "categoria": "Prioridades de Paso",
        "pregunta": "En una encrucijada sin señalización ni semáforos, ¿quién tiene la prioridad de paso?",
        "opciones": [
            "El vehículo de mayor porte",
            "El vehículo que circula por la avenida",
            "El vehículo que se presenta por la derecha",
            "El vehículo que circula a mayor velocidad"
        ],
        "correcta": 2,
        "explicacion": "Art. 41: Todo conductor debe ceder siempre el paso al que cruza desde su derecha."
    },
    {
        "categoria": "Prioridades de Paso",
        "pregunta": "¿En cuál de estos casos se PIERDE la prioridad de paso de la derecha?",
        "opciones": [
            "Cuando se circula de noche",
            "Cuando se va a girar hacia una vía pública transversal",
            "Cuando el vehículo de la derecha es una moto",
            "Cuando llueve"
        ],
        "correcta": 1,
        "explicacion": "Art. 41 inc. g): La prioridad de la derecha se pierde cuando se vaya a girar para ingresar a otra vía."
    },
    {
        "categoria": "Prioridades de Paso",
        "pregunta": "En una rotonda, ¿quién tiene la prioridad de paso?",
        "opciones": [
            "El que intenta ingresar desde la derecha",
            "El que circula por dentro de la rotonda sobre el que intenta ingresar",
            "El vehículo más grande",
            "El que circula más rápido"
        ],
        "correcta": 1,
        "explicacion": "Art. 43 inc. e): Tiene prioridad el que circula por la rotonda sobre el que intenta ingresar."
    },
    {
        "categoria": "Documentación y Requisitos",
        "pregunta": "¿Cuál de estos elementos NO es obligatorio llevar dentro del vehículo según la Ley 24.449?",
        "opciones": [
            "Matafuegos reglamentario con carga vigente",
            "Balizas portátiles normalizadas",
            "Botiquín de primeros auxilios",
            "Comprobante de seguro vigente"
        ],
        "correcta": 2,
        "explicacion": "Art. 40: El matafuegos y las balizas son obligatorios. El botiquín es recomendable, pero no exigido por ley."
    },
    {
        "categoria": "Reglas de Circulación",
        "pregunta": "En rutas y autopistas, ¿cuándo es obligatorio llevar encendidas las luces bajas?",
        "opciones": [
            "Solo de noche o con niebla",
            "Durante las 24 horas, sin importar el clima",
            "Solo al atardecer y amanecer",
            "Cuando se superan los 80 km/h"
        ],
        "correcta": 1,
        "explicacion": "Art. 47 inc. a): Es obligatorio el uso de luz baja permanente en rutas y autopistas las 24 horas."
    },
    {
        "categoria": "Estacionamiento",
        "pregunta": "En zona urbana, ¿cómo debe estacionarse el vehículo respecto al cordón de la vereda?",
        "opciones": [
            "Paralelo al cordón, dejando 50 cm entre vehículos",
            "A 45 grados en todas las calles",
            "Paralelo al cordón, pegado a menos de 5 cm",
            "Sobre la vereda si la calle es angosta"
        ],
        "correcta": 0,
        "explicacion": "Art. 49: El estacionamiento se hará paralelamente al cordón dejando un espacio mínimo de 50 cm."
    },
    {
        "categoria": "Alcoholemia y Seguridad",
        "pregunta": "¿Cuál es el límite de alcohol en sangre permitido para conductores de motocicletas (Ley 24.449)?",
        "opciones": [
            "0,5 gramos por litro",
            "0,2 gramos por litro (o 0,0 en zonas con Alcohol Cero)",
            "0,8 gramos por litro",
            "1,0 gramo por litro"
        ],
        "correcta": 1,
        "explicacion": "Art. 48 inc. a): La Ley 24.449 fija 0,2 g/l para motos (y 0,0 g/l en rutas nacionales por Ley 27.714)."
    }
]


class TriviaApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Simulador de Tránsito - Ley N° 24.449")
        self.root.geometry("650x520")
        self.root.configure(bg="#f4f6f9")
        self.root.resizable(False, False)

        # Estado del juego
        self.puntaje = 0
        self.respondidas = 0
        self.mazo = []
        self.pregunta_actual = None

        self.crear_widgets()
        self.cargar_siguiente_pregunta()

    def crear_widgets(self):
        # Encabezado (Puntaje y Categoría)
        frame_top = tk.Frame(self.root, bg="#1e3a8a", pady=12, padx=20)
        frame_top.pack(fill="x")

        self.lbl_categoria = tk.Label(
            frame_top, text="Tema: ---", font=("Segoe UI", 11, "bold"),
            fg="#93c5fd", bg="#1e3a8a"
        )
        self.lbl_categoria.pack(side="left")

        self.lbl_puntaje = tk.Label(
            frame_top, text="Puntaje: 0 / 0", font=("Segoe UI", 11, "bold"),
            fg="white", bg="#1e3a8a"
        )
        self.lbl_puntaje.pack(side="right")

        # Contenedor principal
        frame_main = tk.Frame(self.root, bg="#f4f6f9", padx=30, pady=20)
        frame_main.pack(fill="both", expand=True)

        # Texto de la pregunta
        self.lbl_pregunta = tk.Label(
            frame_main, text="", font=("Segoe UI", 13, "bold"),
            fg="#1f2937", bg="#f4f6f9", wraplength=580, justify="left"
        )
        self.lbl_pregunta.pack(anchor="w", pady=(0, 20))

        # Botones de opciones (4 botones)
        self.botones_opciones = []
        for i in range(4):
            btn = tk.Button(
                frame_main, text="", font=("Segoe UI", 11),
                bg="white", fg="#1f2937", activebackground="#e5e7eb",
                relief="solid", bd=1, anchor="w", padx=15, pady=10,
                wraplength=550, justify="left", cursor="hand2",
                command=lambda idx=i: self.verificar_respuesta(idx)
            )
            btn.pack(fill="x", pady=5)
            self.botones_opciones.append(btn)

        # Área de feedback / explicación
        self.lbl_feedback = tk.Label(
            frame_main, text="", font=("Segoe UI", 10),
            fg="#374151", bg="#f4f6f9", wraplength=580, justify="left"
        )
        self.lbl_feedback.pack(anchor="w", pady=(15, 0))

        # Barra inferior de controles
        frame_bottom = tk.Frame(self.root, bg="#f4f6f9", padx=30, pady=15)
        frame_bottom.pack(fill="x", side="bottom")

        self.btn_terminar = tk.Button(
            frame_bottom, text="Terminar y ver resumen", font=("Segoe UI", 10, "bold"),
            bg="#dc2626", fg="white", activebackground="#b91c1c", activeforeground="white",
            relief="flat", padx=15, pady=8, cursor="hand2",
            command=self.terminar_trivia
        )
        self.btn_terminar.pack(side="left")

        self.btn_siguiente = tk.Button(
            frame_bottom, text="Siguiente pregunta ➔", font=("Segoe UI", 10, "bold"),
            bg="#2563eb", fg="white", activebackground="#1d4ed8", activeforeground="white",
            relief="flat", padx=15, pady=8, cursor="hand2", state="disabled",
            command=self.cargar_siguiente_pregunta
        )
        self.btn_siguiente.pack(side="right")

    def cargar_siguiente_pregunta(self):
        # Si el mazo está vacío, volver a mezclar todas las preguntas
        if not self.mazo:
            self.mazo = PREGUNTAS.copy()
            random.shuffle(self.mazo)

        self.pregunta_actual = self.mazo.pop()

        # Actualizar textos
        self.lbl_categoria.config(text=f"Tema: {self.pregunta_actual['categoria']}")
        self.lbl_pregunta.config(text=self.pregunta_actual["pregunta"])
        self.lbl_feedback.config(text="")
        self.btn_siguiente.config(state="disabled")

        # Restaurar botones de opciones
        for i, btn in enumerate(self.botones_opciones):
            btn.config(
                text=f"{i + 1}. {self.pregunta_actual['opciones'][i]}",
                bg="white", fg="#1f2937", state="normal"
            )

    def verificar_respuesta(self, indice_elegido):
        self.respondidas += 1
