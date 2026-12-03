# -*- coding: utf-8 -*-
"""
generar_banco.py
================
Amplía ``banco_preguntas.json`` con preguntas de interpretación derivadas de
los documentos reales de ``recursos``.

- Las preguntas curadas se declaran como hechos: enunciado, opción correcta,
  distractores y un ancla textual. El script extrae la cita EXACTA del corpus
  que contiene el ancla, de modo que la cita siempre es textual.
- Las señales del Anexo L se generan automáticamente a partir de su
  conformación física, significado y ubicación reales.
- Cada pregunta se valida con la misma lógica que usa la aplicación:
  la cita debe existir y respaldar exactamente una opción.

Uso:  python generar_banco.py
"""
from __future__ import annotations

import json
import random
import re
import sys
import unicodedata
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
import normativa_ingesta as ni

CORPUS = BASE / "normativa_corpus.json"
BANCO = BASE / "banco_preguntas.json"

DOC_NAC = "Ley Nacional de Tránsito N° 24.449"
DOC_CERO = "Ley N° 27.714 — Argentina Cero Alcohol (modifica la Ley 24.449)"
DOC_PROV = "Ley Provincial N° 5.037 (Corrientes)"
DOC_MUN = "Ordenanza N° 3.202 — Código de Tránsito (Municipalidad de Corrientes)"
DOC_PROC = "Ordenanza N° 7.376 — Código de Procedimiento para la Prevención y Sanción de Faltas (Municipalidad de Corrientes)"
DOC_CONV = "Ordenanza N° 7.383 — Código de Convivencia (Municipalidad de Corrientes)"
DOC_ANEXO = "Anexo al Artículo 22 — Sistema de Señalización Vial Uniforme (Anexo L)"


def f(doc, art, cat, q, opts, anchor, keys=None, cita=None, ident=None):
    """Declara un hecho. opts[0] es la correcta."""
    return {
        "doc": doc, "art": art, "cat": cat, "q": q,
        "opts": opts, "keys": keys, "anchor": anchor, "cita": cita,
        "id": ident,
    }


