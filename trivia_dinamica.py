import tkinter as tk
from tkinter import messagebox
import random
from unicodedata import name

class GeneradorNormativaCorrientes:
    """
    Motor dinámico que construye preguntas en tiempo real a partir de 
    las reglas de la Ley 24.449, Disp. ANSV 20/19 y normativa de Corrientes.
    """
    def __init__(self):
        # Base de conocimiento estructurada (Reglas, no textos fijos)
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
            {"subclase": "A 1.3", "desc": "motocicletas de más de 150 cc y hasta 300 cc", "edad": 18, "art": "Disp. ANSV 20/19 (requiere 2 años en A 1.2 o tener +21 años)"}
        ]

        self.requisitos_moto = [
            {"item": "el casco reglamentario", "regla": "es obligatorio y debe estar homologado y debidamente abrochado tanto para el conductor como para el acompañante", "art": "Art. 40 inc. j) Ley 24.449"},
            {"item": "los espejos retrovisores", "regla": "deben ser dos (uno de cada lado) y estar fijos en condiciones de uso", "art": "Art. 30 y 40 Ley 24.449"},
            {"item": "la luz baja delantera", "regla": "debe permanecer encendida las 24 horas en rutas y vías multicarril, sin importar la luz natural", "art": "Art. 47 inc. a) Ley 24.449"},
            {"item": "la placa de dominio (patente)", "regla": "debe estar colocada en el lugar reglamentario, limpia, legible y sin aditamentos", "art": "Art. 40 inc. d) Ley 24.449"}
        ]

    def generar_pregunta(self):
        # Selecciona un generador temático al azar
        generadores = [
            self._gen_velocidad,
            self._gen_alcoholemia,
            self._gen_licencia_moto,
            self._gen_seguridad_moto,
            self._gen_principiante_y_prioridad
        ]
        return random.choice(generadores)()

    def _gen_velocidad(self):
        dato = random.choice(self.velocidades)
        correcta = dato["max"]
        # Genera distractores dinámicos cercanos al valor real
        posibles = [v for v in [20, 30, 40, 50, 60, 80, 90, 110, 120, 130] if v != correcta]
        distractores = random.sample(posibles, 3)
        
        opciones_num = distractores + [correcta]
        random.shuffle(opciones_num)
        
        opciones = [f"{v} km/h" for v in opciones_num]
        indice_correcto = opciones_num.index(correcta)

        plantillas = [
            f"Según la normativa vigente, ¿cuál es el límite máximo de velocidad permitido en {dato['via']}?",
            f"Si circulas en tu moto por {dato['via']} sin carteles que indiquen otra velocidad, ¿cuál es el tope legal?"
        ]

        return {
            "categoria": "Velocidades (Dinámica)",
            "pregunta": random.choice(plantillas),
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
            "categoria": "Alcoholemia y Normativa Vial",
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
                "categoria": "Licencias Clase A (Motos)",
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
                "categoria": "Licencias Clase A (Motos)",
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
            "categoria": "Seguridad en Motovehículos",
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
            "categoria": "Reglas de Circulación y Principiantes",
            "pregunta": seleccion["pregunta"],
            "opciones": opciones,
            "correcta": opciones.index(seleccion["correcta"]),
            "explicacion": seleccion["explicacion"]
        }


class TriviaApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Simulador Dinámico Licencia Moto A 1.2 - Corrientes")
        self.root.geometry("680x540")
        self.root.configure(bg="#f4f6f9")
        self.root.resizable(False, False)

        self.generador = GeneradorNormativaCorrientes()
        self.puntaje = 0
        self.respondidas = 0
        self.pregunta_actual = None

        self.crear_widgets()
        self.cargar_siguiente_pregunta()
        def crear_widgets(self):
        frame_top = tk.Frame(self.root, bg="#0f172a", pady=14, padx=20)
        frame_top.pack(fill="x")
        self.lbl_categoria = tk.Label(
        frame_top, text="Tema: ---", font=("Segoe UI", 11, "bold"),
        fg="#38bdf8", bg="#0f172a"
        )
        self.lbl_categoria.pack(side="left")
        self.lbl_puntaje = tk.Label(
        frame_top, text="Puntaje: 0 / 0 (0%)", font=("Segoe UI", 11, "bold"),
        fg="white", bg="#0f172a"
        )
        self.lbl_puntaje.pack(side="right")
        frame_main = tk.Frame(self.root, bg="#f4f6f9", padx=30, pady=20)
        frame_main.pack(fill="both", expand=True)
        self.lbl_pregunta = tk.Label(
        frame_main, text="", font=("Segoe UI", 13, "bold"),
        fg="#1e293b", bg="#f4f6f9", wraplength=610, justify="left"
        )
        self.lbl_pregunta.pack(anchor="w", pady=(0, 20))
        self.botones_opciones = []
        for i in range(4):
        btn = tk.Button(
        frame_main, text="", font=("Segoe UI", 10),
        bg="white", fg="#1e293b", activebackground="#e2e8f0",
        relief="solid", bd=1, anchor="w", padx=15, pady=10,
        wraplength=580, justify="left", cursor="hand2",
        command=lambda idx=i: self.verificar_respuesta(idx)
        )
        btn.pack(fill="x", pady=5)
        self.botones_opciones.append(btn)
        self.lbl_feedback = tk.Label(
        frame_main, text="", font=("Segoe UI", 10, "bold"),
        fg="#334155", bg="#f4f6f9", wraplength=610, justify="left"
        )
        self.lbl_feedback.pack(anchor="w", pady=(15, 0))
        frame_bottom = tk.Frame(self.root, bg="#f4f6f9", padx=30, pady=15)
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
        # Genera una pregunta nueva dinámicamente en cada turno
        self.pregunta_actual = self.generador.generar_pregunta()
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
        
