import random

# Banco de preguntas basado en la Ley Nacional de Tránsito N° 24.449
PREGUNTAS = [
    {
        "categoria": "Velocidades",
        "pregunta": "¿Cuál es la velocidad máxima permitida en calles urbanas (salvo señalización en contrario)?",
        "opciones": [
            "30 km/h",
            "40 km/h",
            "50 km/h",
            "60 km/h"
        ],
        "correcta": 1,
        "explicacion": "Art. 51: En zona urbana, el límite máximo en calles es de 40 km/h."
    },
    {
        "categoria": "Velocidades",
        "pregunta": "¿Cuál es la velocidad máxima en avenidas urbanas (salvo señalización en contrario)?",
        "opciones": [
            "40 km/h",
            "50 km/h",
            "60 km/h",
            "70 km/h"
        ],
        "correcta": 2,
        "explicacion": "Art. 51: En zona urbana, el límite máximo en avenidas es de 60 km/h."
    },
    {
        "categoria": "Velocidades",
        "pregunta": "¿Cuál es la velocidad máxima al cruzar una encrucijada urbana sin semáforos?",
        "opciones": [
            "20 km/h",
            "30 km/h",
            "40 km/h",
            "La misma de la arteria por la que circula"
        ],
        "correcta": 1,
        "explicacion": "Art. 51 inc. e): En encrucijadas urbanas sin semáforo, la velocidad precautoria nunca debe superar los 30 km/h."
    },
    {
        "categoria": "Velocidades",
        "pregunta": "¿Cuál es la velocidad máxima permitida frente a escuelas durante los horarios de entrada y salida?",
        "opciones": [
            "10 km/h",
            "20 km/h",
            "30 km/h",
            "40 km/h"
        ],
        "correcta": 1,
        "explicacion": "Art. 51 inc. e): En proximidad de establecimientos escolares, deportivos y de gran afluencia de personas, la máxima es de 20 km/h."
    },
    {
        "categoria": "Velocidades",
        "pregunta": "¿Cuál es la velocidad máxima en autopistas para automóviles y motocicletas (salvo señalización en contrario)?",
        "opciones": [
            "110 km/h",
            "120 km/h",
            "130 km/h",
            "140 km/h"
        ],
        "correcta": 2,
        "explicacion": "Art. 51 inc. c): En autopistas, los límites van hasta 130 km/h para autos y motos."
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
        "explicacion": "Art. 41: Todo conductor debe ceder siempre el paso en las encrucijadas al que cruza desde su derecha."
    },
    {
        "categoria": "Prioridades de Paso",
        "pregunta": "¿En cuál de estos casos se PIERDE la prioridad de paso de la derecha?",
        "opciones": [
            "Cuando se circula de noche",
            "Cuando se va a girar hacia una vía pública transversal",
            "Cuando el vehículo que viene por la derecha es una motocicleta",
            "Cuando llueve"
        ],
        "correcta": 1,
        "explicacion": "Art. 41 inc. g): La prioridad del que viene por la derecha se pierde cuando se vaya a girar para ingresar a otra vía."
    },
    {
        "categoria": "Prioridades de Paso",
        "pregunta": "En una rotonda, ¿quién tiene la prioridad de paso?",
        "opciones": [
            "El que intenta ingresar a la rotonda desde la derecha",
            "El que circula por dentro de la rotonda sobre el que intenta ingresar",
            "El vehículo más grande",
            "El que circula más rápido"
        ],
        "correcta": 1,
        "explicacion": "Art. 43 inc. e): Tiene prioridad de paso el que circula por la rotonda sobre el que intenta ingresar, debiendo cederla al que egresa."
    },
    {
        "categoria": "Prioridades de Paso",
        "pregunta": "En cuestas estrechas donde no puedan pasar dos vehículos a la vez, ¿quién debe retroceder?",
        "opciones": [
            "El que asciende",
            "El que desciende, salvo que este lleve acoplado y el que asciende no",
            "Siempre el vehículo más liviano",
            "El que tenga menor visibilidad"
        ],
        "correcta": 1,
        "explicacion": "Art. 41 inc. f): En cuestas estrechas debe retroceder el que desciende, salvo que este lleve acoplado y el que asciende no."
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
        "explicacion": "Art. 40: El matafuegos y las balizas portátiles son obligatorios. El botiquín es altamente recomendable, pero no exigido por la Ley Nacional."
    },
    {
        "categoria": "Documentación y Requisitos",
        "pregunta": "¿Qué edad mínima se requiere para obtener la licencia de conducir automóviles particulares (Clase B)?",
        "opciones": [
            "16 años",
            "17 años (con autorización de representantes legales)",
            "18 años sin excepción",
            "21 años"
        ],
        "correcta": 1,
        "explicacion": "Art. 11: A partir de los 17 años se puede obtener licencia Clase B con autorización de padre, madre o tutor."
    },
    {
        "categoria": "Reglas de Circulación",
        "pregunta": "¿Por qué lado se debe realizar el adelantamiento a otro vehículo?",
        "opciones": [
            "Por la derecha siempre",
            "Por la izquierda, salvo excepciones expresas",
            "Por la banquina si está despejada",
            "Por cualquiera de los dos lados en avenidas"
        ],
        "correcta": 1,
        "explicacion": "Art. 42: El adelantamiento a otro vehículo debe hacerse por la izquierda conforme a las reglas de visibilidad y señalización."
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
        "explicacion": "Art. 47 inc. a): En la vía pública los vehículos deben ajustar sus luces, siendo obligatorio el uso de luz baja permanente en rutas y autopistas."
    },
    {
        "categoria": "Estacionamiento",
        "pregunta": "En zona urbana, ¿cómo debe estacionarse el vehículo respecto al cordón de la vereda?",
        "opciones": [
            "Paralelo al cordón, a no más de 20 cm y dejando 50 cm entre vehículos",
            "A 45 grados en todas las calles",
            "Paralelo al cordón, pegado a menos de 5 cm",
            "Sobre la vereda si la calle es angosta"
        ],
        "correcta": 0,
        "explicacion": "Art. 49: El estacionamiento se efectuará paralelamente al cordón dejando entre vehículos un espacio no inferior a 50 cm."
    },
    {
        "categoria": "Alcoholemia y Seguridad",
        "pregunta": "¿Cuál es el límite de alcohol en sangre permitido para conductores de motocicletas o ciclomotores?",
        "opciones": [
            "0,5 gramos por litro",
            "0,2 gramos por litro (o 0,0 en jurisdicciones con Alcohol Cero)",
            "0,8 gramos por litro",
            "1,0 gramo por litro"
        ],
        "correcta": 1,
        "explicacion": "Art. 48 inc. a): La Ley 24.449 fija 0,2 g/l para motocicletas (y 0,0 g/l para profesionales y en rutas nacionales por Ley 27.714)."
    }
]

