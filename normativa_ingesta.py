# -*- coding: utf-8 -*-
"""
normativa_ingesta.py
====================

Capa de datos para la trivia de normativas de tránsito.

- Extrae texto REAL de los documentos de la carpeta ``recursos``
  (PDF con pypdf, Word .docx con python-docx; si no están instalados,
  cae a un corpus JSON previamente generado: ``normativa_corpus.json``).
- Segmenta por artículos (ARTICULO Nº / Art. N).
- Genera preguntas de opción múltiple verificables contra la fuente.
- ``validar_respuesta_contra_fuente`` re-verifica, al responder, que la
  respuesta correcta coincide con el texto original del documento
  (siguiendo la guía ``guia_trivia_corrientes_app.py.txt``).

Tipos de pregunta generados (todos con 4 opciones):
  * ``fuente``   : ¿de qué norma proviene este fragmento textual?
  * ``articulo`` : ¿en qué artículo de tal norma se encuentra este fragmento?
  * ``dato``     : completar un dato numérico real (km/h) verificado en la fuente.

La corrección NO es un flag inventado: se re-deriva del texto original.
"""

from __future__ import annotations

import json
import random
import re
import sys
import unicodedata
from dataclasses import dataclass, field, asdict
from pathlib import Path

# ---------------------------------------------------------------------------
# Nombres legibles / jurisdicción por documento
# ---------------------------------------------------------------------------

NOMBRES_LEGIBLES = {
    "ley_de_transito_n_24_449_0": "Ley Nacional de Tránsito N° 24.449",
    "Argentina_cero Alcohol": "Ley N° 27.714 — Argentina Cero Alcohol (modifica la Ley 24.449)",
    "Ley5037": "Ley Provincial N° 5.037 (Corrientes)",
    "ord_3202-codigo-transito": "Ordenanza N° 3.202 — Código de Tránsito (Municipalidad de Corrientes)",
    "ordenanza_7383_c_digo_de_convivencia": "Ordenanza N° 7.383 — Código de Convivencia (Municipalidad de Corrientes)",
    "Anexo al artículo 22": "Anexo al Artículo 22 — Sistema de Señalización Vial Uniforme (Anexo L)",
}

JURISDICCIONES = {
    "ley_de_transito_n_24_449_0": "Nacional",
    "Argentina_cero Alcohol": "Nacional",
    "Ley5037": "Provincial",
    "ord_3202-codigo-transito": "Municipal",
    "ordenanza_7383_c_digo_de_convivencia": "Municipal",
    "Anexo al artículo 22": "Municipal",
}

# Patrón de inicio de artículo: ARTICULO 51º.- / Art. 51º.- / ARTICULO 3. / Art.48 ...
ART_RE = re.compile(
    r"(?m)^[ \t]*(?:ART[IÍ]CULO|ART\.?|Art\.?)[ \t]*(\d+)[ \t]*[º°oª]?[ \t]*[.\-—:]*[ \t]*",
    re.I,
)

KMH_RE = re.compile(r"(\d+(?:[.,]\d+)?)\s*km/h", re.I)

SENTENCIA_SPLIT_RE = re.compile(r"(?<=[.;:!?])\s+(?=[A-ZÁÉÍÓÚÑ0-9¿¡\"“(])")

# ---------------------------------------------------------------------------
# Modelos
# ---------------------------------------------------------------------------

@dataclass
class Articulo:
    documento: str          # nombre legible
    numero: int | None
    etiqueta: str           # "Art. 51" o "(sin número)"
    texto: str              # cuerpo limpio del artículo
    orden: int = 0


@dataclass
class Documento:
    nombre: str             # nombre legible
    archivo: str            # ruta original
    jurisdiccion: str       # Nacional / Provincial / Municipal
    texto: str              # texto completo limpio
    articulos: list = field(default_factory=list)  # list[Articulo]

    def texto_normalizado(self) -> str:
        cache = self.__dict__.get("_norm_cache")
        if cache is None:
            cache = normalizar(self.texto)
            self.__dict__["_norm_cache"] = cache
        return cache


@dataclass
class Pregunta:
    tipo: str                       # fuente | articulo | dato
    enunciado: str
    opciones: list                  # 4 strings
    correcta: int                   # índice 0..3 (se re-verifica igual)
    fundamento: str                 # cita textual real
    documento: str                  # nombre legible
    articulo: str                   # etiqueta o ""
    jurisdiccion: str = ""
    # datos internos para re-verificar contra la fuente:
    verificacion: dict = field(default_factory=dict)