# ---------------------------------------------------------------------------
# Hechos curados: Ley Nacional 24.449
# ---------------------------------------------------------------------------
FACTORES_NAC = [
    # Definiciones (art. 5)
    f(DOC_NAC, "Art. 5", "Definiciones",
      "Según la Ley 24.449, ¿cuántas plazas puede transportar un automóvil, excluido el conductor?",
      ["Hasta ocho plazas", "Hasta cinco plazas", "Hasta diez plazas", "Hasta doce plazas"],
      "hasta ocho plazas", keys=["ocho plazas", "cinco plazas", "diez plazas", "doce plazas"]),
    f(DOC_NAC, "Art. 5", "Definiciones",
      "¿Qué distingue a una autopista según la Ley 24.449?",
      ["Vía multicarril sin cruces a nivel y con calzadas separadas",
       "Vía de un solo carril por mano", "Camino rural sin señalización",
       "Vía urbana con cruces semaforizados"],
      "Autopista: una vía multicarril sin cruces a nivel",
      keys=["sin cruces a nivel", "un solo carril por mano", "camino rural sin señalización", "cruces semaforizados"]),
    f(DOC_NAC, "Art. 5", "Definiciones",
      "Si la banquina no está delimitada, ¿qué ancho máximo tiene según la Ley 24.449?",
      ["Hasta tres metros", "Hasta un metro", "Hasta cinco metros", "Hasta diez metros"],
      "de un ancho de hasta tres metros", keys=["hasta tres metros", "hasta un metro", "hasta cinco metros", "hasta diez metros"]),
    f(DOC_NAC, "Art. 5", "Definiciones",
      "¿A partir de qué peso total un vehículo automotor se considera camión?",
      ["Más de 3.500 kilogramos", "Más de 1.500 kilogramos", "Más de 5.000 kilogramos", "Más de 7.500 kilogramos"],
      "Camión: vehículo automotor para transporte de carga de más de 3.500 kilogramos",
      keys=["más de 3.500 kilogramos", "más de 1.500 kilogramos", "más de 5.000 kilogramos", "más de 7.500 kilogramos"]),
    f(DOC_NAC, "Art. 5", "Definiciones",
      "¿Hasta qué peso total se considera camioneta?",
      ["Hasta 3.500 kg", "Hasta 1.500 kg", "Hasta 5.000 kg", "Hasta 7.500 kg"],
      "Camioneta: el automotor para transporte de carga de hasta 3.500 kg",
      keys=["hasta 3.500 kg", "hasta 1.500 kg", "hasta 5.000 kg", "hasta 7.500 kg"]),
    f(DOC_NAC, "Art. 5", "Definiciones",
      "¿Qué cilindrada máxima puede tener un ciclomotor?",
      ["Hasta 50 centímetros cúbicos", "Hasta 100 centímetros cúbicos", "Hasta 150 centímetros cúbicos", "Hasta 250 centímetros cúbicos"],
      "Ciclomotor: una motocicleta de hasta 50 centímetros cúbicos",
      keys=["hasta 50 centímetros cúbicos", "hasta 100 centímetros cúbicos", "hasta 150 centímetros cúbicos", "hasta 250 centímetros cúbicos"]),
    f(DOC_NAC, "Art. 5", "Definiciones",
      "¿Qué velocidad no puede exceder un ciclomotor?",
      ["50 kilómetros por hora", "40 kilómetros por hora", "60 kilómetros por hora", "80 kilómetros por hora"],
      "no puede exceder los 50 kilómetros por hora",
      keys=["50 kilómetros por hora", "40 kilómetros por hora", "60 kilómetros por hora", "80 kilómetros por hora"]),

    # Educación y edades (arts. 9 y 11)
    f(DOC_NAC, "Art. 9", "Educación vial",
      "¿En qué niveles de enseñanza debe incluirse la educación vial según la Ley 24.449?",
      ["Preescolar, primario y secundario", "Solo primario y secundario", "Solo secundario y universitario", "Solo preescolar"],
      "Incluir la educación vial en los niveles de enseñanza preescolar, primario y secundario",
      keys=["preescolar, primario y secundario", "solo primario y secundario", "solo secundario y universitario", "solo preescolar"]),
    f(DOC_NAC, "Art. 11", "Licencias",
      "¿Qué edad mínima se exige para obtener las licencias de clases C, D y E?",
      ["21 años", "17 años", "18 años", "25 años"],
      "Veintiún años para las clases de licencias C, D y E",
      keys=["21 años", "17 años", "18 años", "25 años"]),
    f(DOC_NAC, "Art. 11", "Licencias",
      "¿Qué edad mínima se exige para las licencias restantes (distintas de C, D y E)?",
      ["17 años", "16 años", "18 años", "21 años"],
      "Diecisiete años para las restantes clases",
      keys=["17 años", "16 años", "18 años", "21 años"]),
    f(DOC_NAC, "Art. 11", "Licencias",
      "¿Qué edad mínima se exige para conducir ciclomotores, siempre que no lleven pasajero?",
      ["16 años", "14 años", "17 años", "18 años"],
      "Dieciséis años para ciclomotores, en tanto no lleven pasajero",
      keys=["16 años", "14 años", "17 años", "18 años"]),

    # Licencias (arts. 13 a 20)
    f(DOC_NAC, "Art. 13", "Licencias",
      "¿Cuál es la validez máxima que pueden otorgarse a las licencias de conducir?",
      ["Cinco años", "Diez años", "Dos años", "Un año"],
      "Las licencias podrán otorgarse con una validez de hasta CINCO (5) años",
      keys=["cinco (5) años", "diez años", "dos años", "un año"]),
    f(DOC_NAC, "Art. 13", "Licencias",
      "¿Durante cuánto tiempo debe llevar el distintivo de principiante quien obtiene su licencia por primera vez?",
      ["Los primeros seis meses", "El primer año", "Los primeros tres meses", "Los primeros dos años"],
      "deberán conducir durante los primeros seis meses llevando bien visible",
      keys=["primeros seis meses", "primer año", "primeros tres meses", "primeros dos años"]),
    f(DOC_NAC, "Art. 13", "Licencias",
      "¿A partir de qué edad se reduce la vigencia de la Licencia Nacional de Conducir?",
      ["65 años", "60 años", "70 años", "75 años"],
      "A partir de la edad de SESENTA y CINCO (65) años se reducirá la vigencia",
      keys=["65 años", "60 años", "70 años", "75 años"]),
    f(DOC_NAC, "Art. 14", "Licencias",
      "¿Qué examen comprende las constancias de aptitud física, visual, auditiva y psíquica?",
      ["El examen médico psicofísico", "El examen teórico de conocimientos", "El examen práctico de idoneidad conductiva", "El curso de educación vial"],
      "Un examen médico psicofísico que comprenderá: una constancia de aptitud física",
      keys=["examen médico psicofísico", "examen teórico de conocimientos", "examen práctico de idoneidad conductiva", "curso de educación vial"]),
    f(DOC_NAC, "Art. 14", "Licencias",
      "Para la licencia profesional de personas con discapacidad, ¿qué antigüedad de habilitación particular se exige?",
      ["Dos años", "Un año", "Tres años", "Cinco años"],
      "se requerirá poseer la habilitación para conducir vehículos particulares con una antigüedad de DOS (2) años",
      keys=["dos (2) años", "un año", "tres años", "cinco años"]),
    f(DOC_NAC, "Art. 15", "Licencias",
      "¿Qué dato sanitario debe contener la licencia de conducir?",
      ["Grupo y factor sanguíneo", "Peso y altura", "Presión arterial", "Antecedentes de vacunación"],
      "Grupo y factor sanguíneo del titular",
      keys=["grupo y factor sanguíneo", "peso y altura", "presión arterial", "antecedentes de vacunación"]),
    f(DOC_NAC, "Art. 15", "Licencias",
      "¿Qué puede hacer constar el titular en su licencia respecto de la donación de órganos?",
      ["Su voluntad de ser donante de órganos en caso de muerte", "La prohibición de donar", "Solo su grupo sanguíneo", "Nada, no se puede consignar"],
      "se hará constar su voluntad de ser donante de órganos en caso de muerte",
      keys=["voluntad de ser donante de órganos", "prohibición de donar", "solo su grupo sanguíneo", "nada, no se puede consignar"]),
    f(DOC_NAC, "Art. 16", "Licencias",
      "¿Qué vehículos habilita la licencia de clase A?",
      ["Ciclomotores, motocicletas y triciclos motorizados", "Automóviles y camionetas", "Camiones sin acoplado", "Ómnibus y transporte de pasajeros"],
      "Clase A) Para ciclomotores, motocicletas y triciclos motorizados",
      keys=["ciclomotores, motocicletas y triciclos motorizados", "automóviles y camionetas", "camiones sin acoplado", "ómnibus y transporte de pasajeros"]),
    f(DOC_NAC, "Art. 16", "Licencias",
      "Para conducir motocicletas de más de 150 cc, ¿qué habilitación previa se exige como regla general?",
      ["Dos años de habilitación para motos de menor potencia", "Seis meses de habilitación para motos de menor potencia", "Un año de habilitación para motos de menor potencia", "Tres años de habilitación para motos de menor potencia"],
      "se debe haber tenido previamente por dos años habilitación para motos de menor potencia",
      keys=["por dos años habilitación para motos de menor potencia", "seis meses de habilitación", "un año de habilitación", "tres años de habilitación"]),
    f(DOC_NAC, "Art. 16", "Licencias",
      "¿Hasta qué peso puede tener el acoplado para quedar comprendido en la clase B?",
      ["Hasta 750 kilogramos", "Hasta 500 kilogramos", "Hasta 1.000 kilogramos", "Hasta 3.500 kilogramos"],
      "con acoplado de hasta 750 kilogramos de peso",
      keys=["hasta 750 kilogramos", "hasta 500 kilogramos", "hasta 1.000 kilogramos", "hasta 3.500 kilogramos"]),
    f(DOC_NAC, "Art. 16", "Licencias",
      "¿Qué habilita la licencia de clase C?",
      ["Camiones sin acoplado y los comprendidos en la clase B", "Solo motocicletas", "Transporte de pasajeros", "Maquinaria agrícola"],
      "Clase C) Para camiones sin acoplado y los comprendidos en la clase B",
      keys=["camiones sin acoplado", "solo motocicletas", "transporte de pasajeros", "maquinaria agrícola"]),
    f(DOC_NAC, "Art. 16", "Licencias",
      "¿Qué comprende la licencia de clase D?",
      ["Transporte de pasajeros, emergencia, seguridad y clases B o C", "Solo camiones articulados", "Solo tractores agrícolas", "Solo automóviles particulares"],
      "Clase D) Para los destinados al servicio del transporte de pasajeros, emergencia, seguridad",
      keys=["transporte de pasajeros, emergencia, seguridad", "solo camiones articulados", "solo tractores agrícolas", "solo automóviles particulares"]),
    f(DOC_NAC, "Art. 16", "Licencias",
      "¿Qué habilita la licencia de clase F?",
      ["Automotores especialmente adaptados para discapacitados", "Tractores agrícolas", "Camiones con acoplado", "Transporte de escolares"],
      "Clase F) Para automotores especialmente adaptados para discapacitados",
      keys=["automotores especialmente adaptados para discapacitados", "tractores agrícolas", "camiones con acoplado", "transporte de escolares"]),
    f(DOC_NAC, "Art. 16", "Licencias",
      "¿Qué habilita la licencia de clase G?",
      ["Tractores agrícolas y maquinaria especial agrícola", "Automóviles y camionetas", "Motocicletas de más de 150 cc", "Ómnibus de larga distancia"],
      "Clase G) Para tractores agrícolas y maquinaria especial agrícola",
      keys=["tractores agrícolas y maquinaria especial agrícola", "automóviles y camionetas", "motocicletas de más de 150 cc", "ómnibus de larga distancia"]),
    f(DOC_NAC, "Art. 17", "Licencias",
      "¿Quién debe autorizar a un menor de edad para solicitar la licencia?",
      ["Su representante legal", "Un amigo mayor de edad", "El instructor de la escuela de conducir", "La autoridad policial"],
      "deben ser autorizados por su representante legal",
      keys=["representante legal", "amigo mayor de edad", "instructor de la escuela", "autoridad policial"]),
    f(DOC_NAC, "Art. 18", "Licencias",
      "¿A los cuántos días caduca la licencia si no se denuncia un cambio de datos?",
      ["A los 90 días", "A los 30 días", "A los 60 días", "A los 180 días"],
      "La licencia caduca a los 90 días de producido el cambio no denunciado",
      keys=["90 días", "30 días", "60 días", "180 días"]),
    f(DOC_NAC, "Art. 20", "Licencias",
      "Para obtener por primera vez una licencia profesional, ¿qué licencia previa se exige y con qué antigüedad?",
      ["Clase B, al menos un año antes", "Clase A, al menos seis meses antes", "Clase C, al menos dos años antes", "Clase D, al menos un año antes"],
      "deberán haber obtenido la de clase B, al menos un año antes",
      keys=["clase b, al menos un año antes", "clase a, al menos seis meses antes", "clase c, al menos dos años antes", "clase d, al menos un año antes"]),
    f(DOC_NAC, "Art. 20", "Licencias",
      "¿A partir de qué edad no puede otorgarse por primera vez una licencia profesional?",
      ["Más de 65 años", "Más de 60 años", "Más de 70 años", "Más de 55 años"],
      "No puede otorgarse licencia profesional por primera vez a personas con más de sesenta y cinco años",
      keys=["más de 65 años", "más de 60 años", "más de 70 años", "más de 55 años"]),

    # Condiciones de seguridad y equipamiento (arts. 29 a 34)
    f(DOC_NAC, "Art. 29", "Seguridad del vehículo",
      "¿Qué características debe tener el sistema de frenado de todo vehículo?",
      ["Permanente, seguro y eficaz", "Solo eficaz en día seco", "Opcional en vehículos livianos", "Solo para el eje delantero"],
      "Sistema de frenado, permanente, seguro y eficaz",
      keys=["permanente, seguro y eficaz", "solo eficaz en día seco", "opcional en vehículos livianos", "solo para el eje delantero"]),
    f(DOC_NAC, "Art. 29", "Seguridad del vehículo",
      "¿Qué debe atenuar el sistema de suspensión?",
      ["Los efectos de las irregularidades de la vía", "Solo el ruido del motor", "La temperatura del habitáculo", "El desgaste de las luces"],
      "Sistema de suspensión, que atenúe los efectos de las irregularidades de la vía",
      keys=["efectos de las irregularidades de la vía", "solo el ruido del motor", "la temperatura del habitáculo", "el desgaste de las luces"]),
    f(DOC_NAC, "Art. 30", "Seguridad del vehículo",
      "¿Qué dispositivo de seguridad exige la Ley 24.449 para las plazas y vehículos que determine la reglamentación?",
      ["Correajes y cabezales normalizados", "Airbag para todos los ocupantes", "Cámara de reversa", "Sensor de lluvia"],
      "Correajes y cabezales normalizados o dispositivos que los reemplacen",
      keys=["correajes y cabezales normalizados", "airbag para todos los ocupantes", "cámara de reversa", "sensor de lluvia"]),
    f(DOC_NAC, "Art. 30", "Seguridad del vehículo",
      "¿Qué sistema debe impedir que los niños abran las puertas traseras?",
      ["La traba de seguridad para niños en puertas traseras", "El cierre centralizado de puertas", "La alarma antirrobo", "El freno de estacionamiento"],
      "Traba de seguridad para niños en puertas traseras",
      keys=["traba de seguridad para niños en puertas traseras", "cierre centralizado de puertas", "alarma antirrobo", "freno de estacionamiento"]),
    f(DOC_NAC, "Art. 31", "Luces",
      "¿De qué color deben ser las luces de posición traseras?",
      ["Rojas", "Blancas", "Amarillas", "Azules"],
      "Traseras de color rojo",
      keys=["rojo", "blanca", "amarilla", "azul"]),
    f(DOC_NAC, "Art. 31", "Luces",
      "¿De qué color deben ser las luces de giro?",
      ["Amarillas, delante y atrás", "Rojas, solo atrás", "Blancas, solo adelante", "Verdes en ambos lados"],
      "Luces de giro: intermitentes de color amarillo delante y atrás",
      keys=["amarillo delante y atrás", "rojas, solo atrás", "blancas, solo adelante", "verdes en ambos lados"]),
    f(DOC_NAC, "Art. 31", "Luces",
      "¿De qué color es la luz de retroceso?",
      ["Blanca", "Roja", "Amarilla", "Azul"],
      "Luz de retroceso blanca",
      keys=["blanca", "roja", "amarilla", "azul"]),
    f(DOC_NAC, "Art. 32", "Luces",
      "¿Qué color de balizas deben usar las ambulancias y similares?",
      ["Verdes intermitentes", "Rojas intermitentes", "Azules intermitentes", "Amarillas intermitentes"],
      "Las ambulancias y similares: balizas verdes intermitentes",
      keys=["verdes intermitentes", "rojas intermitentes", "azules intermitentes", "amarillas intermitentes"]),
    f(DOC_NAC, "Art. 32", "Luces",
      "¿Qué color de balizas corresponde a los vehículos policiales y de seguridad?",
      ["Azules intermitentes", "Rojas intermitentes", "Verdes intermitentes", "Amarillas intermitentes"],
      "Los vehículos policiales y de seguridad: balizas azules intermitentes",
      keys=["azules intermitentes", "rojas intermitentes", "verdes intermitentes", "amarillas intermitentes"]),
    f(DOC_NAC, "Art. 32", "Luces",
      "¿Qué color de balizas deben usar los vehículos de bomberos y urgencias?",
      ["Rojas intermitentes", "Azules intermitentes", "Verdes intermitentes", "Amarillas intermitentes"],
      "Los vehículos de bomberos y servicios de apuntalamiento, explosivos u otros de urgencia: balizas rojas intermitentes",
      keys=["rojas intermitentes", "azules intermitentes", "verdes intermitentes", "amarillas intermitentes"]),
    f(DOC_NAC, "Art. 34", "Seguridad del vehículo",
      "¿A qué revisión están sujetos todos los vehículos automotores, acoplados y semirremolques?",
      ["A la revisión técnica periódica", "A una revisión solo al comprarlos", "A revisión únicamente si hay accidente", "A ninguna revisión obligatoria"],
      "están sujetos a la revisión técnica periódica",
      keys=["revisión técnica periódica", "revisión solo al comprarlos", "revisión únicamente si hay accidente", "ninguna revisión obligatoria"]),

    # Documentación, peatones y requisitos (arts. 37 a 40 bis)
    f(DOC_NAC, "Art. 37", "Documentación y requisitos",
      "¿Qué debe hacer la autoridad con la documentación exhibida al solo requerimiento?",
      ["Devolverla inmediatamente de verificada", "Retenerla siempre por 24 horas", "Quedarse con la licencia", "Remitirla al registro sin devolverla"],
      "la que debe ser devuelta inmediatamente de verificada",
      keys=["devuelta inmediatamente de verificada", "retenerla siempre por 24 horas", "quedarse con la licencia", "remitirla al registro sin devolverla"]),
    f(DOC_NAC, "Art. 38", "Peatones",
      "En zona rural sin sendas, ¿por dónde deben transitar los peatones?",
      ["Por la banquina en sentido contrario al tránsito del carril adyacente", "Por la banquina en el mismo sentido del tránsito", "Por el centro de la calzada", "Por la senda peatonal"],
      "transitarán por la banquina en sentido contrario al tránsito del carril adyacente",
      keys=["banquina en sentido contrario al tránsito del carril adyacente", "banquina en el mismo sentido", "centro de la calzada", "senda peatonal"]),
    f(DOC_NAC, "Art. 38", "Peatones",
      "¿Qué elementos deben portar los peatones durante la noche en zona rural?",
      ["Brazaletes u otros elementos retrorreflectivos", "Una linterna roja obligatoria", "Casco y chaleco antibalas", "Nada en particular"],
      "Durante la noche portarán brazaletes u otros elementos retrorreflectivos",
      keys=["brazaletes u otros elementos retrorreflectivos", "linterna roja obligatoria", "casco y chaleco antibalas", "nada en particular"]),
    f(DOC_NAC, "Art. 40", "Documentación y requisitos",
      "¿Qué documentación debe llevar consigo el conductor para circular?",
      ["Licencia, cédula de identificación y comprobante de seguro", "Solo la licencia de conducir", "Solo el DNI y la cédula verde", "Licencia y factura de compra"],
      "Que su conductor esté habilitado para conducir ese tipo de vehículo y que lleve consigo la licencia correspondiente",
      keys=["licencia correspondiente", "solo la licencia de conducir", "solo el dni", "factura de compra"]),
    f(DOC_NAC, "Art. 40", "Documentación y requisitos",
      "¿Qué vehículos están exceptuados de llevar matafuego y balizas portátiles?",
      ["Las motocicletas", "Los automóviles", "Las camionetas", "Los camiones"],
      "Que posea matafuego y balizas portátiles normalizados, excepto las motocicletas",
      keys=["excepto las motocicletas", "los automóviles", "las camionetas", "los camiones"]),
    f(DOC_NAC, "Art. 40", "Documentación y requisitos",
      "¿Qué exige la Ley 24.449 respecto de los menores de 10 años en un automotor?",
      ["Deben viajar en el asiento trasero", "Deben viajar en el asiento delantero", "Pueden viajar en cualquier asiento", "No pueden viajar en automotor"],
      "Los menores de 10 años deben viajar en el asiento trasero",
      keys=["menores de 10 años deben viajar en el asiento trasero", "asiento delantero", "cualquier asiento", "no pueden viajar"]),
    f(DOC_NAC, "Art. 40", "Documentación y requisitos",
      "¿Quiénes deben usar casco normalizado en una motocicleta?",
      ["Todos sus ocupantes", "Solo el conductor", "Solo el acompañante", "Nadie, si la moto es de baja cilindrada"],
      "sus ocupantes lleven puestos cascos normalizados",
      keys=["sus ocupantes lleven puestos cascos normalizados", "solo el conductor", "solo el acompañante", "nadie"]),
    f(DOC_NAC, "Art. 40 bis", "Bicicletas",
      "¿Qué espejos debe tener una bicicleta para circular según la Ley 24.449?",
      ["Espejos retrovisores en ambos lados", "Solo un espejo izquierdo", "Ningún espejo", "Un espejo central"],
      "Espejos retrovisores en ambos lados",
      keys=["espejos retrovisores en ambos lados", "solo un espejo izquierdo", "ningún espejo", "un espejo central"]),
    f(DOC_NAC, "Art. 40 bis", "Bicicletas",
      "¿Qué debe usar el conductor de bicicleta según el art. 40 bis?",
      ["Casco protector", "Cinturón de seguridad", "Chaleco antibalas", "Guantes y rodilleras"],
      "Que el conductor lleve puesto un casco protector",
      keys=["casco protector", "cinturón de seguridad", "chaleco antibalas", "guantes y rodilleras"]),
    f(DOC_NAC, "Art. 40 bis", "Bicicletas",
      "¿Qué elementos de aviso debe tener una bicicleta?",
      ["Timbre, bocina o similar", "Sirena de emergencia", "Bocina de aire comprimido", "Solo luces intermitentes"],
      "Timbre, bocina o similar",
      keys=["timbre, bocina o similar", "sirena de emergencia", "bocina de aire comprimido", "solo luces intermitentes"]),
    f(DOC_NAC, "Art. 40 bis", "Bicicletas",
      "¿Cuántos ocupantes puede llevar una bicicleta, salvo el transporte de un niño o una carga?",
      ["Solo el conductor", "Dos personas adultas", "Tres personas", "No hay límite"],
      "Que el conductor sea su único ocupante con la excepción del transporte de una carga, o de un niño",
      keys=["conductor sea su único ocupante", "dos personas adultas", "tres personas", "no hay límite"]),

    # Prioridades, adelantamiento, giros y semáforos (arts. 41 a 46)
    f(DOC_NAC, "Art. 41", "Prioridades de paso",
      "En una encrucijada sin señalización, ¿a quién debe ceder el paso todo conductor?",
      ["Al que cruza desde su derecha", "Al que viene por su izquierda", "Al vehículo de mayor porte", "Al que circula a mayor velocidad"],
      "Todo conductor debe ceder siempre el paso en las encrucijadas al que cruza desde su derecha",
      keys=["desde su derecha", "por su izquierda", "de mayor porte", "a mayor velocidad"]),
    f(DOC_NAC, "Art. 41", "Prioridades de paso",
      "En una cuesta estrecha, ¿quién debe retroceder como regla general?",
      ["El que desciende", "El que asciende", "El de mayor porte", "El que remolca un acoplado"],
      "En las cuestas estrechas debe retroceder el que desciende",
      keys=["retroceder el que desciende", "retroceder el que asciende", "de mayor porte", "remolca un acoplado"]),
    f(DOC_NAC, "Art. 41", "Prioridades de paso",
      "La prioridad del que viene por la derecha se pierde ante los vehículos que circulan por una semiautopista. ¿Qué debe hacerse antes de ingresar o cruzarla?",
      ["Detener siempre la marcha", "Acelerar para cruzar", "Tocar bocina y seguir", "Solo reducir la velocidad"],
      "Los vehículos que circulan por una semiautopista. Antes de ingresar o cruzarla se debe siempre detener la marcha",
      keys=["detener la marcha", "acelerar para cruzar", "tocar bocina y seguir", "solo reducir la velocidad"]),
    f(DOC_NAC, "Art. 41", "Prioridades de paso",
      "Si se dan juntas varias excepciones a la prioridad de la derecha, ¿cómo se determina la prioridad?",
      ["Según el orden del artículo 41", "Por sorteo entre los conductores", "Por el tamaño de los vehículos", "Por quien llegó primero"],
      "Si se dan juntas varias excepciones, la prioridad es según el orden de este artículo",
      keys=["según el orden de este artículo", "por sorteo", "por el tamaño de los vehículos", "por quien llegó primero"]),
    f(DOC_NAC, "Art. 42", "Adelantamiento y giros",
      "¿Por qué lado debe realizarse el adelantamiento a otro vehículo?",
      ["Por la izquierda", "Por la derecha", "Por la banquina", "Por cualquier lado"],
      "El adelantamiento a otro vehículo debe hacerse por la izquierda",
      keys=["por la izquierda", "por la derecha", "por la banquina", "por cualquier lado"]),
    f(DOC_NAC, "Art. 42", "Adelantamiento y giros",
      "¿En cuál de estos casos se permite excepcionalmente adelantar por la derecha?",
      ["Cuando el vehículo de adelante indicó que girará o se detendrá a su izquierda",
       "Cuando el vehículo de adelante circula despacio", "Cuando se aproxima una curva",
       "Siempre que haya espacio suficiente"],
      "Excepcionalmente se puede adelantar por la derecha cuando: 1. El anterior ha indicado su intención de girar o de detenerse a su izquierda",
      keys=["ha indicado su intención de girar o de detenerse a su izquierda", "circula despacio", "se aproxima una curva", "haya espacio suficiente"]),
    f(DOC_NAC, "Art. 42", "Adelantamiento y giros",
      "¿Dónde NO se debe iniciar una maniobra de adelantamiento?",
      ["En una encrucijada, curva, puente o cima", "En una recta con visibilidad", "En una autopista", "En un carril de sobrepaso"],
      "no iniciar la maniobra si se aproxima a una encrucijada, curva, puente, cima de la vía o lugar peligroso",
      keys=["encrucijada, curva, puente, cima", "recta con visibilidad", "autopista", "carril de sobrepaso"]),
    f(DOC_NAC, "Art. 42", "Adelantamiento y giros",
      "¿Cómo se advierte al vehículo que se va a sobrepasar en zona rural?",
      ["Con destellos de luces frontales o bocina", "Solo con la luz de giro derecha", "Con las balizas de emergencia", "No se debe advertir"],
      "por medio de destellos de las luces frontales o la bocina en zona rural",
      keys=["destellos de las luces frontales o la bocina", "luz de giro derecha", "balizas de emergencia", "no se debe advertir"]),
    f(DOC_NAC, "Art. 43", "Adelantamiento y giros",
      "¿Con cuánta antelación debe circularse por el costado más próximo al giro?",
      ["Desde treinta metros antes", "Desde diez metros antes", "Desde cincuenta metros antes", "Desde cien metros antes"],
      "Circular desde treinta metros antes por el costado más próximo al giro",
      keys=["treinta metros antes", "diez metros antes", "cincuenta metros antes", "cien metros antes"]),
    f(DOC_NAC, "Art. 43", "Prioridades de paso",
      "En una rotonda, ¿quién tiene prioridad de paso?",
      ["El que circula por ella", "El que viene por la izquierda", "El que viene por la derecha", "El vehículo de mayor porte"],
      "Tiene prioridad de paso el que circula por ella sobre el que intenta ingresar",
      keys=["el que circula por ella", "el que viene por la izquierda", "el que viene por la derecha", "el vehículo de mayor porte"]),
    f(DOC_NAC, "Art. 44", "Semáforos",
      "Con luz amarilla, ¿qué debe hacer el conductor?",
      ["Detenerse si estima que no alcanzará a transponer la encrucijada antes de la roja",
       "Acelerar para cruzar", "Detenerse siempre, aunque ya esté cruzando", "Continuar sin mirar"],
      "Con luz amarilla, detenerse si se estima que no se alcanzará a transponer la encrucijada antes de la roja",
      keys=["detenerse si se estima que no se alcanzará", "acelerar para cruzar", "detenerse siempre", "continuar sin mirar"]),
    f(DOC_NAC, "Art. 44", "Semáforos",
      "¿Qué indica una luz intermitente roja y cómo se debe actuar?",
      ["Cruce peligroso: detener la marcha y reiniciarla solo sin riesgo",
       "Cruce riesgoso: cruzar con precaución sin detenerse", "Permite avanzar siempre",
       "El semáforo está fuera de servicio: acelerar"],
      "Con luz intermitente roja, que advierte la presencia de cruce peligroso, detener la marcha y sólo reiniciarla cuando se observe que no existe riesgo alguno",
      keys=["detener la marcha y sólo reiniciarla cuando se observe que no existe riesgo", "cruzar con precaución sin detenerse", "permite avanzar siempre", "acelerar"]),
    f(DOC_NAC, "Art. 44", "Semáforos",
      "En una vía de doble mano, ¿cuándo se puede girar a la izquierda?",
      ["Solo si una señal lo permite", "Siempre, con la luz de giro", "Nunca, en ningún caso", "Solo si no viene ningún vehículo"],
      "En vías de doble mano no se debe girar a la izquierda salvo señal que lo permita",
      keys=["salvo señal que lo permita", "siempre, con la luz de giro", "nunca, en ningún caso", "no viene ningún vehículo"]),
    f(DOC_NAC, "Art. 45", "Reglas de circulación",
      "En una vía multicarril, ¿por dónde se debe circular?",
      ["Permanenciendo en un mismo carril y por el centro de éste", "Cambiando de carril constantemente",
       "Por la banquina", "Por el carril izquierdo siempre"],
      "Se debe circular permaneciendo en un mismo carril y por el centro de éste",
      keys=["permaneciendo en un mismo carril y por el centro", "cambiando de carril constantemente", "por la banquina", "por el carril izquierdo siempre"]),
    f(DOC_NAC, "Art. 45", "Reglas de circulación",
      "Los vehículos de pasajeros y de carga (salvo automóviles y camionetas), ¿por qué carril deben circular?",
      ["Por el carril derecho", "Por el carril izquierdo", "Por cualquier carril", "Por el carril central"],
      "deben circular únicamente por el carril derecho",
      keys=["carril derecho", "carril izquierdo", "cualquier carril", "carril central"]),
    f(DOC_NAC, "Art. 46", "Reglas de circulación",
      "¿Para qué se utiliza el carril extremo izquierdo en una autopista?",
      ["Para la máxima velocidad admitida y las maniobras de adelantamiento",
       "Para estacionar y descender pasajeros", "Para circular siempre a baja velocidad",
       "Para el tránsito de peatones"],
      "El carril extremo izquierdo se utilizará para el desplazamiento a la máxima velocidad admitida por la vía y a maniobras de adelantamiento",
      keys=["máxima velocidad admitida por la vía y a maniobras de adelantamiento", "estacionar y descender pasajeros", "circular siempre a baja velocidad", "tránsito de peatones"]),
    f(DOC_NAC, "Art. 46", "Reglas de circulación",
      "¿Quiénes no pueden circular por una autopista?",
      ["Peatones, ciclomotores y maquinaria especial, entre otros", "Solo los peatones",
       "Solo las motocicletas", "Nadie, todos pueden circular"],
      "No pueden circular peatones, vehículos propulsados por el conductor, vehículos de tracción a sangre, ciclomotores y maquinaria especial",
      keys=["no pueden circular peatones", "solo los peatones", "solo las motocicletas", "nadie, todos pueden circular"]),
    f(DOC_NAC, "Art. 46", "Reglas de circulación",
      "¿Dónde se puede estacionar o detenerse en una autopista?",
      ["Solo en las dársenas construidas al efecto", "En la banquina en cualquier momento",
       "En el carril derecho", "En cualquier lugar con balizas"],
      "salvo en las dársenas construidas al efecto si las hubiere",
      keys=["dársenas construidas al efecto", "banquina en cualquier momento", "carril derecho", "cualquier lugar con balizas"]),

    # Luces y prohibiciones (arts. 47 y 48)
    f(DOC_NAC, "Art. 47", "Luces",
      "En rutas nacionales, ¿cuándo deben permanecer encendidas las luces bajas o diurnas?",
      ["Tanto de día como de noche", "Solo de noche", "Solo con niebla o lluvia", "Solo al atardecer"],
      "mientras el vehículo transite por rutas nacionales, las luces bajas o las luces diurnas permanecerán encendidas, tanto de día como de noche",
      keys=["tanto de día como de noche", "solo de noche", "solo con niebla", "solo al atardecer"]),
    f(DOC_NAC, "Art. 47", "Luces",
      "¿Cuándo es obligatorio el uso de luz alta?",
      ["En zona rural y autopistas cuando la luz natural sea insuficiente",
       "En toda zona urbana durante la noche", "Solo al cruzar un semáforo",
       "Nunca, está prohibida"],
      "Luz alta: su uso obligatorio sólo en zona rural y autopistas siempre y cuando la luz natural sea insuficiente",
      keys=["zona rural y autopistas", "toda zona urbana", "cruzar un semáforo", "nunca"]),
    f(DOC_NAC, "Art. 47", "Luces",
      "¿Para qué deben usarse las luces intermitentes de emergencia?",
      ["Para indicar detención en peajes, zonas peligrosas o maniobras riesgosas",
       "Para estacionar en doble fila", "Para circular más rápido", "Para saludar a otros conductores"],
      "Luces intermitentes de emergencias: deben usarse para indicar la detención en estaciones de peaje, zonas peligrosas o en la ejecución de maniobras riesgosas",
      keys=["detención en estaciones de peaje, zonas peligrosas o en la ejecución de maniobras riesgosas", "estacionar en doble fila", "circular más rápido", "saludar a otros conductores"]),
    f(DOC_NAC, "Art. 48", "Alcohol y seguridad",
      "¿Qué alcoholemia se toleraba en el texto original del art. 48 para conducir cualquier vehículo?",
      ["Hasta 500 miligramos por litro de sangre", "Hasta 200 miligramos por litro de sangre",
       "Cero miligramos por litro de sangre", "Hasta 800 miligramos por litro de sangre"],
      "Conducir cualquier tipo de vehículos con una alcoholemia superior a 500 miligramos por litro de sangre",
      keys=["500 miligramos por litro de sangre", "200 miligramos por litro de sangre", "cero miligramos por litro de sangre", "800 miligramos por litro de sangre"]),
    f(DOC_NAC, "Art. 48", "Alcohol y seguridad",
      "En el texto original del art. 48, ¿qué alcoholemia se toleraba para motocicletas o ciclomotores?",
      ["Hasta 200 miligramos por litro de sangre", "Hasta 500 miligramos por litro de sangre",
       "Cero miligramos por litro de sangre", "Hasta 800 miligramos por litro de sangre"],
      "Para quienes conduzcan motocicletas o ciclomotores queda prohibido hacerlo con una alcoholemia superior a 200 miligramos por litro de sangre",
      keys=["200 miligramos por litro de sangre", "500 miligramos por litro de sangre", "cero miligramos por litro de sangre", "800 miligramos por litro de sangre"]),
    f(DOC_NAC, "Art. 48", "Alcohol y seguridad",
      "Para vehículos de transporte de menores y de carga, ¿qué alcoholemia se permite en el texto original del art. 48?",
      ["Ninguna concentración", "Hasta 200 miligramos por litro", "Hasta 500 miligramos por litro", "Hasta 800 miligramos por litro"],
      "Para vehículos destinados al transporte de pasajeros de menores y de carga, queda prohibido hacerlo cualquiera sea la concentración por litro de sangre",
      keys=["cualquiera sea la concentración", "hasta 200 miligramos", "hasta 500 miligramos", "hasta 800 miligramos"]),
    f(DOC_NAC, "Art. 48", "Reglas de circulación",
      "¿En qué casos se permite circular marcha atrás?",
      ["Para estacionar, egresar de un garage o de una calle sin salida", "En cualquier encrucijada",
       "Para adelantar en una curva", "Siempre que no haya peatones"],
      "Circular marcha atrás, excepto para estacionar, egresar de un garage o de una calle sin salida",
      keys=["estacionar, egresar de un garage o de una calle sin salida", "cualquier encrucijada", "adelantar en una curva", "siempre que no haya peatones"]),
    f(DOC_NAC, "Art. 48", "Reglas de circulación",
      "¿Qué edad deben tener como mínimo los conductores de ciclomotores para poder circular en zonas céntricas, de gran concentración o vías rápidas?",
      ["18 años", "16 años", "17 años", "21 años"],
      "A los menores de 18 años conducir ciclomotores en zonas céntricas, de gran concentración de vehículos o vías rápidas",
      keys=["menores de 18 años", "16 años", "17 años", "21 años"]),

    # Estacionamiento y velocidad (arts. 49 a 52)
    f(DOC_NAC, "Art. 49", "Estacionamiento",
      "¿Qué espacio mínimo debe dejarse entre vehículos al estacionar paralelamente al cordón?",
      ["50 centímetros", "30 centímetros", "1 metro", "2 metros"],
      "dejando entre vehículos un espacio no inferior a 50 cm",
      keys=["50 cm", "30 cm", "1 metro", "2 metros"]),
    f(DOC_NAC, "Art. 49", "Estacionamiento",
      "¿Cuántos metros antes y después de una parada del transporte de pasajeros está prohibido estacionar?",
      ["Diez metros", "Cinco metros", "Veinte metros", "Cincuenta metros"],
      "en los diez metros anteriores y posteriores a la parada del transporte de pasajeros",
      keys=["diez metros", "cinco metros", "veinte metros", "cincuenta metros"]),
    f(DOC_NAC, "Art. 49", "Estacionamiento",
      "¿Cuál es el período máximo de estacionamiento en un mismo lugar, salvo el lapso que fije la autoridad local?",
      ["Cinco días", "Diez días", "Quince días", "Treinta días"],
      "Por un período mayor de cinco días o del lapso que fije la autoridad local",
      keys=["cinco días", "diez días", "quince días", "treinta días"]),
    f(DOC_NAC, "Art. 49", "Estacionamiento",
      "¿A qué distancia de la puerta de hospitales y escuelas está prohibido estacionar?",
      ["Hasta diez metros a cada lado", "Hasta cinco metros a cada lado", "Hasta veinte metros a cada lado", "No está prohibido"],
      "Frente a la puerta de hospitales, escuelas y otros servicios públicos, hasta diez metros a cada lado",
      keys=["hasta diez metros a cada lado", "hasta cinco metros a cada lado", "hasta veinte metros a cada lado", "no está prohibido"]),
    f(DOC_NAC, "Art. 50", "Velocidades",
      "¿A qué debe ajustarse siempre la velocidad según el art. 50?",
      ["A tener el total dominio del vehículo y no entorpecer la circulación", "Solo al límite máximo de la vía",
       "A la velocidad del vehículo de adelante", "A la potencia del motor"],
      "tenga siempre el total dominio de su vehículo y no entorpezca la circulación",
      keys=["total dominio de su vehículo y no entorpezca la circulación", "solo al límite máximo", "velocidad del vehículo de adelante", "potencia del motor"]),
    f(DOC_NAC, "Art. 51", "Velocidades",
      "En zona urbana, ¿cuál es la velocidad máxima en las calles salvo señalización en contrario?",
      ["40 km/h", "30 km/h", "50 km/h", "60 km/h"],
      "En calles: 40 km/h",
      keys=["40 km/h", "30 km/h", "50 km/h", "60 km/h"]),
    f(DOC_NAC, "Art. 51", "Velocidades",
      "¿Cuál es la velocidad máxima permitida en las avenidas de zona urbana?",
      ["60 km/h", "40 km/h", "50 km/h", "80 km/h"],
      "En avenidas: 60 km/h",
      keys=["60 km/h", "40 km/h", "50 km/h", "80 km/h"]),
    f(DOC_NAC, "Art. 51", "Velocidades",
      "En zona rural, ¿cuál es el límite máximo para motocicletas, automóviles y camionetas?",
      ["110 km/h", "90 km/h", "100 km/h", "130 km/h"],
      "Para motocicletas, automóviles y camionetas: 110 km/h",
      keys=["110 km/h", "90 km/h", "100 km/h", "130 km/h"]),
    f(DOC_NAC, "Art. 51", "Velocidades",
      "En zona rural, ¿cuál es el límite máximo para microbús, ómnibus y casas rodantes motorizadas?",
      ["90 km/h", "80 km/h", "100 km/h", "110 km/h"],
      "Para microbús, ómnibus y casas rodantes motorizadas: 90 km/h",
      keys=["90 km/h", "80 km/h", "100 km/h", "110 km/h"]),
    f(DOC_NAC, "Art. 51", "Velocidades",
      "En zona rural, ¿cuál es el límite máximo para camiones y automotores con casa rodante acoplada?",
      ["80 km/h", "90 km/h", "100 km/h", "110 km/h"],
      "Para camiones y automotores con casa rodante acoplada: 80 km/h",
      keys=["80 km/h", "90 km/h", "100 km/h", "110 km/h"]),
    f(DOC_NAC, "Art. 51", "Velocidades",
      "En semiautopistas, ¿qué velocidad máxima pueden alcanzar motocicletas y automóviles?",
      ["120 km/h", "110 km/h", "130 km/h", "100 km/h"],
      "salvo el de 120 km/h para motocicletas y automóviles",
      keys=["120 km/h", "110 km/h", "130 km/h", "100 km/h"]),
    f(DOC_NAC, "Art. 51", "Velocidades",
      "En autopistas, ¿hasta qué velocidad pueden llegar motocicletas y automóviles?",
      ["130 km/h", "110 km/h", "120 km/h", "140 km/h"],
      "podrán llegar hasta 130 km/h",
      keys=["130 km/h", "110 km/h", "120 km/h", "140 km/h"]),
    f(DOC_NAC, "Art. 51", "Velocidades",
      "En autopistas, ¿cuál es el límite máximo para microbús, ómnibus y casas rodantes motorizadas?",
      ["100 km/h", "90 km/h", "110 km/h", "120 km/h"],
      "los del punto 2 que tendrán el máximo de 100 km/h",
      keys=["100 km/h", "90 km/h", "110 km/h", "120 km/h"]),
    f(DOC_NAC, "Art. 51", "Velocidades",
      "En encrucijadas urbanas sin semáforo, ¿qué velocidad precautoria no debe superarse?",
      ["30 km/h", "20 km/h", "40 km/h", "60 km/h"],
      "En las encrucijadas urbanas sin semáforo: la velocidad precautoria, nunca superior a 30 km/h",
      keys=["30 km/h", "20 km/h", "40 km/h", "60 km/h"]),
    f(DOC_NAC, "Art. 51", "Velocidades",
      "En pasos a nivel sin barrera ni semáforos, ¿qué velocidad precautoria no debe superarse?",
      ["20 km/h", "30 km/h", "40 km/h", "10 km/h"],
      "En los pasos a nivel sin barrera ni semáforos: la velocidad precautoria no superior a 20 km/h",
      keys=["20 km/h", "30 km/h", "40 km/h", "10 km/h"]),
    f(DOC_NAC, "Art. 51", "Velocidades",
      "En proximidad de establecimientos escolares, deportivos y de gran afluencia de personas, ¿qué velocidad precautoria rige durante su funcionamiento?",
      ["20 km/h", "30 km/h", "40 km/h", "10 km/h"],
      "velocidad precautoria no mayor a 20 km/h, durante su funcionamiento",
      keys=["20 km/h", "30 km/h", "40 km/h", "10 km/h"]),
    f(DOC_NAC, "Art. 51", "Velocidades",
      "En rutas que atraviesan zonas urbanas, ¿qué límite máximo rige salvo señalización en contrario?",
      ["60 km/h", "40 km/h", "80 km/h", "100 km/h"],
      "En rutas que atraviesen zonas urbanas, 60 km/h",
      keys=["60 km/h", "40 km/h", "80 km/h", "100 km/h"]),
    f(DOC_NAC, "Art. 52", "Velocidades",
      "En zona urbana y autopistas, ¿cuál es el límite mínimo de velocidad?",
      ["La mitad del máximo fijado para cada tipo de vía", "40 km/h siempre", "El máximo fijado", "No hay mínimo"],
      "En zona urbana y autopistas: la mitad del máximo fijado para cada tipo de vía",
      keys=["la mitad del máximo fijado", "40 km/h siempre", "el máximo fijado", "no hay mínimo"]),
    f(DOC_NAC, "Art. 52", "Velocidades",
      "En caminos y semiautopistas, ¿cuál es el límite mínimo de velocidad?",
      ["40 km/h", "30 km/h", "50 km/h", "60 km/h"],
      "En caminos y semiautopistas: 40 km/h",
      keys=["40 km/h", "30 km/h", "50 km/h", "60 km/h"]),

    # Transporte y dimensiones (arts. 53 a 56)
    f(DOC_NAC, "Art. 53", "Transporte",
      "¿Cuál es la antigüedad máxima de las unidades para transporte de sustancias peligrosas y pasajeros?",
      ["Diez años", "Veinte años", "Quince años", "Cinco años"],
      "De diez (10) años para los de sustancias peligrosas y pasajeros",
      keys=["diez (10) años", "veinte años", "quince años", "cinco años"]),
    f(DOC_NAC, "Art. 53", "Transporte",
      "¿Cuál es la antigüedad máxima de las unidades destinadas al transporte de carga?",
      ["Veinte años", "Diez años", "Quince años", "Veinticinco años"],
      "De veinte (20) años para los de carga",
      keys=["veinte (20) años", "diez años", "quince años", "veinticinco años"]),
    f(DOC_NAC, "Art. 54", "Transporte",
      "¿Entre qué horas el transporte público debe permitir ascenso y descenso antes de la encrucijada que el pasajero requiera?",
      ["Entre las 22 y las 6", "Entre las 20 y las 5", "Entre las 23 y las 7", "Entre las 18 y las 22"],
      "Entre las 22 y 6 horas del día siguiente",
      keys=["entre las 22 y 6 horas del día siguiente", "entre las 20 y las 5", "entre las 23 y las 7", "entre las 18 y las 22"]),
    f(DOC_NAC, "Art. 54", "Transporte",
      "¿Cómo debe hacerse la detención del transporte público en toda circunstancia?",
      ["Paralelamente a la acera y junto a ella", "En medio de la calzada", "Sobre la banquina", "En doble fila"],
      "la detención se hará paralelamente a la acera y junto a ella",
      keys=["paralelamente a la acera y junto a ella", "en medio de la calzada", "sobre la banquina", "en doble fila"]),
    f(DOC_NAC, "Art. 55", "Transporte",
      "¿Qué exige la Ley 24.449 para el transporte de escolares o menores de 14 años?",
      ["Extremar la prudencia y, si la cantidad lo requiere, acompañamiento de una persona mayor",
       "Solo reducir la velocidad", "No llevar cinturón de seguridad", "Permitir pasajeros de pie"],
      "debe extremarse la prudencia en la circulación y cuando su cantidad lo requiera serán acompañados por una persona mayor",
      keys=["extremarse la prudencia", "solo reducir la velocidad", "no llevar cinturón", "pasajeros de pie"]),
    f(DOC_NAC, "Art. 55", "Transporte",
      "¿Qué cinturones deben tener los vehículos de transporte escolar?",
      ["Cinturones combinados e inerciales en todos los asientos", "Solo en el asiento del conductor",
       "Solo en la primera fila", "No se exigen cinturones"],
      "Tendrán cinturón de seguridad combinados e inerciales, de uso obligatorio en todos los asientos del vehículo",
      keys=["cinturón de seguridad combinados e inerciales, de uso obligatorio en todos los asientos", "solo en el asiento del conductor", "solo en la primera fila", "no se exigen cinturones"]),
    f(DOC_NAC, "Art. 56", "Transporte",
      "¿Qué ancho máximo pueden tener los vehículos y su carga?",
      ["Dos metros con sesenta centímetros", "Dos metros con cuarenta centímetros",
       "Dos metros con ochenta centímetros", "Tres metros"],
      "Ancho: dos metros con sesenta centímetros",
      keys=["dos metros con sesenta centímetros", "dos metros con cuarenta centímetros", "dos metros con ochenta centímetros", "tres metros"]),
    f(DOC_NAC, "Art. 56", "Transporte",
      "¿Qué altura máxima pueden tener las unidades de transporte de pasajeros?",
      ["Cuatro metros con diez centímetros", "Cuatro metros con treinta centímetros",
       "Tres metros con cincuenta centímetros", "Cinco metros"],
      "cuatro metros con diez centímetros para las unidades afectadas al transporte de pasajeros",
      keys=["cuatro metros con diez centímetros", "cuatro metros con treinta centímetros", "tres metros con cincuenta centímetros", "cinco metros"]),
    f(DOC_NAC, "Art. 56", "Transporte",
      "¿Qué largo máximo puede tener un camión simple?",
      ["13 metros con 20 cm", "15 metros", "18,60 m", "20 m"],
      "Camión simple: 13 metros con 20 cm",
      keys=["13 metros con 20 cm", "15 metros", "18,60 m", "20 m"]),
    f(DOC_NAC, "Art. 56", "Transporte",
      "¿Qué largo máximo puede tener un ómnibus?",
      ["15 metros", "13,20 m", "18,60 m", "20 m"],
      "Ómnibus: 15 m",
      keys=["15 m", "13,20 m", "18,60 m", "20 m"]),

    # Emergencias, accidentes y seguro (arts. 59 a 68)
    f(DOC_NAC, "Art. 59", "Reglas de circulación",
      "Si un vehículo se detiene por caso fortuito o fuerza mayor, ¿cómo debe advertirse a los usuarios?",
      ["Con la inmediata colocación de balizas reglamentarias", "Solo con las luces altas",
       "Con la bocina", "No es necesario advertir"],
      "debe ser advertida a los usuarios de la vía pública al menos con la inmediata colocación de balizas reglamentarias",
      keys=["inmediata colocación de balizas reglamentarias", "solo con las luces altas", "con la bocina", "no es necesario advertir"]),
    f(DOC_NAC, "Art. 61", "Reglas de circulación",
      "¿Qué antigüedad máxima deben tener los vehículos de emergencia?",
      ["15 años", "10 años", "20 años", "25 años"],
      "no excederán los 15 años de antigüedad",
      keys=["15 años", "10 años", "20 años", "25 años"]),
    f(DOC_NAC, "Art. 61", "Reglas de circulación",
      "¿Qué deben usar los vehículos de emergencia para advertir su presencia?",
      ["Balizas distintivas de emergencia y sirena si la urgencia lo requiere",
       "Solo luces altas", "Solo la bocina", "Nada especial"],
      "con sus balizas distintivas de emergencia en funcionamiento y agregando el sonido de una sirena",
      keys=["balizas distintivas de emergencia en funcionamiento y agregando el sonido de una sirena", "solo luces altas", "solo la bocina", "nada especial"]),
    f(DOC_NAC, "Art. 61", "Reglas de circulación",
      "¿Pueden los demás usuarios seguir a un vehículo de emergencia en cumplimiento de su misión?",
      ["No pueden seguirlos", "Sí, para aprovechar el paso", "Solo si van en la misma dirección", "Solo las motocicletas"],
      "y no pueden seguirlos",
      keys=["no pueden seguirlos", "sí, para aprovechar el paso", "solo si van en la misma dirección", "solo las motocicletas"]),
    f(DOC_NAC, "Art. 62", "Reglas de circulación",
      "¿A qué velocidad máxima puede transitar la maquinaria especial por la vía pública?",
      ["30 km/h", "40 km/h", "50 km/h", "60 km/h"],
      "a no más de 30 km/h",
      keys=["30 km/h", "40 km/h", "50 km/h", "60 km/h"]),
    f(DOC_NAC, "Art. 62", "Reglas de circulación",
      "¿A qué distancia mínima debe circular la maquinaria especial del vehículo que la precede?",
      ["Por lo menos cien metros", "Cincuenta metros", "Veinte metros", "Doscientos metros"],
      "a una distancia de por lo menos cien metros del vehículo que la preceda",
      keys=["por lo menos cien metros", "cincuenta metros", "veinte metros", "doscientos metros"]),
    f(DOC_NAC, "Art. 64", "Accidentes",
      "¿A quién se presume responsable de un accidente de tránsito?",
      ["Al que carecía de prioridad de paso o cometió una infracción relacionada con la causa",
       "Siempre al vehículo de mayor porte", "Siempre al peatón", "Al que llegó primero"],
      "Se presume responsable de un accidente al que carecía de prioridad de paso o cometió una infracción relacionada con la causa",
      keys=["carecía de prioridad de paso o cometió una infracción", "vehículo de mayor porte", "siempre al peatón", "al que llegó primero"]),
    f(DOC_NAC, "Art. 64", "Accidentes",
      "¿Qué beneficio tiene el peatón en la apreciación de un accidente?",
      ["El beneficio de la duda y presunciones en su favor", "Ninguno", "Siempre se lo presume culpable", "Solo si va acompañado"],
      "El peatón goza del beneficio de la duda y presunciones en su favor",
      keys=["beneficio de la duda y presunciones en su favor", "ninguno", "siempre se lo presume culpable", "solo si va acompañado"]),
    f(DOC_NAC, "Art. 65", "Accidentes",
      "¿Qué debe hacer inmediatamente un partícipe de un accidente de tránsito?",
      ["Detenerse inmediatamente", "Seguir si no hay heridos", "Tocar bocina y esperar", "Llamar a un familiar"],
      "Es obligatorio para partícipes de un accidente de tránsito: a) Detenerse inmediatamente",
      keys=["detenerse inmediatamente", "seguir si no hay heridos", "tocar bocina y esperar", "llamar a un familiar"]),
    f(DOC_NAC, "Art. 65", "Accidentes",
      "¿Qué datos debe suministrar el partícipe de un accidente a la otra parte y a la autoridad?",
      ["Los de su licencia de conductor y del seguro obligatorio", "Solo su nombre y teléfono",
       "Solo el dominio del vehículo", "Ninguno, si no hay daños"],
      "Suministrar los datos de su licencia de conductor y del seguro obligatorio a la otra parte y a la autoridad interviniente",
      keys=["licencia de conductor y del seguro obligatorio", "solo su nombre y teléfono", "solo el dominio", "ninguno"]),
    f(DOC_NAC, "Art. 68", "Seguro",
      "¿Qué vehículos deben estar cubiertos por seguro obligatorio?",
      ["Automotores, acoplados, semiacoplados y motocicletas", "Solo los automóviles",
       "Solo los vehículos de transporte público", "Solo los camiones"],
      "Todo automotor, acoplado o semiacoplado debe estar cubierto por seguro",
      keys=["automotor, acoplado o semiacoplado", "solo los automóviles", "solo transporte público", "solo los camiones"]),
    f(DOC_NAC, "Art. 68", "Seguro",
      "¿Con qué periodicidad se contrata el seguro obligatorio?",
      ["Anual", "Mensual", "Semestral", "Cada cinco años"],
      "Este seguro obligatorio será anual",
      keys=["anual", "mensual", "semestral", "cada cinco años"]),

    # Procedimiento, faltas y sanciones (arts. 69 a 89)
    f(DOC_NAC, "Art. 69", "Procedimiento",
      "¿Cuál es el plazo mínimo para comparecer ante el juez según la constancia de recepción?",
      ["Cinco días", "Tres días", "Diez días", "Quince días"],
      "el que no será inferior a cinco días",
      keys=["cinco días", "tres días", "diez días", "quince días"]),
    f(DOC_NAC, "Art. 69", "Procedimiento",
      "¿A partir de qué distancia del juzgado se puede remitir el caso al domicilio del imputado?",
      ["Más de 60 kilómetros", "Más de 30 kilómetros", "Más de 100 kilómetros", "Más de 200 kilómetros"],
      "cuando éste se encuentre a más de 60 kilómetros del asiento del juzgado",
      keys=["más de 60 kilómetros", "más de 30 kilómetros", "más de 100 kilómetros", "más de 200 kilómetros"]),
    f(DOC_NAC, "Art. 70", "Procedimiento",
      "¿Cuántas horas por día deben atender, como mínimo, las autoridades de juzgamiento?",
      ["Ocho horas", "Cuatro horas", "Seis horas", "Doce horas"],
      "Atender todos los días durante ocho horas, por lo menos",
      keys=["ocho horas", "cuatro horas", "seis horas", "doce horas"]),
    f(DOC_NAC, "Art. 72", "Procedimiento",
      "¿Cuánto puede durar como máximo la retención de un conductor sorprendido en estado de intoxicación alcohólica?",
      ["Doce horas", "Veinticuatro horas", "Seis horas", "Cuarenta y ocho horas"],
      "Esta retención no deberá exceder de doce horas",
      keys=["doce horas", "veinticuatro horas", "seis horas", "cuarenta y ocho horas"]),
    f(DOC_NAC, "Art. 73", "Alcohol y seguridad",
      "¿Qué ocurre si el conductor se niega a realizarse la prueba de alcoholemia o drogas?",
      ["Constituye una falta, además de la presunta infracción al art. 48",
       "No pasa nada", "Solo se le advierte verbalmente", "Se presume que no consumió"],
      "La negativa a realizar la prueba constituye falta, además de la presunta infracción al inciso a) del artículo 48",
      keys=["constituye falta", "no pasa nada", "solo se le advierte", "se presume que no consumió"]),
    f(DOC_NAC, "Art. 77", "Faltas y sanciones",
      "¿Con qué margen de tolerancia se considera falta la violación de los límites de velocidad?",
      ["Hasta un diez por ciento", "Hasta un veinte por ciento", "Hasta un cinco por ciento", "Sin tolerancia"],
      "con un margen de tolerancia de hasta un DIEZ POR CIENTO (10",
      keys=["diez por ciento", "veinte por ciento", "cinco por ciento", "sin tolerancia"]),
    f(DOC_NAC, "Art. 82", "Faltas y sanciones",
      "¿Dentro de qué plazo se computa la reincidencia en faltas leves?",
      ["Un año", "Dos años", "Seis meses", "Tres años"],
      "dentro de un plazo no superior a un año en faltas leves",
      keys=["plazo no superior a un año en faltas leves", "plazo no superior a dos años en faltas leves", "plazo no superior a seis meses en faltas leves", "plazo no superior a tres años en faltas leves"]),
    f(DOC_NAC, "Art. 82", "Faltas y sanciones",
      "¿Dentro de qué plazo se computa la reincidencia en faltas graves?",
      ["Dos años", "Un año", "Tres años", "Cinco años"],
      "y de dos años en faltas graves",
      keys=["de dos años en faltas graves", "de un año en faltas graves", "de tres años en faltas graves", "de cinco años en faltas graves"]),
    f(DOC_NAC, "Art. 82", "Faltas y sanciones",
      "En caso de primera reincidencia, ¿en cuánto se aumenta la multa?",
      ["En un cuarto", "En un medio", "En tres cuartos", "Se duplica"],
      "Para la primera, en un cuarto",
      keys=["en un cuarto", "en un medio", "en tres cuartos", "se duplica"]),
    f(DOC_NAC, "Art. 83", "Faltas y sanciones",
      "¿Cuáles son las sanciones previstas por la Ley 24.449?",
      ["Arresto, inhabilitación, multa, cursos y decomiso", "Solo multa y arresto",
       "Solo inhabilitación", "Solo apercibimiento"],
      "consisten en: a) Arresto; b) Inhabilitación para conducir vehículos",
      keys=["consisten en: a) arresto; b) inhabilitación para conducir vehículos", "solo multa y arresto", "solo inhabilitación", "solo apercibimiento"]),
    f(DOC_NAC, "Art. 84", "Faltas y sanciones",
      "¿A qué equivale cada unidad fija (UF) de multa?",
      ["Al menor precio de venta al público de un litro de nafta especial",
       "Al salario mínimo vital y móvil", "A un litro de nafta súper", "Al valor del dólar oficial"],
      "cada una de las cuales equivale al menor precio de venta al público de un litro de nafta especial",
      keys=["menor precio de venta al público de un litro de nafta especial", "salario mínimo vital y móvil", "un litro de nafta súper", "valor del dólar oficial"]),
    f(DOC_NAC, "Art. 84", "Faltas y sanciones",
      "¿Cuál es el monto mínimo de multa en UF?",
      ["Cincuenta UF", "Cien UF", "Veinte UF", "Quinientas UF"],
      "desde un mínimo de CINCUENTA (50) UF",
      keys=["cincuenta (50) uf", "cien uf", "veinte uf", "quinientas uf"]),
    f(DOC_NAC, "Art. 84", "Faltas y sanciones",
      "¿Cuál es el monto máximo general de multa en UF?",
      ["Cinco mil UF", "Veinte mil UF", "Diez mil UF", "Mil UF"],
      "hasta un máximo de CINCO MIL (5000) UF",
      keys=["cinco mil (5000) uf", "veinte mil uf", "diez mil uf", "mil uf"]),
    f(DOC_NAC, "Art. 84", "Faltas y sanciones",
      "Para los excesos de velocidad, ¿qué monto máximo de multa puede establecer la reglamentación?",
      ["Veinte mil UF", "Cinco mil UF", "Diez mil UF", "Cincuenta mil UF"],
      "con un monto máximo de VEINTE MIL (20.000) UF",
      keys=["veinte mil (20.000) uf", "cinco mil uf", "diez mil uf", "cincuenta mil uf"]),
    f(DOC_NAC, "Art. 85", "Faltas y sanciones",
      "¿Qué reducción puede obtenerse al abonar la multa con reconocimiento voluntario de la infracción?",
      ["Del cincuenta por ciento", "Del veinticinco por ciento", "Del setenta por ciento", "No hay reducción"],
      "Abonarse con una reducción del CINCUENTA POR CIENTO (50%)",
      keys=["cincuenta por ciento (50%)", "veinticinco por ciento", "setenta por ciento", "no hay reducción"]),
    f(DOC_NAC, "Art. 86", "Faltas y sanciones",
      "¿En cuál de estos casos procede el arresto?",
      ["Por conducir en estado de intoxicación alcohólica o por estupefacientes",
       "Por estacionar en doble fila", "Por no llevar la VTV", "Por circular sin casco"],
      "El arresto procede sólo en los siguientes casos: a) Por conducir en estado de intoxicación alcohólica o por estupefacientes",
      keys=["conducir en estado de intoxicación alcohólica o por estupefacientes", "estacionar en doble fila", "no llevar la vtv", "circular sin casco"]),
    f(DOC_NAC, "Art. 87", "Faltas y sanciones",
      "¿Cuánto puede durar como máximo el arresto por falta, sin concurso ni reincidencia?",
      ["Treinta días", "Sesenta días", "Quince días", "Noventa días"],
      "No debe exceder de treinta días por falta",
      keys=["no debe exceder de treinta días por falta", "no debe exceder de sesenta días por falta", "no debe exceder de quince días por falta", "no debe exceder de noventa días por falta"]),
    f(DOC_NAC, "Art. 87", "Faltas y sanciones",
      "¿A qué distancia máxima del domicilio del infractor puede cumplirse el arresto?",
      ["A no más de sesenta kilómetros", "A no más de treinta kilómetros",
       "A no más de cien kilómetros", "En cualquier lugar del país"],
      "a no más de sesenta kilómetros del domicilio del infractor",
      keys=["no más de sesenta kilómetros", "no más de treinta kilómetros", "no más de cien kilómetros", "cualquier lugar del país"]),
    f(DOC_NAC, "Art. 89", "Faltas y sanciones",
      "¿A los cuántos años prescribe la acción por falta leve?",
      ["Dos años", "Cinco años", "Un año", "Tres años"],
      "A los DOS (2) años para la acción por falta leve",
      keys=["dos (2) años", "cinco años", "un año", "tres años"]),
    f(DOC_NAC, "Art. 89", "Faltas y sanciones",
      "¿A los cuántos años prescribe la acción por falta grave y las sanciones?",
      ["Cinco años", "Dos años", "Tres años", "Diez años"],
      "A los CINCO (5) años para la acción por falta grave y para sanciones",
      keys=["cinco (5) años", "dos años", "tres años", "diez años"]),
]