def ejecutar_trivia():
    print("=" * 60)
    print("🚗 SIMULADOR DE EXAMEN - LEY NACIONAL DE TRÁNSITO N° 24.449 🚦")
    print("=" * 60)
    print("Responde con el número de opción (1-4) o escribe 'S' para salir.\n")

    puntaje = 0
    respondidas = 0
    mazo = []

    while True:
        # Si el mazo se vacía, se vuelve a llenar y mezclar para que el juego sea infinito
        if not mazo:
            mazo = PREGUNTAS.copy()
            random.shuffle(mazo)

        item = mazo.pop()
        respondidas += 1

        print(f"--- Pregunta #{respondidas} | Tema: {item['categoria']} ---")
        print(f"\n{item['pregunta']}\n")

        for idx, opcion in enumerate(item["opciones"], start=1):
            print(f"  {idx}. {opcion}")

        while True:
            entrada = input("\nTu respuesta (1-4 o 'S' para terminar): ").strip().upper()
            
            if entrada == 'S':
                mostrar_resumen(puntaje, respondidas - 1)
                return
            
            if entrada in ['1', '2', '3', '4']:
                eleccion = int(entrada) - 1
                break
            else:
                print("⚠️ Entrada inválida. Ingresa 1, 2, 3, 4 o 'S' para salir.")

        if eleccion == item["correcta"]:
            puntaje += 1
            print("\n✅ ¡CORRECTO!")
        else:
            respuesta_real = item["opciones"][item["correcta"]]
            print(f"\n❌ INCORRECTO. La respuesta correcta era: {respuesta_real}")

        print(f"📖 Fundamento: {item['explicacion']}")
        print(f"📊 Puntaje actual: {puntaje}/{respondidas}\n")

def mostrar_resumen(puntaje, total):
    print("\n" + "=" * 60)
    print("🏁 RESUMEN DE LA PRÁCTICA")
    print("=" * 60)
    if total == 0:
        print("No respondiste ninguna pregunta. ¡Vuelve pronto!")
    else:
        porcentaje = (puntaje / total) * 100
        print(f"Preguntas respondidas: {total}")