# ---------------------------------------------------------------------------
# Normalización / limpieza
# ---------------------------------------------------------------------------

def normalizar(texto: str) -> str:
    """Minúsculas, sin acentos, espacios colapsados. Para comparar contra fuente."""
    texto = unicodedata.normalize("NFKD", texto)
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    texto = re.sub(r"\s+", " ", texto)
    return texto.strip().lower()


def limpiar_texto(texto: str) -> str:
    """Limpia ruido típico de PDF/Word sin perder contenido real."""
    texto = texto.replace("\x00", " ").replace("\xa0", " ").replace("\x0c", "\n")
    texto = texto.replace("\r\n", "\n").replace("\r", "\n")
    # comillas tipográficas homogeneizadas visualmente (no afecta verificación)
    lineas = [re.sub(r"[ \t]+", " ", ln).strip() for ln in texto.split("\n")]

    # quitar líneas vacías repetidas y ruido de TOC
    filtradas = []
    for ln in lineas:
        if not ln:
            filtradas.append("")
            continue
        if re.fullmatch(r"\.{3,}.*", ln) or re.search(r"\.{4,}", ln):
            continue  # índice con puntos
        if re.fullmatch(r"[-–—.\s]*\d+[-–—.\s]*", ln):
            continue  # número de página suelto
        if re.fullmatch(r"(?i)(p[áa]g(ina)?\.?\s*\d+|p[áa]g\s*\d+)", ln):
            continue
        filtradas.append(ln)

    # quitar líneas repetidas (encabezados/pies de página corridos)
    conteo = {}
    for ln in filtradas:
        clave = normalizar(ln)
        if len(ln) >= 12 and re.search(r"[a-záéíóúñ]", ln, re.I):
            conteo[clave] = conteo.get(clave, 0) + 1
    resultado = []
    for ln in filtradas:
        clave = normalizar(ln)
        if len(ln) >= 12 and conteo.get(clave, 0) > 3 and not ART_RE.match(ln):
            continue  # header/footer repetido
        resultado.append(ln)

    texto = "\n".join(resultado)
    texto = re.sub(r"\n{3,}", "\n\n", texto)
    return texto.strip()


def nombre_legible(stem: str) -> str:
    if stem in NOMBRES_LEGIBLES:
        return NOMBRES_LEGIBLES[stem]
    bonito = re.sub(r"[_\-]+", " ", stem).strip()
    return bonito[:1].upper() + bonito[1:]


def jurisdiccion_de(stem: str, texto_inicio: str = "") -> str:
    if stem in JURISDICCIONES:
        return JURISDICCIONES[stem]
    s = normalizar(stem + " " + texto_inicio[:500])
    if "ordenanza" in s or "concejo deliberante" in s or "municipalidad" in s:
        return "Municipal"
    if "provincia" in s or "provincial" in s:
        return "Provincial"
    return "Nacional"

# ---------------------------------------------------------------------------
# Extracción de texto (PDF / Word)
# ---------------------------------------------------------------------------

def extraer_texto(ruta: Path) -> str:
    """Extrae texto real del documento. PDF -> pypdf; DOCX -> python-docx."""
    sufijo = ruta.suffix.lower()
    if sufijo == ".pdf":
        return _extraer_pdf(ruta)
    if sufijo == ".docx":
        return _extraer_docx(ruta)
    raise ValueError(f"Formato no soportado: {ruta.name}")


def _extraer_pdf(ruta: Path) -> str:
    try:
        from pypdf import PdfReader
    except ImportError as e:  # pragma: no cover
        raise RuntimeError(
            "Se necesita 'pypdf' para leer PDF (pip install pypdf) "
            "o usar un normativa_corpus.json previamente generado."
        ) from e
    reader = PdfReader(str(ruta))
    partes = []
    for pagina in reader.pages:
        try:
            partes.append(pagina.extract_text() or "")
        except Exception:
            partes.append("")
    return "\n".join(partes)