# ---------------------------------------------------------------------------
# Hechos curados: Ley 27.714 (Argentina Cero Alcohol)
# ---------------------------------------------------------------------------
FACTORES_CERO = [
    f(DOC_CERO, "Art. 1", "Alcohol y seguridad",
      "Tras la Ley 27.714, ¿cuál es la alcoholemia máxima permitida para conducir cualquier tipo de vehículo?",
      ["Cero miligramos por litro de sangre", "500 miligramos por litro de sangre",
       "200 miligramos por litro de sangre", "800 miligramos por litro de sangre"],
      "alcoholemia superior a cero (0) miligramos por litro de sangre",
      keys=["cero (0) miligramos por litro de sangre", "500 miligramos por litro de sangre",
            "200 miligramos por litro de sangre", "800 miligramos por litro de sangre"]),
    f(DOC_CERO, "Art. 1", "Alcohol y seguridad",
      "Además del alcohol, ¿qué no puede haber consumido quien conduce?",
      ["Estupefacientes o medicamentos que disminuyan la aptitud para conducir",
       "Solamente café o bebidas estimulantes",
       "Únicamente alimentos pesados",
       "Solo bebidas energizantes"],
      "habiendo consumido estupefacientes o medicamentos que disminuyan la aptitud para conducir",
      keys=["estupefacientes o medicamentos que disminuyan la aptitud para conducir",
            "solamente cafe o bebidas estimulantes", "unicamente alimentos pesados",
            "solo bebidas energizantes"]),
    f(DOC_CERO, "Art. 1", "Alcohol y seguridad",
      "¿Con qué método se realiza el control de alcoholemia según la Ley 27.714?",
      ["Con el método adecuado aprobado por el organismo sanitario",
       "Con cualquier método que elija el conductor",
       "Solo con análisis de orina",
       "Únicamente con una prueba de reflejos"],
      "método adecuado aprobado a tal fin por el organismo sanitario",
      keys=["metodo adecuado aprobado a tal fin por el organismo sanitario",
            "cualquier metodo que elija el conductor", "solo con analisis de orina",
            "unicamente con una prueba de reflejos"]),
    f(DOC_CERO, "Art. 1", "Alcohol y seguridad",
      "¿Qué licencia se exige para conducir con impedimentos físicos o psíquicos?",
      ["La licencia especial correspondiente", "La licencia común de clase B",
       "Ninguna licencia especial", "Una autorización verbal del acompañante"],
      "sin la licencia especial correspondiente",
      keys=["licencia especial correspondiente", "licencia comun de clase b",
            "ninguna licencia especial", "autorizacion verbal del acompanante"]),
]


