import json
import os
from docx import Document

# Configurá tus rutas
RUTA_WORD = "C:\\licencia\\recursos\\senales_de_transito.docx"
CARPETA_IMAGENES = "señales"
ARCHIVO_SALIDA = "senales.json"

doc = Document(RUTA_WORD)
nombres_tecnicos = []

# 1. Extraer textos del Word (detecta si están en párrafos o en una tabla)
if doc.tables:
    for tabla in doc.tables:
        for fila in tabla.rows:
            for celda in fila.cells:
                texto = celda.text.strip()
                # Ignora celdas vacías o títulos cortos si hubiera
                if texto and len(texto) > 2:
                    nombres_tecnicos.append(texto)
else:
    for parrafo in doc.paragraphs:
        texto = parrafo.text.strip()
        if texto:
            nombres_tecnicos.append(texto)

# 2. Emparejar ordenadamente con image1.png, image2.png, etc.
base_datos = []
for i, nombre in enumerate(nombres_tecnicos, start=1):
    # Busca tanto .png como .jpg o .jpeg por si varía la extensión
    ruta_encontrada = None
    for ext in [".png", ".jpg", ".jpeg"]:
        posible_ruta = os.path.join(CARPETA_IMAGENES, f"image{i}{ext}")
        if os.path.exists(posible_ruta):
            ruta_encontrada = posible_ruta
            break

    if ruta_encontrada:
        base_datos.append({
            "id": i,
            "imagen": ruta_encontrada,
            "significado": nombre
        })

# 3. Guardar el JSON estructurado
with open(ARCHIVO_SALIDA, "w", encoding="utf-8") as f:
    json.dump(base_datos, f, ensure_ascii=False, indent=2)

print(f"¡Listo! Se emparejaron {len(base_datos)} señales en '{ARCHIVO_SALIDA}'.")