def _extraer_docx(ruta: Path) -> str:
    W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    try:
        from docx import Document  # python-docx
    except ImportError:
        Document = None

    if Document is not None:
        d = Document(str(ruta))
        parrafos = []
        # recorrer TODO el cuerpo (incluye tablas), en orden de documento
        for p in d.element.body.iter(W + "p"):
            txt = "".join(t.text or "" for t in p.iter(W + "t"))
            parrafos.append(txt)
        return "\n".join(parrafos)

    # fallback puro stdlib: zip + XML
    import zipfile
    import xml.etree.ElementTree as ET

    with zipfile.ZipFile(str(ruta)) as z:
        xml = z.read("word/document.xml")
    root = ET.fromstring(xml)
    parrafos = []
    for p in root.iter(W + "p"):
        txt = "".join((t.text or "") for t in p.iter(W + "t"))
        parrafos.append(txt)
    return "\n".join(parrafos)

# ---------------------------------------------------------------------------
# Segmentación por artículos
# ---------------------------------------------------------------------------

def segmentar_articulos(texto: str, documento: str) -> list:
    matches = list(ART_RE.finditer(texto))
    arts = []
    for i, m in enumerate(matches):
        inicio = m.end()
        fin = matches[i + 1].start() if i + 1 < len(matches) else len(texto)
        cuerpo = texto[inicio:fin].strip()
        numero = int(m.group(1))
        arts.append(Articulo(
            documento=documento,
            numero=numero,
            etiqueta=f"Art. {numero}",
            texto=cuerpo,
            orden=i,
        ))
    return arts

# ---------------------------------------------------------------------------
# Carga de documentos
# ---------------------------------------------------------------------------

def cargar_normativas(carpeta) -> list:
    """Lee todos los PDF/DOCX de la carpeta y devuelve list[Documento]."""
    carpeta = Path(carpeta)
    docs = []
    for ruta in sorted(carpeta.iterdir()):
        if ruta.name.startswith("~$"):
            continue
        if ruta.suffix.lower() not in (".pdf", ".docx"):
            continue
        bruto = extraer_texto(ruta)
        limpio = limpiar_texto(bruto)
        nombre = nombre_legible(ruta.stem)
        juris = jurisdiccion_de(ruta.stem, limpio)
        articulos = segmentar_articulos(limpio, nombre)
        docs.append(Documento(
            nombre=nombre,
            archivo=str(ruta),
            jurisdiccion=juris,
            texto=limpio,
            articulos=articulos,
        ))
    return docs

# ---------------------------------------------------------------------------
# Selección de excerpts de calidad (siempre substring EXACTO de la fuente)
# ---------------------------------------------------------------------------

def _texto_calidad(t: str, minimo: int = 60, maximo: int = 320) -> bool:
    if not (minimo <= len(t) <= maximo):
        return False
    if re.search(r"\.{3,}", t):
        return False
    letras = re.findall(r"[a-záéíóúñA-ZÁÉÍÓÚÑ]", t)
    if len(letras) < 25:
        return False
    digitos = len(re.findall(r"\d", t))
    if digitos / max(len(t), 1) > 0.30:
        return False
    # descartar encabezados en MAYÚSCULAS puros
    sin_dig = re.sub(r"[^A-ZÁÉÍÓÚÑa-záéíóúñ ]", "", t).strip()
    if sin_dig and sin_dig.upper() == sin_dig and len(sin_dig.split()) <= 6:
        return False
    return True


def _excerpto(cuerpo: str, minimo: int = 60, maximo: int = 260) -> str | None:
    """Extrae una oración/fragmento contiguo de calidad de `cuerpo` (substring real)."""
    cuerpo = cuerpo.strip()
    # quitar encabezado de artículo inicial tipo 'VELOCIDAD MAXIMA.' si sobra texto
    candidatos = SENTENCIA_SPLIT_RE.split(cuerpo)
    for cand in candidatos:
        cand = cand.strip()
        if len(cand) > maximo:
            cand = cand[:maximo].rsplit(" ", 1)[0].rstrip(" ,;:.")
            # cortar por espacio mantiene substring contiguo
        # descartar fragmentos que terminan a mitad de enumeración
        if cand.endswith(":") or cand.endswith(",") or cand.endswith(";"):
            continue
        if _texto_calidad(cand, minimo, maximo + 60) and _es_substring(cand, cuerpo):
            return cand
    # fallback: fragmento contiguo del inicio
    if len(cuerpo) >= minimo:
        frag = cuerpo[:maximo].rsplit(" ", 1)[0].rstrip(" ,;.")
        if len(frag) >= minimo and _es_substring(frag, cuerpo):
            return frag
    return None


def _es_substring(frag: str, base: str) -> bool:
    return normalizar(frag) in normalizar(base)