# ---------------------------------------------------------------------------
# Hechos curados: Ley Provincial 5.037 (Corrientes)
# ---------------------------------------------------------------------------
FACTORES_PROV = [
    f(DOC_PROV, "Art. 1", "Normativa provincial",
      "¿Qué exige la Ley Provincial 5.037 para las motocicletas de más de 50 cc?",
      ["Estar equipadas con casco antes de ser libradas a la circulación",
       "Circular únicamente de día", "Llevar dos acompañantes como máximo",
       "Usar solamente luces altas"],
      "Las motocicletas de más de cincuenta (50) c.c. cilindradas deben estar equipadas con casco antes de ser libradas a la circulación",
      keys=["equipadas con casco antes de ser libradas a la circulacion",
            "circular unicamente de dia", "llevar dos acompanantes como maximo",
            "usar solamente luces altas"]),
    f(DOC_PROV, "Art. 1", "Normativa provincial",
      "¿Qué deben tener las bicicletas, además de los requisitos nacionales, según la Ley 5.037?",
      ["Luces adecuadas en la parte delantera y trasera", "Un motor auxiliar",
       "Casco obligatorio para el ciclista", "Espejos retrovisores en ambos lados"],
      "Las bicicletas deberán además contar con luces adecuadas en la parte delantera y trasera",
      keys=["luces adecuadas en la parte delantera y trasera", "un motor auxiliar",
            "casco obligatorio para el ciclista", "espejos retrovisores en ambos lados"]),
    f(DOC_PROV, "Art. 2", "Normativa provincial",
      "¿Cuál es la autoridad de aplicación de la Ley 24.449 en la Provincia de Corrientes?",
      ["La Policía de la Provincia de Corrientes", "La Gendarmería Nacional",
       "El Registro Nacional de la Propiedad del Automotor", "La Dirección de Vialidad Nacional"],
      "ESTABLECESE como autoridad de aplicación de dicha Ley, a la Policía de la Provincia de Corrientes",
      keys=["policia de la provincia de corrientes", "gendarmeria nacional",
            "registro nacional de la propiedad del automotor", "direccion de vialidad nacional"]),
    f(DOC_PROV, "Art. 3", "Educación vial",
      "¿En qué niveles debe incluirse la educación vial en la Provincia según la Ley 5.037?",
      ["Preescolar, primario, secundario, técnico y terciario",
       "Solo preescolar y primario", "Solo secundario y universitario", "Solo terciario"],
      "educación vial en los niveles de enseñanza preescolar, primario, secundario, técnico y terciario",
      keys=["preescolar, primario, secundario, tecnico y terciario",
            "solo preescolar y primario", "solo secundario y universitario", "solo terciario"]),
    f(DOC_PROV, "Art. 6", "Normativa provincial",
      "¿Cuánto dura como mínimo la inhabilitación provisoria para conducir prevista en la Ley 5.037?",
      ["Tres meses", "Un mes", "Seis meses", "Un año"],
      "Esta medida cautelar durará como mínimo tres meses",
      keys=["tres meses", "un mes", "seis meses", "un ano"]),
    f(DOC_PROV, "Art. 6", "Normativa provincial",
      "¿Puede computarse la inhabilitación provisoria para cumplir la sanción de inhabilitación?",
      ["Sí, si el imputado aprueba un curso de la Ley 24.449", "No, en ningún caso",
       "Solo si el imputado es menor de edad", "Solo si no hubo víctimas"],
      "puede ser computado para el cumplimiento de la sanción de inhabilitación sólo si el imputado aprobare un curso",
      keys=["solo si el imputado aprobare un curso", "no, en ningun caso",
            "solo si el imputado es menor de edad", "solo si no hubo victimas"]),
    f(DOC_PROV, "Art. 2", "Normativa provincial",
      "¿A qué organismo se le pueden asignar funciones de prevención y control por convenio?",
      ["A Gendarmería Nacional y otros organismos existentes", "Solo a la Policía Federal",
       "Únicamente a empresas privadas", "A la Dirección Nacional de Vialidad"],
      "asignar funciones de prevención y control a Gendarmería Nacional y otros organismos existentes",
      keys=["gendarmeria nacional y otros organismos existentes", "solo a la policia federal",
            "unicamente a empresas privadas", "direccion nacional de vialidad"]),
]


# ---------------------------------------------------------------------------
# Hechos curados: Ordenanza 3.202 (Código de Tránsito municipal)
# ---------------------------------------------------------------------------
FACTORES_MUN = [
    f(DOC_MUN, "Art. 11", "Licencias",
      "Según el Código de Tránsito municipal, ¿qué edad mínima se exige para conducir ciclomotores sin pasajero?",
      ["16 años", "17 años", "14 años", "18 años"],
      "Dieciséis años para ciclomotores, en tanto no lleven pasajeros",
      keys=["dieciseis anos", "diecisiete anos", "catorce anos", "dieciocho anos"]),
    f(DOC_MUN, "Art. 15", "Licencias",
      "¿Qué edad mínima se exige en Corrientes para conducir bicicletas y triciclos no motorizados?",
      ["14 años", "16 años", "17 años", "18 años"],
      "La edad mínima para conducir en estos casos es de 14 años",
      keys=["14 anos", "16 anos", "17 anos", "18 anos"]),
    f(DOC_MUN, "Art. 15", "Licencias",
      "¿Pueden conducir bicicletas los menores de 14 años en Corrientes?",
      ["Sí, si van acompañados de mayores de 18 años", "No, en ningún caso",
       "Sí, siempre que usen casco", "Solo por la banquina"],
      "Podrán hacerlo sin embargo los menores de esa edad, siempre que vayan acompañados de mayores de 18 años",
      keys=["siempre que vayan acompañados de mayores de 18 años", "no, en ningún caso",
            "si, siempre que usen casco", "solo por la banquina"]),
    f(DOC_MUN, "Art. 53", "Reglas de circulación",
      "¿Cuál es el orden de prioridad normativa en la vía pública según el Código municipal?",
      ["Autoridad de comprobación, señales de tránsito y normas legales",
       "Normas legales, señales de tránsito y autoridad",
       "Señales de tránsito, normas legales y autoridad",
       "Solo las normas legales"],
      "las señales de tránsito y las normas legales, en ese orden de prioridad",
      keys=["indicaciones de la autoridad de comprobación a aplicación, las señales de tránsito y las normas legales",
            "normas legales, señales de tránsito y autoridad",
            "señales de tránsito, normas legales y autoridad", "solo las normas legales"]),
    f(DOC_MUN, "Art. 64", "Reglas de circulación",
      "¿Cuál es la distancia mínima entre vehículos que circulan en la misma fila a hasta 10 km/h?",
      ["Cinco metros", "Dos metros", "Diez metros", "Veinte metros"],
      "en ningún caso será menor de cinco (5) metros para velocidades de hasta 10 km./h",
      keys=["cinco (5) metros", "dos metros", "diez metros", "veinte metros"]),
    f(DOC_MUN, "Art. 91", "Estacionamiento",
      "Según el Código municipal, ¿qué espacio mínimo debe dejarse entre vehículos al estacionar paralelamente?",
      ["50 centímetros", "30 centímetros", "1 metro", "2 metros"],
      "dejando entre vehículos un espacio no inferior a 50 .cm",
      keys=["50 .cm", "30 cm", "1 metro", "2 metros"]),
    f(DOC_MUN, "Art. 93", "Estacionamiento",
      "¿A qué distancia máxima del cordón deben estacionarse los vehículos en Corrientes?",
      ["10 centímetros", "30 centímetros", "50 centímetros", "1 metro"],
      "Los vehículos serán estacionados a una distancia no mayor de 10 cm. del cordón de la acera",
      keys=["10 cm", "30 cm", "50 cm", "1 metro"]),
    f(DOC_MUN, "Art. 93", "Estacionamiento",
      "¿Qué espacio libre debe quedar delante y detrás del vehículo estacionado?",
      ["Por lo menos 50 centímetros", "Por lo menos 10 centímetros",
       "Por lo menos 1 metro", "No se exige espacio libre"],
      "debiendo dejar atrás y delante un espacio de por lo menos 50 cm",
      keys=["por lo menos 50 cm", "por lo menos 10 cm", "por lo menos 1 metro",
            "no se exige espacio libre"]),
    f(DOC_MUN, "Art. 94", "Estacionamiento",
      "¿Con qué ángulo se estaciona de culata donde se permite en Corrientes?",
      ["45 grados", "30 grados", "60 grados", "90 grados"],
      "formando el vehículo un ángulo de cuarenta y cinco grados con la normal a la calle",
      keys=["cuarenta y cinco grados", "treinta grados", "sesenta grados", "noventa grados"]),
    f(DOC_MUN, "Art. 95", "Estacionamiento",
      "¿A qué distancia de la línea municipal de edificación está prohibido estacionar?",
      ["A cinco metros", "A diez metros", "A tres metros", "A veinte metros"],
      "A cinco (5) mts. de la línea Municipal de edificación transversal",
      keys=["cinco (5) mts", "diez metros", "tres metros", "veinte metros"]),
    f(DOC_MUN, "Art. 95", "Estacionamiento",
      "¿A menos de qué distancia de los pasos ferroviarios a nivel está prohibido estacionar?",
      ["50 metros", "10 metros", "20 metros", "100 metros"],
      "A menos de 50 mts. a cada lado de los pasos ferroviarios a nivel",
      keys=["50 mts", "10 metros", "20 metros", "100 metros"]),
    f(DOC_MUN, "Art. 98", "Estacionamiento",
      "En la zona céntrica de Corrientes, ¿a qué se destinan los 10 metros finales de cada cuadra habilitada?",
      ["Al estacionamiento exclusivo de motos, ciclomotores y bicicletas",
       "Al estacionamiento exclusivo de automóviles",
       "A la carga y descarga de mercaderías",
       "A paradas del transporte público"],
      "los 10 *(diez) metros finales de cada cuadra habilitada para el estacionamiento de automotores serán destinados al estacionamiento exclusivo de motos, ciclomotores y bicicletas",
      keys=["estacionamiento exclusivo de motos, ciclomotores y bicicletas",
            "estacionamiento exclusivo de automoviles", "carga y descarga de mercaderias",
            "paradas del transporte publico"]),
    f(DOC_MUN, "Art. 111", "Transporte",
      "Entre qué horas el transporte público urbano debe permitir ascenso y descenso fuera de la parada?",
      ["Entre las 22 y las 6", "Entre las 20 y las 5", "Entre las 23 y las 7", "Entre las 18 y las 22"],
      "Entre las 22 y 6 hs del día siguiente",
      keys=["entre las 22 y 6", "entre las 20 y las 5", "entre las 23 y las 7", "entre las 18 y las 22"]),
    f(DOC_MUN, "Art. 144", "Bicicletas",
      "¿Qué luz debe llevar una bicicleta en la parte delantera en Corrientes?",
      ["Una luz blanca visible a no menos de cien metros", "Una luz roja intermitente",
       "Una luz azul giratoria", "Ninguna luz de día"],
      "deberá llevar una luz blanca en la parte delantera",
      keys=["luz blanca en la parte delantera", "luz roja intermitente",
            "luz azul giratoria", "ninguna luz de dia"]),
    f(DOC_MUN, "Art. 144", "Bicicletas",
      "¿Qué debe llevar una bicicleta en la parte posterior en Corrientes?",
      ["Una luz o reflejo rojo", "Una luz blanca", "Una luz azul", "Nada"],
      "En la parte posterior debe llevar una luz o reflejado rojo",
      keys=["luz o reflejado rojo", "una luz blanca", "una luz azul", "nada"]),
    f(DOC_MUN, "Art. 149", "Bicicletas",
      "¿Cuántos sistemas de frenos deben tener las bicicletas y triciclos en Corrientes?",
      ["Por lo menos uno", "Dos obligatoriamente", "Ninguno", "Tres"],
      "Las bicicletas y triciclos deberán estar provistos de por lo menos un sistema de frenos",
      keys=["por lo menos un sistema de frenos", "dos obligatoriamente", "ninguno", "tres"]),
    f(DOC_MUN, "Art. 150", "Bicicletas",
      "¿A qué distancia mínima debe oírse el timbre de una bicicleta en Corrientes?",
      ["30 metros", "10 metros", "50 metros", "100 metros"],
      "cuyo sonido se oiga en condiciones normales a una distancia mínima de treinta (30) metros",
      keys=["treinta (30) metros", "10 metros", "50 metros", "100 metros"]),
    f(DOC_MUN, "Art. 155", "Bicicletas",
      "¿A qué distancia del cordón debe circular una bicicleta en Corrientes?",
      ["50 centímetros", "1 metro", "30 centímetros", "2 metros"],
      "a cincuenta centímetros del cordón de la vereda",
      keys=["cincuenta centimetros", "1 metro", "30 centimetros", "2 metros"]),
    f(DOC_MUN, "Art. 155", "Bicicletas",
      "¿Pueden circular dos bicicletas apareadas en Corrientes?",
      ["No, deben hacerlo uno detrás de otro", "Sí, siempre", "Solo en avenidas", "Solo de día"],
      "Las bicicletas y triciclos no podrán circular apareados, debiendo hacerlo uno detrás de otro",
      keys=["no podran circular apareados", "si, siempre", "solo en avenidas", "solo de dia"]),
    f(DOC_MUN, "Art. 160", "Estacionamiento",
      "¿Cuánto tiempo máximo puede demorar la carga o descarga frente al local en Corrientes?",
      ["15 minutos", "30 minutos", "10 minutos", "1 hora"],
      "no pudiendo demorarse más de 15 minutos desde el momento de la detención",
      keys=["15 minutos", "30 minutos", "10 minutos", "1 hora"]),
    f(DOC_MUN, "Art. 216", "Reglas de circulación",
      "¿Está permitida la circulación o permanencia de ganado en la vía pública de Corrientes?",
      ["No, está prohibida", "Sí, sin restricciones", "Solo de noche", "Solo en zona rural"],
      "Prohíbase la circulación o permanencia en la vía pública de ganado mayor o menor",
      keys=["prohibase la circulacion o permanencia", "si, sin restricciones",
            "solo de noche", "solo en zona rural"]),
    f(DOC_MUN, "Art. 232", "Transporte",
      "¿Por qué carriles deben circular los camiones de más de 3.000 kg y los ómnibus de media y larga distancia en el corredor del Puente General Belgrano?",
      ["Por las bandas centrales, ocupando el carril derecho",
       "Por las bandas laterales, ocupando el carril izquierdo",
       "Por cualquier carril, sin restricción", "Solo por la banquina"],
      "deberán circular exclusivamente por las bandas centrales del corredor del puente GENERAL MANUEL BELGRANO, ocupando el carril derecho de las mismas",
      keys=["bandas centrales del corredor del puente general manuel belgrano, ocupando el carril derecho",
            "bandas laterales, ocupando el carril izquierdo", "cualquier carril, sin restriccion",
            "solo por la banquina"]),
    f(DOC_MUN, "Art. 243", "Estacionamiento",
      "¿Está permitido estacionar sobre las sendas peatonales del corredor del Puente General Belgrano?",
      ["No, está terminantemente prohibido", "Sí, si no hay peatones",
       "Solo por la noche", "Solo para motocicletas"],
      "Queda terminantemente prohibido el estacionamiento de todo vehículo sobre las sendas peatonales en el CORREDOR DEL PUENTE GENERAL BELGRANO",
      keys=["terminantemente prohibido el estacionamiento", "si, si no hay peatones",
            "solo por la noche", "solo para motocicletas"]),
    f(DOC_MUN, "Art. 20", "Licencias",
      "Tras el primer aplazo en el examen de conducir municipal, ¿cuántos días deben pasar para rendir de nuevo?",
      ["15 días", "30 días", "60 días", "90 días"],
      "desde el primer aplazo: 15 días",
      keys=["primer aplazo: 15 dias", "30 dias", "60 dias", "90 dias"]),
    f(DOC_MUN, "Art. 20", "Licencias",
      "Tras el segundo aplazo en el examen de conducir municipal, ¿cuántos días deben pasar?",
      ["60 días", "15 días", "30 días", "90 días"],
      "desde el segundo aplazo: 60 días",
      keys=["segundo aplazo: 60 dias", "15 dias", "30 dias", "90 dias"]),
    f(DOC_MUN, "Art. 20", "Licencias",
      "Si el aspirante es aplazado por cuarta vez, ¿cuánto tiempo no puede iniciar otra solicitud?",
      ["90 días", "60 días", "15 días", "Un año"],
      "no pudiendo iniciar otra antes de haber transcurrido 90 días",
      keys=["transcurrido 90 dias", "60 dias", "15 dias", "un ano"]),
    f(DOC_MUN, "Art. 75", "Motocicletas",
      "¿Qué elementos debe tener toda motocicleta que circule en Corrientes?",
      ["Frenos adecuados, bocina, espejo retrovisor y silenciador",
       "Solo frenos y luces", "Únicamente casco y guantes",
       "Solamente un espejo y un silenciador"],
      "frenos adecuados, bocina o aparato sonoro similar, espejo retrovisor, silenciador del escape",
      keys=["frenos adecuados, bocina o aparato sonoro similar, espejo retrovisor",
            "solo frenos y luces", "unicamente casco y guantes",
            "solamente un espejo y un silenciador"]),
    f(DOC_MUN, "Art. 75", "Motocicletas",
      "¿Cuál es el límite de ruido del escape de una motocicleta en Corrientes?",
      ["86 decibeles", "100 decibeles", "70 decibeles", "120 decibeles"],
      "no ocasione ruidos que excedan los ochenta y seis decibeles",
      keys=["ochenta y seis decibeles", "100 decibeles", "70 decibeles", "120 decibeles"]),
]