# ---------------------------------------------------------------------------
# Generación de preguntas (siempre verificables)
# ---------------------------------------------------------------------------

def _articulos_utiles(doc: Documento, minimo: int = 80) -> list:
    return [a for a in doc.articulos if len(a.texto.strip()) >= minimo]


def generar_preguntas(docs: list, cantidad: int | None = None, seed: int | None = None) -> list:
    """Genera preguntas de 4 opciones ancladas a texto real de `docs`."""
    rng = random.Random(seed)
    preguntas = []

    nombres = [d.nombre for d in docs]
    juris = {d.nombre: d.jurisdiccion for d in docs}
    norm_docs = {d.nombre: d.texto_normalizado() for d in docs}

    # pool numérico global de km/h (distractores reales, forma literal de la fuente)
    valores_kmh = sorted({m.group(1) for d in docs for m in KMH_RE.finditer(d.texto)})

    # unidades de excerpt por documento
    pool = []  # (doc, articulo|None, excerpt)
    for d in docs:
        arts = _articulos_utiles(d)
        fuentes_texto = arts if arts else [Articulo(d.nombre, None, "(sin número)", d.texto)]
        for a in fuentes_texto:
            exc = _excerpto(a.texto)
            if exc and normalizar(exc) in norm_docs[d.nombre]:
                pool.append((d, a, exc))

    rng.shuffle(pool)

    # normalizados de artículos por documento (cache para checks rápidos)
    arts_norm_doc = {id(a): normalizar(a.texto) for d in docs for a in d.articulos}

    # numeros de articulo por documento para distractores + chequeo de unicidad
    nums_por_doc = {}
    for d in docs:
        nums = [a.numero for a in _articulos_utiles(d) if a.numero is not None]
        nums_por_doc[d.nombre] = nums

    for d, a, exc in pool:
        exc_n = normalizar(exc)

        # ---- TIPO 'fuente': ¿de qué norma proviene el fragmento? ----
        if len(nombres) >= 4:
            # el excerpt debe ser exclusivo del documento
            otros = [n for n in nombres if n != d.nombre]
            if not any(exc_n in norm_docs[n] for n in otros):
                distractores = rng.sample(otros, 3)
                opciones = [d.nombre] + distractores
                rng.shuffle(opciones)
                correcta = opciones.index(d.nombre)
                preguntas.append(Pregunta(
                    tipo="fuente",
                    enunciado=("¿De cuál de las siguientes normativas está extraído "
                               "textualmente el siguiente fragmento?\n\n"
                               f"«{exc}»"),
                    opciones=opciones,
                    correcta=correcta,
                    fundamento=exc,
                    documento=d.nombre,
                    articulo=a.etiqueta if a.numero is not None else "",
                    jurisdiccion=juris.get(d.nombre, ""),
                    verificacion={"tipo": "fuente", "excerpto": exc,
                                  "documento": d.nombre, "correcta_valor": d.nombre},
                ))

        # ---- TIPO 'articulo': ¿en qué artículo se encuentra? ----
        if a.numero is not None:
            nums = nums_por_doc.get(d.nombre, [])
            unico = nums.count(a.numero) == 1
            # el excerpt no debe aparecer en otro artículo del mismo documento
            en_otros_arts = any(
                x is not a and exc_n in arts_norm_doc[id(x)]
                for x in d.articulos
            )
            otras_nums = sorted({n for n in nums if n != a.numero})
            if unico and not en_otros_arts and len(otras_nums) >= 3:
                distractores = [f"Art. {n}" for n in rng.sample(otras_nums, 3)]
                correcta_etq = f"Art. {a.numero}"
                opciones = [correcta_etq] + distractores
                rng.shuffle(opciones)
                correcta = opciones.index(correcta_etq)
                preguntas.append(Pregunta(
                    tipo="articulo",
                    enunciado=("¿En qué artículo de la norma "
                               f"«{d.nombre}» se encuentra el siguiente fragmento?\n\n"
                               f"«{exc}»"),
                    opciones=[f"{o} de {d.nombre}" for o in opciones],
                    correcta=correcta,
                    fundamento=exc,
                    documento=d.nombre,
                    articulo=correcta_etq,
                    jurisdiccion=juris.get(d.nombre, ""),
                    verificacion={"tipo": "articulo", "excerpto": exc,
                                  "documento": d.nombre, "correcta_valor": correcta_etq},
                ))

    # ---- TIPO 'dato': completar dato numérico real (km/h) ----
    KMH_NUM_RE = re.compile(r"(?P<num>\d+(?:[.,]\d+)?)(?P<sp>\s*)km/h", re.I)
    for d in docs:
        arts = _articulos_utiles(d) or [Articulo(d.nombre, None, "", d.texto)]
        for a in arts:
            for m in KMH_NUM_RE.finditer(a.texto):
                valor = m.group("num")  # forma literal en la fuente
                # oración contenedora (contigua en la fuente)
                ini = max(a.texto.rfind(".", 0, m.start()), a.texto.rfind("\n", 0, m.start())) + 1
                fin = a.texto.find(".", m.end())
                fin = len(a.texto) if fin == -1 else fin + 1
                oracion = a.texto[ini:fin].strip()
                if len(oracion) < 25 or len(oracion) > 320:
                    continue
                # evitar ambigüedad: una sola ocurrencia km/h y el valor no repetido
                if len(KMH_NUM_RE.findall(oracion)) != 1:
                    continue
                if oracion.count(valor) != 1:
                    continue
                if normalizar(oracion) not in norm_docs[d.nombre]:
                    continue
                # posición del número dentro de la oración recortada
                # localizar el número en `oracion`
                mm = KMH_NUM_RE.search(oracion)
                if not mm or mm.group("num") != valor:
                    continue
                num_start = mm.start("num")
                num_end = mm.end("num")
                con_blank = oracion[:num_start] + "____" + oracion[num_end:]
                distract_pool = [v for v in valores_kmh if v != valor]
                if len(distract_pool) < 3:
                    continue
                distractores = rng.sample(distract_pool, 3)
                opciones = [valor] + distractores
                rng.shuffle(opciones)
                correcta = opciones.index(valor)
                preguntas.append(Pregunta(
                    tipo="dato",
                    enunciado=("Completa con el dato correcto de la norma "
                               f"«{d.nombre}»"
                               + (f" ({a.etiqueta})" if a.numero is not None else "")
                               + f":\n\n«{con_blank}»"),
                    opciones=opciones,
                    correcta=correcta,
                    fundamento=oracion,
                    documento=d.nombre,
                    articulo=a.etiqueta if a.numero is not None else "",
                    jurisdiccion=juris.get(d.nombre, ""),
                    verificacion={"tipo": "dato", "oracion": oracion,
                                  "oracion_blank": con_blank,
                                  "documento": d.nombre, "correcta_valor": valor,
                                  "marca": "____"},
                ))

    rng.shuffle(preguntas)
    if cantidad is not None:
        preguntas = preguntas[:cantidad]
    return preguntas

# ---------------------------------------------------------------------------
# VALIDACIÓN REAL CONTRA LA FUENTE (no un flag hardcodeado)
# ---------------------------------------------------------------------------

def validar_respuesta_contra_fuente(pregunta: Pregunta, indice_elegido: int, docs: list) -> dict:
    """
    Re-verifica la respuesta elegida contra el texto ORIGINAL del documento.

    Devuelve dict con:
      correcta: bool (re-derivada de la fuente, no del flag almacenado)
      elegida, correcta_valor, fundamento, documento, articulo,
      verificacion_textual: bool (el fragmento existe en la fuente),
      detalle: str
    """
    ver = pregunta.verificacion or {}
    elegida = pregunta.opciones[indice_elegido]

    doc = next((d for d in docs if d.nombre == pregunta.documento), None)
    texto_doc = doc.texto_normalizado() if doc else ""

    tipo = ver.get("tipo", pregunta.tipo)
    correcta_valor = ver.get("correcta_valor", "")
    verificacion_textual = False
    correcta = False
    detalle = ""

    if tipo == "fuente":
        exc = normalizar(ver.get("excerpto", pregunta.fundamento))
        verificacion_textual = bool(texto_doc) and exc in texto_doc
        # el excerpt no puede pertenecer a otra norma
        en_otros = any(
            exc in d.texto_normalizado() for d in docs if d.nombre != pregunta.documento
        )
        correcta = verificacion_textual and not en_otros and elegida == correcta_valor
        detalle = ("El fragmento existe textualmente solo en esta norma."
                   if verificacion_textual and not en_otros
                   else "No se pudo verificar el fragmento en la fuente.")

    elif tipo == "articulo":
        exc = normalizar(ver.get("excerpto", pregunta.fundamento))
        verificacion_textual = bool(texto_doc) and exc in texto_doc
        num_elegido = _extraer_num_articulo(elegida)
        num_real = _extraer_num_articulo(correcta_valor)
        # re-localizar el artículo que contiene el excerpt en la fuente
        art_real = None
        if doc:
            for a in doc.articulos:
                if exc and exc in normalizar(a.texto):
                    art_real = a.numero
                    break
        if art_real is not None:
            num_real = art_real
        correcta = (verificacion_textual and num_elegido is not None
                    and num_real is not None and num_elegido == num_real)
        detalle = (f"El fragmento se localiza en Art. {num_real} de la norma."
                   if verificacion_textual else "No se pudo verificar el fragmento.")

    elif tipo == "dato":
        oracion = ver.get("oracion", pregunta.fundamento)
        oracion_blank = ver.get("oracion_blank", oracion)
        marca = ver.get("marca", "____")
        verificacion_textual = normalizar(oracion) in texto_doc
        # reconstruir la oración insertando la respuesta elegida y verificar en la fuente
        reconstruida = oracion_blank.replace(marca, elegida, 1)
        recon_ok = normalizar(reconstruida) in texto_doc
        correcta = verificacion_textual and recon_ok
        detalle = ("El dato completado reconstruye una oración textual de la norma."
                   if correcta else "El dato no reconstruye la oración original de la norma.")

    else:
        correcta = elegida == pregunta.opciones[pregunta.correcta]

    # cross-check contra el flag almacenado (deben coincidir; manda la fuente)
    coincide_flag = (indice_elegido == pregunta.correcta)

    return {
        "correcta": bool(correcta),
        "elegida": elegida,
        "correcta_valor": correcta_valor,
        "fundamento": pregunta.fundamento,
        "documento": pregunta.documento,
        "articulo": pregunta.articulo,
        "jurisdiccion": pregunta.jurisdiccion,
        "tipo": tipo,
        "verificacion_textual": bool(verificacion_textual),
        "coincide_flag_almacenado": bool(coincide_flag),
        "detalle": detalle,
    }