# ---------------------------------------------------------------------------
# Hechos curados: Ordenanza 7.383 (Código de Convivencia municipal)
# ---------------------------------------------------------------------------
FACTORES_CONV = [
    f(DOC_CONV, "", "Motocicletas",
      "Según el Código de Convivencia (punto 4.3.6), ¿quién debe usar casco en una motocicleta o ciclomotor?",
      ["El conductor y el acompañante", "Solo el conductor", "Solo el acompañante", "Nadie, si es de baja cilindrada"],
      "sin utilizar el casco de seguridad reglamentario y/o posea acompañante sin casco de seguridad reglamentario",
      keys=["posea acompanante sin casco de seguridad reglamentario", "solo el conductor",
            "solo el acompanante", "nadie, si es de baja cilindrada"]),
    f(DOC_CONV, "", "Motocicletas",
      "Según el Código de Convivencia (punto 4.3.8), ¿cuántas personas pueden viajar como máximo en una motocicleta o ciclomotor?",
      ["Dos: conductor y acompañante", "Tres personas", "Una sola persona", "Cuatro personas"],
      "siendo estas más de dos personas, conductor y acompañante",
      keys=["dos personas, conductor y acompanante", "tres personas", "una sola persona", "cuatro personas"]),
    f(DOC_CONV, "", "Motocicletas",
      "Según el Código de Convivencia (punto 4.3.10), ¿puede viajar como acompañante en moto un menor de 5 años?",
      ["No, la conducta está sancionada", "Sí, siempre que use casco",
       "Sí, si va sentado adelante", "Solo en calles de tierra"],
      "con acompañantes, siendo estos menores de 5 (cinco) años",
      keys=["menores de 5 (cinco) anos", "si, siempre que use casco",
            "si, si va sentado adelante", "solo en calles de tierra"]),
    f(DOC_CONV, "", "Motocicletas",
      "¿Qué sistema de frenos debe tener una motocicleta o ciclomotor según el Código de Convivencia?",
      ["Permanente, seguro y eficaz, conforme a las exigencias reglamentarias",
       "Solamente freno delantero", "Solamente freno trasero", "Ningún freno si es de baja velocidad"],
      "sin poseer un sistema de frenados permanente, seguro y eficaz que se adecue a las exigencias reglamentarias",
      keys=["sistema de frenados permanente, seguro y eficaz", "solamente freno delantero",
            "solamente freno trasero", "ningun freno si es de baja velocidad"]),
    f(DOC_CONV, "", "Motocicletas",
      "¿Se permite circular en motocicleta con sirena o bocina no autorizada según el Código de Convivencia?",
      ["No, la conducta está sancionada", "Sí, en caso de emergencia",
       "Solo de noche", "Solo en avenidas"],
      "con sirena o bocina no autorizada",
      keys=["sirena o bocina no autorizada", "si, en caso de emergencia",
            "solo de noche", "solo en avenidas"]),
    f(DOC_CONV, "", "Motocicletas",
      "¿Qué características debe tener el sistema retrovisor de una motocicleta según el Código de Convivencia?",
      ["Amplio, permanente y efectivo", "Pequeño y desmontable",
       "Solo del lado derecho", "No es obligatorio"],
      "que no posea un sistema retrovisor amplio, permanente y efectivo",
      keys=["sistema retrovisor amplio, permanente y efectivo", "pequeno y desmontable",
            "solo del lado derecho", "no es obligatorio"]),
    f(DOC_CONV, "", "Motocicletas",
      "¿Cuál es el límite de ruido del escape de una motocicleta según el Código de Convivencia?",
      ["86 decibeles", "100 decibeles", "70 decibeles", "120 decibeles"],
      "no ocasione ruidos que excedan los ochenta y seis decibeles",
      keys=["ochenta y seis decibeles", "100 decibeles", "70 decibeles", "120 decibeles"]),
    f(DOC_CONV, "", "Bicicletas",
      "¿Qué frenos debe tener una bicicleta o motocicleta eléctrica según el Código de Convivencia?",
      ["Frenos en ambas ruedas", "Solo freno delantero", "Solo freno trasero", "Ningún freno"],
      "sin frenos en ambas ruedas",
      keys=["frenos en ambas ruedas", "solo freno delantero", "solo freno trasero", "ningun freno"]),
    f(DOC_CONV, "", "Bicicletas",
      "¿Qué sistema debe tener una bicicleta eléctrica para circular de noche según el Código de Convivencia?",
      ["Algún sistema de luces", "Solamente un timbre", "Un espejo adicional", "Ningún sistema"],
      "en horario nocturno sin algún sistema de luces",
      keys=["horario nocturno sin algun sistema de luces", "solamente un timbre",
            "un espejo adicional", "ningun sistema"]),
    f(DOC_CONV, "", "Seguridad del vehículo",
      "¿Qué deben permitir las láminas de control solar colocadas en un vehículo según el Código de Convivencia?",
      ["Distinguir desde el exterior la silueta de los ocupantes",
       "Ocultar por completo a los ocupantes", "Reflejar la luz de otros vehículos",
       "Impedir el ingreso de aire"],
      "que no garanticen una adecuada visibilidad que permita distinguir desde el exterior del vehículo la silueta de los ocupantes",
      keys=["distinguir desde el exterior del vehiculo la silueta de los ocupantes",
            "ocultar por completo a los ocupantes", "reflejar la luz de otros vehiculos",
            "impedir el ingreso de aire"]),
    f(DOC_CONV, "", "Transporte",
      "¿Qué distancia mínima debe mantener la maquinaria especial del vehículo que la precede según el Código de Convivencia?",
      ["100 metros", "50 metros", "20 metros", "200 metros"],
      "no observe la distancia mínima de cien (100) metros del vehículo que la preceda",
      keys=["cien (100) metros", "50 metros", "20 metros", "200 metros"]),
    f(DOC_CONV, "", "Transporte",
      "En el transporte escolar, ¿cómo deben viajar todos los pasajeros según el Código de Convivencia?",
      ["Sentados", "De pie", "En el pasillo", "Sin cinturón"],
      "que no transportare todos los pasajeros sentados",
      keys=["todos los pasajeros sentados", "de pie", "en el pasillo", "sin cinturon"]),
    f(DOC_CONV, "", "Transporte",
      "Si el transporte escolar excede los 25 pasajeros, ¿con qué debe contar según el Código de Convivencia?",
      ["Con un auxiliar", "Con un segundo conductor", "Con una sirena", "Con dos vehículos"],
      "habiendo excedido los veinticinco pasajeros no contare con auxiliar",
      keys=["excedido los veinticinco pasajeros no contare con auxiliar", "con un segundo conductor",
            "con una sirena", "con dos vehiculos"]),
    f(DOC_CONV, "", "Transporte",
      "¿Cuándo debe tener estribo y pasamanos un vehículo de transporte escolar según el Código de Convivencia?",
      ["Cuando la distancia entre el cordón y el piso sea mayor a 40 centímetros",
       "Cuando transporte más de 10 niños", "Siempre, sin excepción", "Solo en zonas rurales"],
      "cuando exista una distancia entre el cordón y el piso mayor a cuarenta (40) centímetros",
      keys=["distancia entre el cordon y el piso mayor a cuarenta (40) centimetros",
            "cuando transporte mas de 10 ninos", "siempre, sin excepcion", "solo en zonas rurales"]),
    f(DOC_CONV, "", "Transporte",
      "¿Está permitido que el conductor de un vehículo de transporte use auriculares o teléfono celular según el Código de Convivencia?",
      ["No, la conducta está sancionada", "Sí, con manos libres", "Solo en viajes largos", "Solo si no hay pasajeros"],
      "usando auriculares o teléfonos celulares",
      keys=["usando auriculares o telefonos celulares", "si, con manos libres",
            "solo en viajes largos", "solo si no hay pasajeros"]),
    f(DOC_CONV, "", "Alcohol y seguridad",
      "¿A quiénes no se les puede vender bebidas alcohólicas según el Código de Convivencia?",
      ["A personas menores de 18 años", "A personas mayores de 21 años",
       "A quienes no tengan licencia de conducir", "A los turistas"],
      "que venda, expenda, oferte y/u ofrezca bebidas alcohólicas a personas menores de dieciocho (18) años",
      keys=["personas menores de dieciocho (18) anos", "personas mayores de 21 anos",
            "quienes no tengan licencia de conducir", "a los turistas"]),
    f(DOC_CONV, "", "Faltas y sanciones",
      "¿A qué distancia de las estaciones de servicio se prohíbe instalar o vender pirotecnia según el Código de Convivencia?",
      ["100 metros", "50 metros", "20 metros", "200 metros"],
      "en un radio de cien (100) metros",
      keys=["radio de cien (100) metros", "50 metros", "20 metros", "200 metros"]),
    f(DOC_CONV, "", "Motocicletas",
      "¿Qué debe tener una motocicleta para el conductor y el acompañante según el Código de Convivencia?",
      ["Estribos", "Cinturones de seguridad", "Airbags", "Reposacabezas"],
      "sin los estribos para el conductor y acompañante si correspondiere",
      keys=["estribos para el conductor y acompanante", "cinturones de seguridad",
            "airbags", "reposacabezas"]),
    f(DOC_CONV, "", "Motocicletas",
      "¿Se permiten luces adicionadas que no correspondan al diseño o modelo de la motocicleta?",
      ["No, la conducta está sancionada", "Sí, siempre", "Solo de día", "Solo si son blancas"],
      "con luces adicionadas que no correspondan al diseño o al modelo",
      keys=["luces adicionadas que no correspondan al diseno o al modelo", "si, siempre",
            "solo de dia", "solo si son blancas"]),
]


# ---------------------------------------------------------------------------
# Hechos curados: Ordenanza 7.376 (Código de Procedimiento para la
# Prevención y Sanción de Faltas). Reemplaza el régimen procedimental de la
# Ordenanza 3.588 y actualiza reglas que antes estaban en la Ord. 3.202.
# ---------------------------------------------------------------------------
FACTORES_PROC = [
    f(DOC_PROC, "Art. 88", "Faltas y sanciones",
      "¿Cuál es el plazo de prescripción de la acción y de la sanción por faltas en la ciudad de Corrientes?",
      ["Tres años", "Un año", "Dos años", "Cinco años"],
      "En todos los casos el plazo de prescripción es de tres (03) años.",
      keys=["tres (03) anos", "un ano", "dos anos", "cinco anos"]),
    f(DOC_PROC, "Art. 84", "Faltas y sanciones",
      "Si el supuesto infractor opta por el pago voluntario antes de la audiencia de comparecencia, ¿qué reducción puede obtener?",
      ["Hasta el 50% del valor de la multa", "Hasta el 25% del valor de la multa",
       "Hasta el 75% del valor de la multa", "No tiene derecho a reducción"],
      "Si el supuesto infractor opta por el pago voluntario antes de la audiencia de comparecencia, tendrá derecho a la reducción hasta el cincuenta por ciento (50%) del valor de la multa.",
      keys=["cincuenta por ciento (50%)", "veinticinco por ciento (25%)",
            "setenta y cinco por ciento (75%)", "no tiene derecho a reduccion"]),
    f(DOC_PROC, "Art. 84", "Faltas y sanciones",
      "¿En qué caso el pago voluntario no tiene derecho a descuento según el Código de Procedimiento?",
      ["En faltas de urbanismo y edificación", "En faltas de tránsito",
       "En faltas leves", "En faltas de comercio"],
      "En el supuesto de faltas de urbanismo y edificación no tendrá derecho al descuento, en el caso de optar por el pago voluntario.",
      keys=["faltas de urbanismo y edificacion", "faltas de transito",
            "faltas leves", "faltas de comercio"]),
    f(DOC_PROC, "Art. 87", "Faltas y sanciones",
      "¿En qué plazo debe cometerse la misma falta para que exista reiteración según el Código de Procedimiento?",
      ["Dentro de un año desde que la sanción queda firme", "Dentro de dos años",
       "Dentro de seis meses", "Dentro de tres años"],
      "Si el infractor comete la misma falta dentro del término de un (01) año, contado desde que la sanción queda firme en sede administrativa o judicial, habrá reiteración.",
      keys=["un (01) ano", "dos anos", "seis meses", "tres anos"]),
    f(DOC_PROC, "Art. 48", "Faltas y sanciones",
      "¿Es procedente la aplicación de la pena de arresto en el ámbito municipal?",
      ["No, es improcedente y los actos que la dispongan son nulos",
       "Sí, hasta treinta días", "Sí, solo para faltas graves",
       "Sí, con autorización del juez"],
      "Es improcedente en el ámbito municipal la aplicación de la pena de arresto o cualquier otra que implique afectación de la libertad ambulatoria.",
      keys=["improcedente en el ambito municipal la aplicacion de la pena de arresto",
            "hasta treinta dias", "solo para faltas graves", "con autorizacion del juez"]),
    f(DOC_PROC, "Art. 46", "Faltas y sanciones",
      "Si una falta es cometida por una persona menor de edad, ¿quién responde según el Código de Procedimiento?",
      ["Su progenitor, tutor, adoptante o guardador, como responsable principal o solidario",
       "Solo el menor de edad", "Nadie, porque los menores son inimputables",
       "El Estado municipal"],
      "En todos los casos, si la falta es cometida por una persona menor de edad, responde su progenitor titular de responsabilidad parental, tutor, adoptante o guardador, según corresponda como responsable principal o solidario.",
      keys=["progenitor titular de responsabilidad parental, tutor, adoptante o guardador",
            "solo el menor de edad", "nadie, porque los menores son inimputables",
            "el estado municipal"]),
    f(DOC_PROC, "Art. 38", "Faltas y sanciones",
      "Si no se identifica al autor de una falta de tránsito, ¿quién responde según el Código de Procedimiento?",
      ["El titular registral del vehículo, salvo que acredite enajenación o cesión",
       "El acompañante del conductor", "El taller mecánico que reparó el vehículo",
       "Nadie, la falta queda impune"],
      "Si el autor de la falta de tránsito no es identificado, responde el titular registral del vehículo excepto que acredite haberlo enajenado mediante la presentación de la denuncia de venta efectuada ante el Registro Nacional de la Propiedad Automotor, o haber cedido su tenencia o custodia, en cuyo caso deberá identificar al responsable o a quien se atribuya la falta.",
      keys=["titular registral del vehiculo", "acompanante del conductor",
            "taller mecanico que reparo el vehiculo", "nadie, la falta queda impune"]),
    f(DOC_PROC, "Art. 126", "Procedimiento",
      "Notificado el inicio del procedimiento sancionatorio, ¿qué plazo tiene el supuesto infractor para comparecer y ejercer su defensa por escrito?",
      ["Tres días", "Cinco días", "Diez días", "Quince días"],
      "Si desea realizar su defensa por escrito, la obligación de comparecer en el plazo de tres (03) días para ejercer su derecho de defensa",
      keys=["tres (03) dias", "cinco dias", "diez dias", "quince dias"]),
    f(DOC_PROC, "Art. 290", "Procedimiento",
      "¿Cuál es el plazo para interponer el recurso de revocatoria contra un acto sancionatorio municipal?",
      ["Tres días", "Cinco días", "Diez días", "Quince días"],
      "El recurso de revocatoria deberá ser interpuesto dentro del plazo de tres (03) días",
      keys=["tres (03) dias", "cinco dias", "diez dias", "quince dias"]),
    f(DOC_PROC, "Art. 276", "Procedimiento",
      "¿Cuáles son los únicos recursos disponibles en el procedimiento sancionatorio municipal?",
      ["Aclaratoria, revocatoria y revisión", "Apelación, nulidad y revisión",
       "Revocatoria y apelación", "Solo revocatoria"],
      "El interesado dispone en el procedimiento sancionatorio sólo de los siguientes recursos: a) Aclaratoria; b) Revocatoria; c) Revisión.",
      keys=["aclaratoria; b) revocatoria; c) revision", "apelacion, nulidad y revision",
            "revocatoria y apelacion", "solo revocatoria"]),
    f(DOC_PROC, "Art. 251", "Procedimiento",
      "¿Cuánto puede durar como máximo una medida precautoria dispuesta en un procedimiento de faltas?",
      ["Seis meses", "Tres meses", "Un año", "Indefinidamente"],
      "En ningún caso, la medida precautoria de la especie de que se trate, podrá superar la vigencia de seis (06) meses contados desde su vigencia",
      keys=["seis (06) meses", "tres meses", "un ano", "indefinidamente"]),
    f(DOC_PROC, "Art. 83", "Faltas y sanciones",
      "¿Cuál es una causa de extinción de la acción y de la sanción según el Código de Procedimiento?",
      ["El pago voluntario de la sanción de multa", "La reiteración de la falta",
       "La interposición de un recurso", "La reincidencia"],
      "c. por el pago voluntario de la sanción de multa;",
      keys=["pago voluntario de la sancion de multa", "reiteracion de la falta",
            "interposicion de un recurso", "reincidencia"]),
    f(DOC_PROC, "Art. 299", "Procedimiento",
      "¿Por cuánto tiempo quedan registrados los antecedentes de la comisión de faltas?",
      ["Cinco años", "Tres años", "Un año", "Diez años"],
      "Quedan registrados los antecedentes de la comisión de faltas por el plazo de cinco (05) años, vencido el cual se cancela automáticamente.",
      keys=["cinco (05) anos", "tres anos", "un ano", "diez anos"]),
]


# ---------------------------------------------------------------------------
# Hechos adicionales: Ley Nacional 24.449 (artículos complementarios)
# ---------------------------------------------------------------------------
FACTORES_NAC_EXTRA = [
    f(DOC_NAC, "Art. 22", "Señales viales",
      "¿Hasta qué distancia a cada lado de un cruce ferroviario se aplica la Ley 24.449 para señalización, velocidad y uso de la vía?",
      ["50 metros", "20 metros", "100 metros", "10 metros"],
      "zonas comprendidas hasta los 50 metros a cada lado de las respectivas líneas de detención",
      keys=["50 metros a cada lado", "20 metros a cada lado", "100 metros a cada lado", "10 metros a cada lado"]),
    f(DOC_NAC, "Art. 29", "Seguridad del vehículo",
      "¿Cuál es una de las exigencias mínimas de seguridad que deben cumplir los vehículos?",
      ["Sistema de frenado permanente, seguro y eficaz", "Airbag obligatorio en todos los asientos",
       "Cámara de retroceso obligatoria", "Techo solar"],
      "Sistema de frenado, permanente, seguro y eficaz",
      keys=["sistema de frenado, permanente, seguro y eficaz", "airbag obligatorio en todos los asientos",
            "camara de retroceso obligatoria", "techo solar"]),
    f(DOC_NAC, "Art. 40 bis", "Bicicletas",
      "¿Cuántos espejos retrovisores debe tener una bicicleta para circular?",
      ["En ambos lados", "Solo del lado izquierdo", "Solo del lado derecho", "Ninguno"],
      "Espejos retrovisores en ambos lados",
      keys=["espejos retrovisores en ambos lados", "solo del lado izquierdo",
            "solo del lado derecho", "ninguno"]),
    f(DOC_NAC, "Art. 40 bis", "Bicicletas",
      "¿Qué debe llevar puesto el conductor de una bicicleta?",
      ["Casco protector y ropa preferentemente de colores claros", "Solo anteojos de sol",
       "Guantes y botas", "Nada especial"],
      "Que el conductor lleve puesto un casco protector, no use ropa suelta, y que ésta sea preferentemente de colores claros",
      keys=["casco protector, no use ropa suelta, y que esta sea preferentemente de colores claros",
            "solo anteojos de sol", "guantes y botas", "nada especial"]),
    f(DOC_NAC, "Art. 40 bis", "Bicicletas",
      "¿Sobre qué ruedas debe tener guardabarros una bicicleta?",
      ["Sobre ambas ruedas", "Solo sobre la delantera", "Solo sobre la trasera", "No necesita guardabarros"],
      "Guardabarros sobre ambas ruedas",
      keys=["guardabarros sobre ambas ruedas", "solo sobre la delantera",
            "solo sobre la trasera", "no necesita guardabarros"]),
    f(DOC_NAC, "Art. 57", "Transporte",
      "¿Quién es responsable de distribuir o descargar fuera de la vía pública la carga que excede los máximos permitidos?",
      ["El transportista", "El peatón", "La autoridad de tránsito", "El fabricante del vehículo"],
      "Es responsabilidad del transportista la distribución o descarga fuera de la vía pública, y bajo su exclusiva responsabilidad, de la carga que exceda las dimensiones o peso máximo permitidos",
      keys=["responsabilidad del transportista", "el peaton", "la autoridad de transito",
            "el fabricante del vehiculo"]),
    f(DOC_NAC, "Art. 58", "Transporte",
      "¿Qué transportes no pueden ser detenidos ni demorados por los revisores de carga?",
      ["Los de valores bancarios o postales debidamente acreditados", "Los de materiales peligrosos",
       "Los de pasajeros urbanos", "Los de maquinaria agrícola"],
      "No pueden ser detenidos ni demorados los transportes de valores bancarios o postales debidamente acreditados",
      keys=["valores bancarios o postales debidamente acreditados", "materiales peligrosos",
            "pasajeros urbanos", "maquinaria agricola"]),
    f(DOC_NAC, "Art. 60", "Reglas de circulación",
      "¿Qué se exige para usar la vía pública en manifestaciones, competencias o exhibiciones?",
      ["Autorización previa de la autoridad correspondiente", "Solo comunicar a los vecinos",
       "Nada, el uso es libre", "Un permiso del club organizador"],
      "deben ser previamente autorizados por la autoridad correspondiente",
      keys=["previamente autorizados por la autoridad correspondiente", "solo comunicar a los vecinos",
            "nada, el uso es libre", "un permiso del club organizador"]),
    f(DOC_NAC, "Art. 63", "Documentación y requisitos",
      "¿Dónde deben llevar los beneficiarios de una franquicia especial el distintivo reglamentario?",
      ["Adelante y atrás del vehículo, en forma visible", "Solo en la parte trasera",
       "Solo en el parabrisas", "Dentro de la guantera"],
      "deben llevar adelante y atrás del vehículo que utilicen, en forma visible, el distintivo reglamentario",
      keys=["adelante y atras del vehiculo que utilicen, en forma visible, el distintivo reglamentario",
            "solo en la parte trasera", "solo en el parabrisas", "dentro de la guantera"]),
    f(DOC_NAC, "Art. 66", "Accidentes",
      "¿Qué carácter tienen los datos de la investigación accidentológica?",
      ["Reservado", "Público y de libre acceso", "Comercial", "Decorativo"],
      "Los datos son de carácter reservado",
      keys=["los datos son de caracter reservado", "publico y de libre acceso", "comercial", "decorativo"]),
    f(DOC_NAC, "Art. 75", "Faltas y sanciones",
      "¿Pueden ser sancionados con arresto los comprendidos entre 14 y 18 años?",
      ["No, no pueden ser sancionados con arresto", "Sí, siempre", "Solo si tienen licencia",
       "Solo por faltas leves"],
      "Los comprendidos entre 14 y 18 años, no pueden ser sancionados con arresto",
      keys=["no pueden ser sancionados con arresto", "si, siempre", "solo si tienen licencia",
            "solo por faltas leves"]),
    f(DOC_NAC, "Art. 75", "Faltas y sanciones",
      "Si no se identifica al conductor infractor, ¿sobre quién recae la presunción de comisión de la infracción?",
      ["Sobre el propietario del vehículo", "Sobre el acompañante", "Sobre el fabricante",
       "Sobre el asegurador"],
      "recaerá una presunción de comisión de la infracción en el propietario del vehículo",
      keys=["presuncion de comision de la infraccion en el propietario del vehiculo",
            "sobre el acompanante", "sobre el fabricante", "sobre el asegurador"]),
    f(DOC_NAC, "Art. 79", "Faltas y sanciones",
      "¿En cuánto puede disminuirse la sanción cuando la infracción resulta intrascendente?",
      ["En un tercio", "En la mitad", "En un cuarto", "No se puede disminuir"],
      "La sanción podrá disminuirse en un tercio cuando, atendiendo a la falta de gravedad de la infracción ésta resulta intrascendente",
      keys=["disminuirse en un tercio", "en la mitad", "en un cuarto", "no se puede disminuir"]),
    f(DOC_NAC, "Art. 80", "Faltas y sanciones",
      "¿Hasta cuánto puede aumentarse la sanción cuando existen agravantes?",
      ["Hasta el triple", "Hasta el doble", "Hasta la mitad", "No se aumenta"],
      "La sanción podrá aumentarse hasta el triple",
      keys=["aumentarse hasta el triple", "hasta el doble", "hasta la mitad", "no se aumenta"]),
    f(DOC_NAC, "Art. 81", "Faltas y sanciones",
      "En caso de concurso real o ideal de faltas, ¿qué ocurre con las sanciones?",
      ["Se acumulan aunque sean de distinta especie", "Se aplica solo la más leve",
       "Se anulan entre sí", "Solo se aplica una multa"],
      "las sanciones se acumularán aun cuando sean de distinta especie",
      keys=["se acumularan aun cuando sean de distinta especie", "se aplica solo la mas leve",
            "se anulan entre si", "solo se aplica una multa"]),
    f(DOC_NAC, "Art. 88", "Faltas y sanciones",
      "¿Cuál es una causa de extinción de las acciones y sanciones?",
      ["La muerte del imputado o sancionado", "El cambio de domicilio", "La venta del vehículo",
       "El cumplimiento de la VTV"],
      "Por muerte del imputado o sancionado",
      keys=["muerte del imputado o sancionado", "cambio de domicilio", "venta del vehiculo",
            "cumplimiento de la vtv"]),
    f(DOC_NAC, "Art. 71", "Procedimiento",
      "¿A partir de qué distancia del juez competente puede el imputado ejercer su defensa por escrito?",
      ["Más de sesenta kilómetros", "Más de treinta kilómetros", "Más de cien kilómetros",
       "Más de diez kilómetros"],
      "Todo imputado, que se domicilie a más de sesenta kilómetros del asiento del juez competente",
      keys=["mas de sesenta kilometros", "mas de treinta kilometros", "mas de cien kilometros",
            "mas de diez kilometros"]),
    f(DOC_NAC, "Art. 74", "Procedimiento",
      "¿Dentro de qué plazo debe plantearse el recurso de apelación contra una sentencia condenatoria?",
      ["Cinco días de notificada la sentencia", "Diez días", "Tres días", "Quince días"],
      "dentro de los cinco (5) días de notificada la sentencia",
      keys=["cinco (5) dias de notificada la sentencia", "diez dias", "tres dias", "quince dias"]),
    f(DOC_NAC, "Art. 76", "Faltas y sanciones",
      "¿Pueden ser punibles las personas jurídicas por sus propias faltas?",
      ["Sí, pero no por las faltas de sus dependientes en las reglas de circulación",
       "No, nunca", "Solo por faltas leves", "Solo si no tienen empleados"],
      "También son punibles las personas jurídicas por sus propias faltas, pero no por las de sus dependientes respecto de las reglas de circulación",
      keys=["tambien son punibles las personas juridicas por sus propias faltas", "no, nunca",
            "solo por faltas leves", "solo si no tienen empleados"]),
    f(DOC_NAC, "Art. 78", "Faltas y sanciones",
      "¿En cuál de estos casos la autoridad puede eximir de sanción?",
      ["Cuando existe una necesidad debidamente acreditada", "Cuando el infractor es funcionario",
       "Cuando la falta se comete de noche", "Cuando el vehículo es nuevo"],
      "Una necesidad debidamente acreditada",
      keys=["necesidad debidamente acreditada", "infractor es funcionario",
            "falta se comete de noche", "vehiculo es nuevo"]),
]