def _extraer_num_articulo(texto: str) -> int | None:
    m = re.search(r"\d+", texto or "")
    return int(m.group(0)) if m else None

# ---------------------------------------------------------------------------
# Corpus JSON (fuente única de verdad / caché; funciona sin pypdf/docx)
# ---------------------------------------------------------------------------

def guardar_corpus(docs: list, ruta_json) -> None:
    data = {"documentos": [asdict(d) for d in docs]}
    Path(ruta_json).write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")


def _doc_from_dict(d: dict) -> Documento:
    arts = [Articulo(**a) for a in d.get("articulos", [])]
    return Documento(
        nombre=d["nombre"], archivo=d.get("archivo", ""),
        jurisdiccion=d.get("jurisdiccion", ""), texto=d["texto"], articulos=arts,
    )


def cargar_corpus(ruta_json) -> list:
    data = json.loads(Path(ruta_json).read_text(encoding="utf-8"))
    return [_doc_from_dict(d) for d in data.get("documentos", [])]


def cargar_normativas_o_corpus(carpeta, corpus_json) -> list:
    """Intenta leer recursos originales; si falta una lib, usa el corpus JSON."""
    carpeta = Path(carpeta)
    corpus_json = Path(corpus_json)
    try:
        docs = cargar_normativas(carpeta)
        if docs:
            return docs
    except Exception as e:
        print(f"[ingesta] No se pudieron leer recursos originales: {e}", file=sys.stderr)
    if corpus_json.exists():
        print(f"[ingesta] Usando corpus JSON: {corpus_json}", file=sys.stderr)
        return cargar_corpus(corpus_json)
    return []


# ---------------------------------------------------------------------------
# CLI: regenerar corpus
# ---------------------------------------------------------------------------

def main(argv=None):
    argv = argv if argv is not None else sys.argv[1:]
    carpeta = argv[0] if argv else "recursos"
    salida = argv[1] if len(argv) > 1 else "normativa_corpus.json"
    docs = cargar_normativas(carpeta)
    guardar_corpus(docs, salida)
    print(f"{len(docs)} documentos -> {salida}")
    for d in docs:
        print(f"  - {d.nombre} [{d.jurisdiccion}] articulos={len(d.articulos)} chars={len(d.texto)}")
    preguntas = generar_preguntas(docs, seed=12345)
    print(f"preguntas verificables generadas: {len(preguntas)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