# ---------------------------------------------------------------------------
# Hechos adicionales: Ordenanza 3.202 (Código de Tránsito municipal)
# ---------------------------------------------------------------------------
FACTORES_MUN_EXTRA = [
    f(DOC_MUN, "Art. 22", "Licencias",
      "Para conducir una motocicleta de más de 150 centímetros cúbicos, ¿qué habilitación previa se exige en Corrientes?",
      ["Haber tenido por dos años habilitación para motos de menor potencia", "Tener licencia clase B",
       "Ser mayor de 30 años", "No se exige habilitación previa"],
      "Cuando se trate de motocicletas de más de 150 centímetros cúbicos de cilindrada, se debe haber tenido previamente, por dos años, habilitación para motos de menor potencia",
      keys=["haber tenido previamente, por dos anos, habilitacion para motos de menor potencia",
            "tener licencia clase b", "ser mayor de 30 anos", "no se exige habilitacion previa"]),
    f(DOC_MUN, "Art. 27", "Licencias",
      "¿Con qué antelación mínima deben haberse obtenido la licencia clase B para ser conductor profesional?",
      ["Al menos un año antes", "Al menos seis meses antes", "Al menos dos años antes", "No se exige"],
      "deberán haber obtenido la de la clase b, al menos un año antes",
      keys=["al menos un ano antes", "al menos seis meses antes", "al menos dos anos antes", "no se exige"]),
    f(DOC_MUN, "Art. 27", "Licencias",
      "¿A partir de qué edad no puede otorgarse por primera vez una licencia profesional en Corrientes?",
      ["Más de 65 años", "Más de 60 años", "Más de 70 años", "Más de 55 años"],
      "No puede otorgarse licencia profesional por primera vez a de la zona con más de sesenta y cinco años",
      keys=["mas de sesenta y cinco anos", "mas de 60 anos", "mas de 70 anos", "mas de 55 anos"]),
    f(DOC_MUN, "Art. 39", "Reglas de circulación",
      "¿A qué altura mínima del nivel de la vereda deben colocarse los toldos?",
      ["3,30 metros", "2,50 metros", "4 metros", "1,80 metros"],
      "Colocar toldos a menor altura de 3.30 metros del nivel de la vereda",
      keys=["3.30 metros del nivel de la vereda", "2.50 metros", "4 metros", "1.80 metros"]),
    f(DOC_MUN, "Art. 43", "Seguridad del vehículo",
      "¿Cuántos sistemas de frenos de acción independiente debe tener todo automotor en Corrientes?",
      ["Dos sistemas independientes", "Un solo sistema", "Tres sistemas", "Ningún sistema"],
      "de dos sistemas de frenos de acción independiente",
      keys=["dos sistemas de frenos de accion independiente", "un solo sistema de frenos",
            "tres sistemas de frenos", "ningun sistema de frenos"]),
    f(DOC_MUN, "Art. 43", "Seguridad del vehículo",
      "¿A qué distancia mínima debe oírse la bocina de un automotor en condiciones normales?",
      ["50 metros", "30 metros", "70 metros", "100 metros"],
      "se oiga en condiciones normales a cincuenta (50) metros de distancia",
      keys=["cincuenta (50) metros de distancia", "30 metros", "70 metros", "100 metros"]),
    f(DOC_MUN, "Art. 43", "Seguridad del vehículo",
      "¿Hasta qué distancia hacia atrás debe permitir ver el espejo retrovisor?",
      ["Setenta metros", "Cincuenta metros", "Cien metros", "Treinta metros"],
      "permita ver al conductor por reflexión, por lo menos hasta setenta (70) metros",
      keys=["setenta (70) metros", "cincuenta metros", "cien metros", "treinta metros"]),
    f(DOC_MUN, "Art. 45", "Luces",
      "¿Cuántos pares de faros delanteros como máximo puede tener un automotor?",
      ["Dos pares", "Un par", "Tres pares", "Cuatro pares"],
      "De luz blanca o amarilla en no mas de dos pares",
      keys=["no mas de dos pares", "un par", "tres pares", "cuatro pares"]),
    f(DOC_MUN, "Art. 46", "Luces",
      "¿Qué luces adicionales deben llevar los vehículos para transporte de menores de 14 años?",
      ["Cuatro amarillas delanteras y dos rojas y una amarilla central traseras",
       "Dos rojas delanteras y cuatro amarillas traseras", "Solo balizas azules", "Solo luces altas"],
      "Los vehículos para transporte de menores de catorce (14) años: cuatro luces amarillas en la parte superior delantera y dos rojas y una amarilla central en la parte superior trasera",
      keys=["cuatro luces amarillas en la parte superior delantera y dos rojas y una amarilla central en la parte superior trasera",
            "dos rojas delanteras y cuatro amarillas traseras", "solo balizas azules", "solo luces altas"]),
    f(DOC_MUN, "Art. 50", "Seguridad del vehículo",
      "¿Qué tolerancia debe conservar la huella del vehículo motor el enganche de un acoplado?",
      ["Diez centímetros", "Veinte centímetros", "Cinco centímetros", "Cincuenta centímetros"],
      "que permita en toda circunstancia conservar la huella del vehículo motor con una tolerancia de diez (10) cm",
      keys=["tolerancia de diez (10) cm", "veinte centimetros", "cinco centimetros",
            "cincuenta centimetros"]),
    f(DOC_MUN, "Art. 54", "Reglas de circulación",
      "¿Qué debe hacer el conductor cuando un inspector municipal uniformado le indica que se detenga?",
      ["Detenerse en el acto", "Reducir la velocidad y seguir", "Tocar bocina",
       "Solo detenerse si tiene licencia"],
      "deberá hacerlo en el acto",
      keys=["hacerlo en el acto", "reducir la velocidad y seguir", "tocar bocina",
            "solo detenerse si tiene licencia"]),
    f(DOC_MUN, "Art. 58", "Peatones",
      "¿De quién es el uso exclusivo de las aceras en Corrientes?",
      ["De los peatones", "De las motocicletas", "De los ciclistas", "De los vehículos de carga"],
      "Las aceras son de uso exclusivo de los peatones",
      keys=["uso exclusivo de los peatones", "de las motocicletas", "de los ciclistas",
            "de los vehiculos de carga"]),
    f(DOC_MUN, "Art. 59", "Peatones",
      "En una senda peatonal no regulada por semáforo, ¿quién tiene prioridad?",
      ["El peatón", "El automóvil", "El vehículo de mayor porte", "El ciclista"],
      "los peatones gozan de prioridad con respecto a los conductores de vehículos",
      keys=["peatones gozan de prioridad con respecto a los conductores de vehiculos", "el automovil",
            "el vehiculo de mayor porte", "el ciclista"]),
    f(DOC_MUN, "Art. 60", "Peatones",
      "En zona rural, ¿por qué lado deben circular los peatones?",
      ["Por la izquierda, en sentido contrario al tránsito", "Por la derecha, en el mismo sentido",
       "Por el centro de la calzada", "Por cualquier lado"],
      "en sentido contrario al del tránsito de los vehículos, es decir, conservando la izquierda",
      keys=["en sentido contrario al del transito de los vehiculos, es decir, conservando la izquierda",
            "por la derecha, en el mismo sentido", "por el centro de la calzada", "por cualquier lado"]),
    f(DOC_MUN, "Art. 63", "Reglas de circulación",
      "¿Cuántas manos debe usar el conductor para conducir?",
      ["Las dos manos", "Una sola mano", "Ninguna, si es automático", "Solo la derecha"],
      "utilizará las dos manos para la conducción del vehículo",
      keys=["las dos manos para la conduccion del vehiculo", "una sola mano",
            "ninguna, si es automatico", "solo la derecha"]),
    f(DOC_MUN, "Art. 63", "Reglas de circulación",
      "¿Está permitido detener el vehículo en una bocacalle?",
      ["No, los vehículos no podrán ser detenidos en las bocacalles", "Sí, para bajar pasajeros",
       "Sí, por la noche", "Solo las motocicletas"],
      "Los vehículos no podrán ser detenidos en las bocacalles",
      keys=["no podran ser detenidos en las bocacalles", "si, para bajar pasajeros",
            "si, por la noche", "solo las motocicletas"]),
    f(DOC_MUN, "Art. 66", "Prioridades de paso",
      "Al llegar a una encrucijada sin semáforo ni agente, ¿qué debe hacer el conductor?",
      ["Reducir la velocidad y ceder el paso al vehículo que venga por su derecha",
       "Acelerar para pasar primero", "Tocar bocina y seguir", "Detenerse siempre 10 segundos"],
      "debe en todos los casos reducir sensiblemente la velocidad y tiene la obligación de ceder espontáneamente el paso a todo vehículo que se le presente por una calle avenida o camino situado a su derecha",
      keys=["reducir sensiblemente la velocidad y tiene la obligacion de ceder espontaneamente el paso a todo vehiculo que se le presente por una calle avenida o camino situado a su derecha",
            "acelerar para pasar primero", "tocar bocina y seguir",
            "detenerse siempre 10 segundos"]),
    f(DOC_MUN, "Art. 67", "Reglas de circulación",
      "¿En qué casos debe efectuarse la circulación marcha atrás?",
      ["Solo en los casos estrictamente necesarios", "Siempre que se desee",
       "Para adelantar a otro vehículo", "En todas las encrucijadas"],
      "La circulación marcha atrás deberá efectuarse en los casos estrictamente necesarios",
      keys=["en los casos estrictamente necesarios", "siempre que se desee",
            "para adelantar a otro vehiculo", "en todas las encrucijadas"]),
    f(DOC_MUN, "Art. 68", "Reglas de circulación",
      "Al salir a la vía pública desde un inmueble atravesando la acera, ¿a qué velocidad debe hacerlo el conductor?",
      ["A paso de hombre", "A más de 30 km/h", "A la velocidad máxima de la calle", "Sin límite"],
      "ha de hacerlo a paso de hombre",
      keys=["a paso de hombre", "a mas de 30 km/h", "a la velocidad maxima de la calle", "sin limite"]),
    f(DOC_MUN, "Art. 69", "Reglas de circulación",
      "¿Por dónde pueden los vehículos entrar o salir de la calzada?",
      ["Solo por los lugares destinados al efecto", "Por cualquier lugar", "Solo por la banquina",
       "Por las veredas"],
      "no saldrán de la calzada ni entrarán a ella, sino por los lugares destinados al efecto",
      keys=["por los lugares destinados al efecto", "por cualquier lugar", "solo por la banquina",
            "por las veredas"]),
    f(DOC_MUN, "Art. 70", "Prioridades de paso",
      "¿A qué vehículos debe cederles el paso o detenerse el conductor?",
      ["A bomberos, ambulancias, policías y fuerzas armadas en cumplimiento de su función",
       "Solo a los taxis", "Solo a los camiones", "A ningún vehículo"],
      "para no entorpecer la circulación de los vehículos bomberos, ambulancias, policías y fuerzas armadas",
      keys=["vehiculos bomberos, ambulancias, policias y fuerzas armadas", "solo a los taxis",
            "solo a los camiones", "a ningun vehiculo"]),
    f(DOC_MUN, "Art. 73", "Documentación y requisitos",
      "¿Puede el dueño de un vehículo entregar su conducción a una persona sin habilitación?",
      ["No, no puede entregarla a quien no acredite estar habilitado", "Sí, si el dueño va al lado",
       "Sí, en calles de tierra", "Solo de día"],
      "no podrán entregar la conducción del mismo a quien no acredite estar habilitado",
      keys=["no podran entregar la conduccion del mismo a quien no acredite estar habilitado",
            "si, si el dueno va al lado", "si, en calles de tierra", "solo de dia"]),
    f(DOC_MUN, "Art. 83", "Reglas de circulación",
      "En vías de más de dos carriles por mano, ¿cómo debe circular el vehículo?",
      ["Permanenciendo en un mismo carril y por el centro de éste", "Cambiando de carril constantemente",
       "Por el carril izquierdo siempre", "Por la banquina"],
      "Se debe circular permaneciendo en un mismo carril y por el centro de éste",
      keys=["permaneciendo en un mismo carril y por el centro de este",
            "cambiando de carril constantemente", "por el carril izquierdo siempre", "por la banquina"]),
    f(DOC_MUN, "Art. 84", "Reglas de circulación",
      "En una autopista, ¿para qué se utiliza el carril extremo izquierdo?",
      ["Para desplazarse a la máxima velocidad admitida y para adelantamientos", "Para estacionar",
       "Para circular a baja velocidad", "Para carga y descarga"],
      "El carril extremo izquierdo se utilizará para el desplazamiento a la máxima velocidad admitida por la vía y a maniobras de adelantamiento",
      keys=["desplazamiento a la maxima velocidad admitida por la via y a maniobras de adelantamiento",
            "para estacionar", "para circular a baja velocidad", "para carga y descarga"]),
    f(DOC_MUN, "Art. 84", "Reglas de circulación",
      "¿Quiénes no pueden circular por una autopista?",
      ["Peatones, vehículos de tracción a sangre, ciclomotores y maquinaria especial",
       "Solo los automóviles", "Solo los camiones", "Las motocicletas"],
      "No pueden circular peatones, vehículos propulsados por el conductor, vehículos de tracción a sangre, ciclomotores y maquinaria espacial",
      keys=["peatones, vehiculos propulsados por el conductor, vehiculos de traccion a sangre, ciclomotores y maquinaria espacial",
            "solo los automoviles", "solo los camiones", "las motocicletas"]),
    f(DOC_MUN, "Art. 86", "Reglas de circulación",
      "¿Está permitido conducir utilizando auriculares o sistemas de comunicación manual continua?",
      ["No, está prohibido", "Sí, con un solo auricular", "Solo en viajes largos", "Solo de noche"],
      "Conducir utilizando auriculares y sistemas de comunicación de operación manual continua",
      keys=["conducir utilizando auriculares y sistemas de comunicacion de operacion manual continua",
            "si, con un solo auricular", "solo en viajes largos", "solo de noche"]),
    f(DOC_MUN, "Art. 86", "Reglas de circulación",
      "¿Se puede circular con cadenas, grapas o tetones metálicos que dañen la calzada?",
      ["No, está prohibido salvo en barro, nieve o hielo", "Sí, siempre", "Sí, en avenidas",
       "Solo con permiso verbal"],
      "Circular con vehículos con banda de rodamiento metálicas o con grapas, tetones, cadenas, uñas, u otro elemento que dañe la calzada, salvo sobre el barro, nieve o hielo",
      keys=["salvo sobre el barro, nieve o hielo", "si, siempre", "si, en avenidas",
            "solo con permiso verbal"]),
    f(DOC_MUN, "Art. 97", "Estacionamiento",
      "¿Qué puede hacer la autoridad con un vehículo indebidamente estacionado?",
      ["Retirarlo de la vía pública a costa del infractor", "Dejarlo allí sin sanción",
       "Solo colocar una multa", "Requisar la licencia del acompañante"],
      "podrá ser retirado de la vía pública por las autoridades municipales a costa del infractor",
      keys=["retirado de la via publica por las autoridades municipales a costa del infractor",
            "dejarlo alli sin sancion", "solo colocar una multa",
            "requisar la licencia del acompanante"]),
    f(DOC_MUN, "Art. 104", "Reglas de circulación",
      "¿Está permitido detener el vehículo por propia voluntad en medio de la calzada para tomar o dejar pasajeros?",
      ["No, está prohibido", "Sí, si es rápido", "Sí, de noche", "Solo las motos"],
      "Esta prohibido detener un vehículo por propia voluntad en medio de la calzada aún cuando sea para tomar o dejar pasajeros",
      keys=["detener un vehiculo por propia voluntad en medio de la calzada", "si, si es rapido",
            "si, de noche", "solo las motos"]),
    f(DOC_MUN, "Art. 105", "Reglas de circulación",
      "¿Está permitido competir en velocidad con otro vehículo en la vía pública?",
      ["No, está totalmente prohibido", "Sí, si ambos aceptan", "Solo en avenidas", "Solo de día"],
      "Queda totalmente prohibido competir en velocidad con otro vehículo en la vía pública",
      keys=["totalmente prohibido competir en velocidad con otro vehiculo en la via publica",
            "si, si ambos aceptan", "solo en avenidas", "solo de dia"]),
    f(DOC_MUN, "Art. 106", "Velocidades",
      "En una encrucijada urbana sin semáforo, ¿cuál es la velocidad precautoria máxima?",
      ["30 km/h", "40 km/h", "20 km/h", "60 km/h"],
      "En las encrucijadas urbanas sin semáforo: La velocidad precautoria nunca superior a 30 km./h",
      keys=["nunca superior a 30 km./h", "40 km/h", "20 km/h", "60 km/h"]),
    f(DOC_MUN, "Art. 106", "Velocidades",
      "En proximidad de establecimientos escolares en funcionamiento, ¿cuál es la velocidad precautoria máxima?",
      ["20 km/h", "30 km/h", "40 km/h", "60 km/h"],
      "En proximidad de establecimientos escolares, deportivos y de gran afluencia de personas: Velocidad precautoria no mayor a 20 Km./h durante su funcionamiento",
      keys=["no mayor a 20 km./h durante su funcionamiento", "30 km/h", "40 km/h", "60 km/h"]),
    f(DOC_MUN, "Art. 107", "Velocidades",
      "En zona urbana y autopistas, ¿cuál es el límite mínimo de velocidad?",
      ["La mitad del máximo fijado para cada tipo de vía", "El máximo fijado", "40 km/h siempre",
       "No hay mínimo"],
      "En zona urbana y autopistas: La mitad del máximo fijado para cada tipo de vías",
      keys=["la mitad del maximo fijado para cada tipo de vias", "el maximo fijado", "40 km/h siempre",
            "no hay minimo"]),
    f(DOC_MUN, "Art. 109", "Transporte",
      "¿Pueden las cargas generales sobresalir de la parte más saliente del vehículo?",
      ["No, no pueden sobresalir", "Sí, hasta 50 cm", "Sí, hasta 1 metro", "Sí, sin límite"],
      "Las cargas generales no podrán sobresalir dela parte más salientes del vehículo",
      keys=["no podran sobresalir", "si, hasta 50 cm", "si, hasta 1 metro", "si, sin limite"]),
    f(DOC_MUN, "Art. 112", "Transporte",
      "¿Cuántos pasajeros pueden transportar los vehículos de transporte escolar?",
      ["No más pasajeros que plazas", "Hasta 5 pasajeros de pie", "El doble de las plazas",
       "Sin límite"],
      "No llevarán más pasajeros que plazas",
      keys=["no llevaran mas pasajeros que plazas", "hasta 5 pasajeros de pie",
            "el doble de las plazas", "sin limite"]),
    f(DOC_MUN, "Art. 116", "Transporte",
      "¿Qué debe hacer un vehículo que transporta sustancias peligrosas al llegar a un paso a nivel?",
      ["Detenerse para cruzarlo", "Acelerar para cruzar rápido", "Tocar bocina y seguir",
       "Solo reducir la velocidad"],
      "Al llegar a un paso a nivel el vehículo deberá ser detenido para cruzarlo",
      keys=["debera ser detenido para cruzarlo", "acelerar para cruzar rapido", "tocar bocina y seguir",
            "solo reducir la velocidad"]),
    f(DOC_MUN, "Art. 121", "Transporte",
      "¿Qué debe llevar durante el día un vehículo que transporta explosivos o inflamables?",
      ["Una bandera roja de 25 a 40 cm", "Una bandera verde de 1 metro", "Solo balizas azules",
       "Ninguna señal"],
      "deberán llevar durante el día una bandera roja de 25 a 40 cm",
      keys=["bandera roja de 25 a 40 cm", "bandera verde de 1 metro", "solo balizas azules",
            "ninguna senal"]),
    f(DOC_MUN, "Art. 130", "Transporte",
      "¿Cuántos kilogramos de gas licuado pueden transportarse como máximo en un camión de garrafas?",
      ["Tres mil kilogramos", "Mil kilogramos", "Cinco mil kilogramos", "Diez mil kilogramos"],
      "solo podrán transportarse hasta tres mil (3000) kilogramos de gas licuado",
      keys=["tres mil (3000) kilogramos de gas licuado", "mil kilogramos", "cinco mil kilogramos",
            "diez mil kilogramos"]),
    f(DOC_MUN, "Art. 131", "Transporte",
      "¿Cuántos matafuegos deben llevar los camiones que transportan sustancias peligrosas?",
      ["Dos: uno en la cabina y otro en la caja portante", "Uno solo", "Tres", "Ninguno"],
      "deberán estar provistos de dos matafuegos: uno de gas carbónico de 1 Kg en la cabina y otro del mismo tipo de polvo seco de 5 kg. en la caja portante",
      keys=["dos matafuegos: uno de gas carbonico de 1 kg en la cabina y otro del mismo tipo de polvo seco de 5 kg. en la caja portante",
            "uno solo", "tres", "ninguno"]),
    f(DOC_MUN, "Art. 132", "Estacionamiento",
      "¿Puede estacionarse en la vía pública un vehículo de transporte con garrafas llenas o vacías?",
      ["No, no puede guardarse ni mantenerse estacionado", "Sí, por menos de una hora",
       "Sí, de noche", "Solo con permiso"],
      "No podrá guardarse en lugar alguno ni mantenerse estacionado en fa vía pública ningún vehículo de transporte con garrafas llenas o vacías",
      keys=["no podra guardarse en lugar alguno ni mantenerse estacionado en fa via publica",
            "si, por menos de una hora", "si, de noche", "solo con permiso"]),
    f(DOC_MUN, "Art. 151", "Reglas de circulación",
      "¿Está permitido el tránsito de jinetes en las calles pavimentadas de Corrientes?",
      ["No, está totalmente prohibido salvo excepciones", "Sí, siempre", "Solo de día",
       "Solo en avenidas"],
      "Queda totalmente prohibido el tránsito de jinetes en todas las calles pavimentadas de la ciudad",
      keys=["totalmente prohibido el transito de jinetes en todas las calles pavimentadas de la ciudad",
            "si, siempre", "solo de dia", "solo en avenidas"]),
    f(DOC_MUN, "Art. 153", "Reglas de circulación",
      "¿A qué velocidad deben marchar los animales de tiro?",
      ["No mayor que su trote normal", "Al galope", "A más de 60 km/h", "Sin límite"],
      "Los animales de tiro no marcharán a mayor velocidad que la de su trote normal",
      keys=["no marcharan a mayor velocidad que la de su trote normal", "al galope",
            "a mas de 60 km/h", "sin limite"]),
    f(DOC_MUN, "Art. 154", "Bicicletas",
      "¿Dónde está prohibida la circulación de bicicletas en Corrientes?",
      ["En todas las calles de doble mano, salvo excepción", "Solo en avenidas", "Solo de noche",
       "En ninguna calle"],
      "Queda prohibida la circulación de bicicletas en todas las calles de doble mano de la ciudad",
      keys=["prohibida la circulacion de bicicletas en todas las calles de doble mano de la ciudad",
            "solo en avenidas", "solo de noche", "en ninguna calle"]),
    f(DOC_MUN, "Art. 156", "Bicicletas",
      "¿Pueden los ciclistas tomarse de otros vehículos en circulación?",
      ["No, está totalmente prohibido", "Sí, para ahorrar esfuerzo", "Solo en subidas", "Solo de día"],
      "Tomarse de otros vehículos que están en circulación",
      keys=["tomarse de otros vehiculos que estan en circulacion", "si, para ahorrar esfuerzo",
            "solo en subidas", "solo de dia"]),
    f(DOC_MUN, "Art. 157", "Bicicletas",
      "¿Puede circular una bicicleta sin patente en Corrientes?",
      ["No, queda prohibida su circulación", "Sí, siempre", "Solo de día",
       "Solo en calles de tierra"],
      "Queda prohibida la circulación de bicicletas y triciclos que no se hallen munidos de la patente",
      keys=["prohibida la circulacion de bicicletas y triciclos que no se hallen munidos de la patente",
            "si, siempre", "solo de dia", "solo en calles de tierra"]),
    f(DOC_MUN, "Art. 164", "Seguridad del vehículo",
      "¿Qué antigüedad máxima pueden tener los vehículos de emergencia en Corrientes?",
      ["15 años", "10 años", "20 años", "5 años"],
      "no excederán los 15 años de antigüedad",
      keys=["15 anos de antiguedad", "10 anos", "20 anos", "5 anos"]),
    f(DOC_MUN, "Art. 167", "Accidentes",
      "En un accidente de tránsito, ¿quién goza del beneficio de la duda?",
      ["El peatón", "El conductor profesional", "El propietario del vehículo", "La aseguradora"],
      "El peatón goza del beneficio de la duda y presunciones en su favor",
      keys=["peaton goza del beneficio de la duda y presunciones en su favor", "conductor profesional",
            "propietario del vehiculo", "aseguradora"]),
    f(DOC_MUN, "Art. 168", "Accidentes",
      "¿Qué debe hacer obligatoriamente un partícipe de un accidente de tránsito?",
      ["Detenerse inmediatamente y suministrar sus datos", "Seguir si no hubo heridos",
       "Solo avisar a su seguro", "Nada si no hay daños"],
      "Es obligatorio para partícipes de un accidente de tránsito: a) Detenerse inmediatamente; b) Suministrar los datos de su licencia de conductor y del seguro obligatorio",
      keys=["detenerse inmediatamente", "seguir si no hubo heridos", "solo avisar a su seguro",
            "nada si no hay danos"]),
    f(DOC_MUN, "Art. 189", "Alcohol y seguridad",
      "¿Qué consecuencia tiene negarse a realizar la prueba de alcoholemia o drogas?",
      ["Constituye falta", "No tiene consecuencia", "Solo una advertencia", "Se considera un derecho"],
      "La negativa a realizar la prueba constituye falta",
      keys=["negativa a realizar la prueba constituye falta", "no tiene consecuencia",
            "solo una advertencia", "se considera un derecho"]),
    f(DOC_MUN, "Art. 190", "Faltas y sanciones",
      "¿A partir de qué edad una persona es responsable por las faltas de tránsito en Corrientes?",
      ["Mayores de 14 años", "Mayores de 18 años", "Mayores de 21 años", "Mayores de 16 años"],
      "Los mayores de 14 años",
      keys=["los mayores de 14 anos", "mayores de 18 anos", "mayores de 21 anos", "mayores de 16 anos"]),
    f(DOC_MUN, "Art. 242", "Prioridades de paso",
      "En la rotonda de la Virgen de Itatí, ¿quién tiene prioridad?",
      ["Los vehículos que ya circulan por la rotonda", "Los que ingresan a la rotonda", "Los peatones",
       "Los vehículos de mayor porte"],
      "deberán ceder el paso a los vehículos que se encuentren transitando por la misma",
      keys=["ceder el paso a los vehiculos que se encuentren transitando por la misma",
            "los que ingresan a la rotonda", "los peatones", "los vehiculos de mayor porte"]),
    f(DOC_MUN, "Art. 244", "Transporte",
      "¿Está permitido el ascenso o descenso de pasajeros fuera de los lugares autorizados?",
      ["No, está totalmente prohibido", "Sí, en cualquier lugar", "Solo de noche", "Solo para taxis"],
      "Queda totalmente prohibido el ascenso o descenso de pasajeros a vehículos de transporte urbano de pasajeros en lugares que no estén debidamente autorizados por la autoridad competente",
      keys=["totalmente prohibido el ascenso o descenso de pasajeros a vehiculos de transporte urbano de pasajeros en lugares que no esten debidamente autorizados",
            "si, en cualquier lugar", "solo de noche", "solo para taxis"]),
    f(DOC_MUN, "Art. 246", "Transporte",
      "En el corredor del Puente General Belgrano, ¿por cuántos carriles deben circular los vehículos?",
      ["Por un solo carril, salvo excepción", "Por dos carriles", "Por cualquier carril", "Por la banquina"],
      "deberán hacerlo por un solo carril de circulación, evitando pasarse a otro salvo que sea único modo de llegar a destino",
      keys=["por un solo carril de circulacion", "por dos carriles", "por cualquier carril",
            "por la banquina"]),
    f(DOC_MUN, "Art. 248", "Transporte",
      "¿Está permitido el ascenso o descenso de pasajeros de unidades de media y larga distancia en el corredor del Puente General Belgrano?",
      ["No, está totalmente prohibido", "Sí, en cualquier punto", "Solo de día", "Solo con reserva"],
      "Queda totalmente prohibido el ascenso y descenso de pasajeros de las unidades de media y larga distancia de todo el trayecto",
      keys=["totalmente prohibido el ascenso y descenso de pasajeros de las unidades de media y larga distancia de todo el trayecto",
            "si, en cualquier punto", "solo de dia", "solo con reserva"]),
    f(DOC_MUN, "Art. 250", "Estacionamiento",
      "¿Está permitido estacionar vehículos destinados a la venta en el corredor del Puente General Belgrano?",
      ["No, está totalmente prohibido", "Sí, solo los fines de semana", "Sí, en el carril derecho",
       "Solo con permiso municipal"],
      "Queda totalmente prohibido el estacionamiento de vehículos destinados a su venta en todo el trayecto del CORREDOR",
      keys=["totalmente prohibido el estacionamiento de vehiculos destinados a su venta en todo el trayecto",
            "si, solo los fines de semana", "si, en el carril derecho", "solo con permiso municipal"]),
]


# ---------------------------------------------------------------------------
# Utilidades de extracción y validación
# ---------------------------------------------------------------------------

_UNIDADES = ["cero", "uno", "dos", "tres", "cuatro", "cinco", "seis", "siete",
             "ocho", "nueve", "diez", "once", "doce", "trece", "catorce",
             "quince", "dieciséis", "diecisiete", "dieciocho", "diecinueve",
             "veinte", "veintiuno", "veintidós", "veintitrés", "veinticuatro",
             "veinticinco", "veintiséis", "veintisiete", "veintiocho", "veintinueve"]
_DECENAS = ["", "", "", "treinta", "cuarenta", "cincuenta", "sesenta", "setenta",
            "ochenta", "noventa"]
_CENTENAS = ["", "ciento", "doscientos", "trescientos", "cuatrocientos",
             "quinientos", "seiscientos", "setecientos", "ochocientos", "novecientos"]


def numero_a_letras(n: int) -> str:
    """Convierte 0..9999 a palabras en español (suficiente para las normas)."""
    if n < 0 or n > 9999:
        return str(n)
    if n < 30:
        return _UNIDADES[n]
    if n < 100:
        d, u = divmod(n, 10)
        return _DECENAS[d] + (" y " + _UNIDADES[u] if u else "")
    if n < 1000:
        c, r = divmod(n, 100)
        if c == 1 and r == 0:
            return "cien"
        return _CENTENAS[c] + (" " + numero_a_letras(r) if r else "")
    m, r = divmod(n, 1000)
    prefijo = "mil" if m == 1 else numero_a_letras(m) + " mil"
    return prefijo + (" " + numero_a_letras(r) if r else "")


def _formas_clave(clave: str) -> list[str]:
    """
    Variantes de una clave para tolerar cifras escritas con letras, paréntesis
    o separadores de miles. El texto guardado siempre será una variante que
    exista literalmente en la cita (o que no exista, para los distractores).
    """
    base = ni.normalizar(clave)
    formas = {base}
    for m in re.finditer(r"\d+(?:[.,]\d+)*", base):
        bruto = m.group(0)
        limpio = re.sub(r"[.,]", "", bruto)
        if not limpio.isdigit():
            continue
        n = int(limpio)
        letras = numero_a_letras(n)
        # "veintiuno años" se escribe "veintiún años"; también "treinta y un años"
        letras_apocopadas = {
            letras,
            letras.replace("veintiuno", "veintiun"),
            re.sub(r"\buno\b", "un", letras),
        }
        reemplazos = {
            str(n), f"({n})", f"{n})", f"({n}", *letras_apocopadas,
        }
        for forma in letras_apocopadas:
            reemplazos.add(f"{forma} ({n})")
            reemplazos.add(f"{forma} {n}")
            reemplazos.add(f"{n} ({forma})")
        # conservar el formato original (3.500) además de las variantes
        reemplazos.add(bruto)
        for rep in reemplazos:
            formas.add(base[:m.start()] + rep + base[m.end():])
    # variantes habituales de unidades de velocidad
    for viejo, nuevos in {
        "km/h": ["km/h", "km./h", "kms/h", "km/hora", "kilometros por hora"],
        "km./h": ["km./h", "km/h", "kms/h", "kilometros por hora"],
    }.items():
        if viejo in base:
            for nuevo in nuevos:
                formas.add(base.replace(viejo, nuevo))
    return sorted(formas, key=len)


def _clave_variantes_presente(clave: str, cita_n: str) -> list[str]:
    return [f for f in _formas_clave(clave) if ni._clave_presente(f, cita_n)]


def _respaldadas(claves: list[str], cita_n: str) -> list[int]:
    return [i for i, k in enumerate(claves) if _clave_variantes_presente(k, cita_n)]


def _normalizar_mapa(texto: str):
    """Normaliza y devuelve (texto_normalizado, mapa_a_índice_original)."""
    chars, mapa = [], []
    espacio_previo = False
    for i, ch in enumerate(texto):
        descompuesto = unicodedata.normalize("NFKD", ch)
        limpio = "".join(c for c in descompuesto if not unicodedata.combining(c)).lower()
        for c in limpio:
            if c.isspace():
                if espacio_previo:
                    continue
                c = " "
                espacio_previo = True
            else:
                espacio_previo = False
            chars.append(c)
            mapa.append(i)
    inicio, fin = 0, len(chars)
    while inicio < fin and chars[inicio] == " ":
        inicio += 1
    while fin > inicio and chars[fin - 1] == " ":
        fin -= 1
    return "".join(chars[inicio:fin]), mapa[inicio:fin]


def _limites_candidatos(texto: str, inicio: int, fin: int) -> list[tuple[int, int]]:
    """Devuelve tramos candidatos que contienen [inicio, fin], del más corto al más largo."""
    candidatos: list[tuple[int, int]] = []

    def anterior(patron: str, desde: int) -> int:
        return max((m.end() for m in re.finditer(patron, texto[:desde])), default=0)

    def siguiente(patron: str, desde: int) -> int:
        m = re.search(patron, texto[desde:])
        return desde + m.start() if m else len(texto)

    # cláusula separada por punto y coma, salto de línea o punto seguido de espacio
    a = max(anterior(r"[;\n]", inicio), anterior(r"(?<=[.!?])\s+", inicio))
    b = min(siguiente(r"[;\n]", fin), siguiente(r"(?<=[.!?])\s+", fin))
    if a <= inicio and b >= fin:
        candidatos.append((a, b))

    # oración (mismos límites, pero incluyendo el signo)
    a2 = anterior(r"(?<=[.!?])\s+", inicio)
    b2 = siguiente(r"(?<=[.!?])\s+", fin)
    if a2 <= inicio and b2 >= fin:
        candidatos.append((a2, max(b2, fin)))

    # tramo entre comas
    a3 = max(anterior(r"[,;]", inicio), anterior(r"\n", inicio))
    b3 = min(siguiente(r"[,;]", fin), siguiente(r"\n", fin))
    if a3 <= inicio and b3 >= fin:
        candidatos.append((a3, b3))

    # ventanas de contexto acotadas
    for radio in (120, 220, 360, 600):
        a4 = max(0, inicio - radio)
        b4 = min(len(texto), fin + radio)
        # ampliar hasta límites de palabra
        while a4 > 0 and texto[a4 - 1].isalnum():
            a4 -= 1
        while b4 < len(texto) and texto[b4].isalnum():
            b4 += 1
        candidatos.append((a4, b4))

    # únicos, ordenados por longitud
    vistos, salida = set(), []
    for c in candidatos:
        if c not in vistos and c[0] <= inicio and c[1] >= fin:
            vistos.add(c)
            salida.append(c)
    salida.sort(key=lambda c: c[1] - c[0])
    return salida


def extraer_cita(doc, anchor: str, claves: list[str]) -> tuple[str, list[str]] | None:
    """
    Busca el ancla en el documento y devuelve (cita textual, claves ajustadas).
    La cita es un fragmento REAL del documento; las claves se ajustan a la
    forma que aparece en ese fragmento (por ejemplo, "65 años" -> "sesenta y cinco años").
    """
    texto = doc.texto
    norm, mapa = _normalizar_mapa(texto)
    anchor_n = ni.normalizar(anchor)
    if not anchor_n or anchor_n not in norm:
        return None

    inicios = [m.start() for m in re.finditer(re.escape(anchor_n), norm)]
    for pos in inicios:
        ini_orig = mapa[pos]
        fin_orig = mapa[min(pos + len(anchor_n), len(mapa)) - 1] + 1
        for a, b in _limites_candidatos(texto, ini_orig, fin_orig):
            cita = texto[a:b]
            cita_n = ni.normalizar(cita)
            if cita_n not in doc.texto_normalizado():
                continue
            if _respaldadas(claves, cita_n) != [0]:
                continue
            # elegir la forma más corta que exista literalmente para la correcta
            formas_ok = _clave_variantes_presente(claves[0], cita_n)
            if not formas_ok:
                continue
            claves_ok = [formas_ok[0]]
            for k in claves[1:]:
                if _clave_variantes_presente(k, cita_n):
                    break
                claves_ok.append(ni.normalizar(k))
            else:
                return cita, claves_ok
    return None


def _recortar(texto: str, max_len: int = 170) -> tuple[str, str]:
    """Devuelve (clave, opción_visible) a partir de un texto largo."""
    t = re.sub(r"\s+", " ", texto or "").strip()
    t = re.sub(r"^(?:\d+[\).\-]\s*)+", "", t)
    partes = re.split(r"(?<=[.!?])\s+", t)
    elegido = next((p for p in partes if len(p) >= 20), t)
    if len(elegido) > max_len:
        corte = elegido.rfind(" ", 0, max_len)
        if corte < 40:
            corte = max_len
        elegido = elegido[:corte].rstrip(" ,;:.-")
        return elegido, elegido + "…"
    elegido = elegido.rstrip(" ,;:.-")
    return elegido, elegido


def _slug(texto: str, max_len: int = 70) -> str:
    s = ni.normalizar(texto)
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s[:max_len] or "pregunta"


# ---------------------------------------------------------------------------
# Señales del Anexo L
# ---------------------------------------------------------------------------

def _parsear_senales(texto: str) -> list[dict]:
    """Extrae las señales del Anexo L con su cita textual exacta."""
    marcas = list(re.finditer(r"a\)\s*CONFORMACI[OÓ]N F[IÍ]SICA", texto, re.I))
    if not marcas:
        return []

    # encabezados de señal: R.1 / P.5 / I.12, opcionalmente R.12/13
    encabezados = []
    for m in re.finditer(r"(?m)^[ \t]*([RPI])\.\s*([lI1]|\d+)(?:\s*/\s*(\d+))?\s*[.:\-]?\s*(.*)$", texto):
        letra, num, num2, titulo = m.group(1), m.group(2), m.group(3), m.group(4).strip(" .;:-")
        if letra in "PI" and num.lower() == "l":
            num = "1"
        codigo = f"{letra}.{num}" + (f"/{num2}" if num2 else "")
        if not titulo or re.search(r"\bH\.\d", titulo):
            continue
        encabezados.append({"codigo": codigo, "titulo": titulo, "inicio": m.start()})

    senales = []
    for idx, marca in enumerate(marcas):
        # encabezado más cercano antes de la marca
        previos = [h for h in encabezados if h["inicio"] < marca.start()]
        if not previos:
            continue
        cab = previos[-1]
        # el encabezado debe estar relativamente cerca (evita falsos positivos)
        if marca.start() - cab["inicio"] > 500:
            continue
        # fin: comienzo del siguiente encabezado, o de la siguiente marca
        siguientes = [h["inicio"] for h in encabezados if h["inicio"] > marca.start()]
        fin = min(siguientes) if siguientes else len(texto)
        if idx + 1 < len(marcas):
            fin = min(fin, marcas[idx + 1].start())

        bloque = texto[marca.end():fin]
        sm = re.search(r"b\)\s*SIGNIFICADO\s*:?", bloque, re.I)
        if not sm:
            continue
        um = re.search(r"c\)\s*UBICACI[OÓ]N\s*:?", bloque[sm.end():], re.I)
        dm = re.search(r"d\)\s*OBSERVACIONES\s*:?", bloque[sm.end():], re.I)
        resto = bloque[sm.end():]
        fin_sig = min([x.start() for x in (um, dm) if x], default=len(resto))
        conf = re.sub(r"\s+", " ", bloque[:sm.start()]).strip(" :;.-")
        sig = re.sub(r"\s+", " ", resto[:fin_sig]).strip(" :;.-")
        if not conf or not sig:
            continue
        cita = texto[cab["inicio"]:fin].strip()
        senales.append({
            "codigo": cab["codigo"],
            "titulo": cab["titulo"],
            "conf": conf,
            "sig": sig,
            "cita": cita,
        })
    return senales


def _elegir_distractores(pool: list[str], cita_n: str, correcta: str, n: int = 3) -> list[str]:
    vistos = {ni.normalizar(correcta)}
    salida = []
    for cand in pool:
        key, visible = _recortar(cand)
        k = ni.normalizar(key)
        if not key or k in vistos or len(key) < 20:
            continue
        if _clave_variantes_presente(key, cita_n):
            continue
        vistos.add(k)
        salida.append((key, visible))
        if len(salida) >= n:
            break
    return salida


def generar_preguntas_senales(texto: str) -> list[dict]:
    senales = _parsear_senales(texto)
    if not senales:
        return []
    por_clase = {"R": [], "P": [], "I": []}
    for s in senales:
        por_clase.setdefault(s["codigo"][0], []).append(s)

    preguntas = []
    for s in senales:
        cita_n = ni.normalizar(s["cita"])
        clase = s["codigo"][0]
        pool_sig = [o["sig"] for o in senales if o is not s]
        pool_conf = [o["conf"] for o in senales if o is not s]
        # priorizar la misma clase para distractores más verosímiles
        pool_sig.sort(key=lambda x: 0 if x in [o["sig"] for o in por_clase.get(clase, [])] else 1)
        pool_conf.sort(key=lambda x: 0 if x in [o["conf"] for o in por_clase.get(clase, [])] else 1)

        # 1) significado
        key, visible = _recortar(s["sig"])
        if len(key) >= 20 and ni._clave_presente(key, cita_n):
            distractores = _elegir_distractores(pool_sig, cita_n, visible)
            if len(distractores) == 3:
                preguntas.append({
                    "categoria": "Señales viales",
                    "norma": DOC_ANEXO,
                    "articulo": "",
                    "enunciado": f"¿Cuál es el significado de la señal {s['codigo']} ({s['titulo']})?",
                    "opciones": [visible] + [v for _, v in distractores],
                    "claves": [key] + [k for k, _ in distractores],
                    "correcta": 0,
                    "cita": s["cita"],
                })

        # 2) conformación física (se omiten descripciones relativas: "igual a la anterior")
        if re.match(r"(?i)^(igual|idem|la misma|las mismas|los mismos)\b", s["conf"]):
            continue
        key_c, visible_c = _recortar(s["conf"])
        if len(key_c) >= 25 and ni._clave_presente(key_c, cita_n):
            distractores = _elegir_distractores(pool_conf, cita_n, visible_c)
            if len(distractores) == 3:
                preguntas.append({
                    "categoria": "Señales viales",
                    "norma": DOC_ANEXO,
                    "articulo": "",
                    "enunciado": f"¿Cómo se identifica físicamente la señal {s['codigo']} ({s['titulo']})?",
                    "opciones": [visible_c] + [v for _, v in distractores],
                    "claves": [key_c] + [k for k, _ in distractores],
                    "correcta": 0,
                    "cita": s["cita"],
                })
    return preguntas


# ---------------------------------------------------------------------------
# Construcción del banco
# ---------------------------------------------------------------------------

def _validar_entrada(entrada: dict, docs: list) -> tuple[bool, str]:
    doc = next((d for d in docs if d.nombre == entrada.get("norma")), None)
    if doc is None:
        return False, "documento no encontrado"
    cita_n = ni.normalizar(entrada.get("cita", ""))
    if not cita_n or cita_n not in doc.texto_normalizado():
        return False, "la cita no existe en el documento"
    claves = entrada.get("claves") or []
    if len(entrada.get("opciones", [])) != 4 or len(claves) != 4:
        return False, "se requieren 4 opciones y 4 claves"
    resp = _respaldadas(claves, cita_n)
    if resp != [entrada.get("correcta", 0)]:
        return False, f"opciones respaldadas por la cita: {resp}"
    articulo = (entrada.get("articulo") or "").strip()
    if articulo and doc.articulos and not ni._existe_articulo_con_cita(doc, articulo, cita_n):
        return False, "la cita no está en el artículo indicado"
    return True, ""


def _entrada_desde_hecho(hecho: dict, docs: list, indice: int) -> tuple[dict | None, str]:
    doc = next((d for d in docs if d.nombre == hecho["doc"]), None)
    if doc is None:
        return None, f"documento no encontrado: {hecho['doc']}"
    opciones = list(hecho["opts"])
    claves = list(hecho.get("keys") or opciones)
    cita = (hecho.get("cita") or "").strip()
    if not cita:
        extraido = extraer_cita(doc, hecho["anchor"], claves)
        if extraido is None:
            return None, f"no se encontró una cita válida para el ancla: {hecho['anchor'][:80]}"
        cita, claves = extraido
    entrada = {
        "id": hecho.get("id") or f"{_slug(doc.nombre[:18])}-{_slug(hecho['q'])}-{indice}",
        "categoria": hecho["cat"],
        "jurisdiccion": doc.jurisdiccion,
        "norma": doc.nombre,
        "articulo": hecho.get("art", ""),
        "enunciado": hecho["q"],
        "opciones": opciones,
        "correcta": 0,
        "cita": cita,
        "claves": claves,
    }
    ok, motivo = _validar_entrada(entrada, docs)
    return (entrada, "") if ok else (None, motivo)


def construir_banco() -> tuple[list[dict], list[tuple[str, str]]]:
    docs = ni.cargar_corpus(CORPUS)
    por_nombre = {d.nombre: d for d in docs}

    # banco existente (curado) como base
    existente = []
    if BANCO.exists():
        data = json.loads(BANCO.read_text(encoding="utf-8"))
        existente = data.get("preguntas", data) if isinstance(data, dict) else data
    # La Ord. 7.376 (art. 88) unificó la prescripción en tres años y reemplazó
    # el régimen de la Ord. 3.202 (art. 201), que fijaba un año para las faltas
    # leves. Se descarta esa pregunta obsoleta antes de reconstruir el banco.
    def _obsoleta(p: dict) -> bool:
        return (p.get("norma") == DOC_MUN and p.get("articulo") == "Art. 201")

    preguntas = [dict(p) for p in existente if not _obsoleta(p)]
    vistos = {ni.normalizar(p.get("enunciado", "")) for p in preguntas}
    errores = []

    todos = (FACTORES_NAC + FACTORES_NAC_EXTRA + FACTORES_CERO + FACTORES_PROV +
             FACTORES_MUN + FACTORES_MUN_EXTRA + FACTORES_CONV + FACTORES_PROC)
    for i, hecho in enumerate(todos):
        entrada, motivo = _entrada_desde_hecho(hecho, docs, i)
        if entrada is None:
            errores.append((hecho["q"], motivo))
            continue
        clave = ni.normalizar(entrada["enunciado"])
        if clave in vistos:
            continue
        vistos.add(clave)
        preguntas.append(entrada)

    # señales del Anexo L
    anexo = next((d for d in docs if d.nombre.startswith("Anexo")), None)
    if anexo is not None:
        for i, entrada in enumerate(generar_preguntas_senales(anexo.texto)):
            entrada["id"] = f"senal-{_slug(entrada['enunciado'])}-{i}"
            entrada["jurisdiccion"] = anexo.jurisdiccion
            ok, motivo = _validar_entrada(entrada, docs)
            if not ok:
                errores.append((entrada["enunciado"], motivo))
                continue
            clave = ni.normalizar(entrada["enunciado"])
            if clave in vistos:
                continue
            vistos.add(clave)
            preguntas.append(entrada)

    return preguntas, errores


def main() -> int:
    preguntas, errores = construir_banco()
    salida = {
        "descripcion": (
            "Banco de preguntas de interpretación normativa generado a partir de "
            "los documentos reales de la carpeta recursos. Cada pregunta incluye "
            "una cita textual y claves que permiten re-derivar la respuesta."
        ),
        "total": len(preguntas),
        "preguntas": preguntas,
    }
    BANCO.write_text(json.dumps(salida, ensure_ascii=False, indent=1), encoding="utf-8")

    print(f"Preguntas en el banco: {len(preguntas)}")
    print(f"Entradas descartadas: {len(errores)}")
    for enunciado, motivo in errores[:40]:
        print(f"  - {enunciado[:90]} => {motivo}")
    return 0 if not errores else 1


if __name__ == "__main__":
    raise SystemExit(main())



