# -*- coding: utf-8 -*-
"""
normativa_ingesta.py
====================

Capa de datos para la trivia de normativas de tránsito.

- Extrae texto REAL de los documentos de la carpeta ``recursos``
  (PDF con pypdf, Word .docx con python-docx; si no están instalados,
  cae a un corpus JSON previamente generado: ``normativa_corpus.json``).
- Segmenta por artículos (ARTICULO Nº / Art. N).
- Carga ``banco_preguntas.json``: preguntas concretas de interpretación
  redactadas a partir de las normas (no consultas de fragmentos).
- ``generar_preguntas`` valida cada pregunta contra el texto real:
  la cita textual debe existir y exactamente una de las claves de las
  opciones debe estar respaldada por esa cita.
- ``validar_respuesta_contra_fuente`` re-verifica, al responder, cuál es la
  única opción respaldada por la cita de la norma
  (siguiendo la guía ``guia_trivia_corrientes_app.py.txt``).

Cada pregunta tiene 4 opciones: una correcta y tres distractores falsos.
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
    "ordenanza_3588_codigo_procedimientos_faltas": "Ordenanza N° 3.588 — Código de Procedimientos de Faltas (Municipalidad de Corrientes — derogada por Ord. 7.377)",
    "ordenanza_7376_codigo_de_procedimiento_prevenci_n_y_sanci_n_de_faltas": "Ordenanza N° 7.376 — Código de Procedimiento para la Prevención y Sanción de Faltas (Municipalidad de Corrientes)",
    "ordenanza_7377_complementaria_codigo_convivencia_procedimiento": "Ordenanza N° 7.377 — Ordenanza Complementaria al Código de Convivencia y al Código de Procedimiento (Municipalidad de Corrientes)",
    "ordenanza_7383_c_digo_de_convivencia": "Ordenanza N° 7.383 — Código de Convivencia (Municipalidad de Corrientes)",
    "Anexo al artículo 22": "Anexo al Artículo 22 — Sistema de Señalización Vial Uniforme (Anexo L)",
}

JURISDICCIONES = {
    "ley_de_transito_n_24_449_0": "Nacional",
    "Argentina_cero Alcohol": "Nacional",
    "Ley5037": "Provincial",
    "ord_3202-codigo-transito": "Municipal",
    "ordenanza_3588_codigo_procedimientos_faltas": "Municipal",
    "ordenanza_7376_codigo_de_procedimiento_prevenci_n_y_sanci_n_de_faltas": "Municipal",
    "ordenanza_7377_complementaria_codigo_convivencia_procedimiento": "Municipal",
    "ordenanza_7383_c_digo_de_convivencia": "Municipal",
    "Anexo al artículo 22": "Municipal",
}

# PDFs que son fuentes de publicación (boletines) y no normas autónomas.
DOCUMENTOS_FUENTE = {"boletin_4259"}

# Patrón de inicio de artículo: ARTICULO 51º.- / Art. 51º.- / ARTICULO 3. / Art.48 ...
ART_RE = re.compile(
    r"(?m)^[ \t]*(?:ART[IÍ]CULO|ART\.?|Art\.?)[ \t]*(?::[ \t]*)?(\d+)[ \t]*[º°oª]?[ \t]*[.\-—:]*[ \t]*",
    re.I,
)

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
    tipo: str                       # interpretacion
    enunciado: str
    opciones: list                  # 4 strings (1 correcta + 3 falsas)
    correcta: int                   # índice 0..3 (se re-verifica contra la cita)
    fundamento: str                 # cita textual real de la norma
    documento: str                  # nombre legible
    articulo: str                   # etiqueta o ""
    jurisdiccion: str = ""
    categoria: str = "Normativa"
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
        if ruta.stem in DOCUMENTOS_FUENTE:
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
# Banco de preguntas de interpretación normativa
# ---------------------------------------------------------------------------

def cargar_banco(ruta_banco) -> list:
    """Carga la lista de preguntas redactadas (banco_preguntas.json)."""
    data = json.loads(Path(ruta_banco).read_text(encoding="utf-8"))
    if isinstance(data, dict):
        return data.get("preguntas", [])
    return data


def _clave_presente(clave: str, texto_norm: str) -> bool:
    """
    Indica si la clave (hecho afirmado por una opción) aparece en el texto.
    Para valores numéricos se exigen límites de dígito (evita 40 dentro de 140).
    """
    clave_n = normalizar(clave)
    if not clave_n:
        return False
    patron = re.escape(clave_n)
    if re.search(r"\d", clave_n):
        patron = r"(?<![\d.,])" + patron + r"(?![\d])"
    else:
        patron = r"(?<!\w)" + patron + r"(?!\w)"
    return re.search(patron, texto_norm, re.I) is not None


def _sin_encabezado_articulo(texto_n: str) -> str:
    """Quita el encabezado 'ARTICULO N...' del comienzo de una cita normalizada."""
    limpio = re.sub(
        r"^\s*(?:articulo|art\.?)\s*[\do]+(?:\s*bis)?\s*[.\-—–:;]*\s*",
        "",
        texto_n,
        count=1,
        flags=re.I,
    )
    return limpio.lstrip(" -—–.:;,")


def _existe_articulo_con_cita(doc: Documento, articulo: str, cita_n: str) -> bool:
    num = _extraer_num_articulo(articulo)
    if num is None:
        return True
    cita_sin_encabezado = _sin_encabezado_articulo(cita_n)
    for a in doc.articulos:
        if a.numero != num:
            continue
        texto_articulo = normalizar(a.texto).lstrip(" -—–.:;,")
        if cita_n in texto_articulo:
            return True
        # la cita suele incluir el encabezado "ARTICULO N.-" que el segmentador
        # no conserva dentro del cuerpo del artículo
        if cita_sin_encabezado and cita_sin_encabezado in texto_articulo:
            return True
    return False


def generar_preguntas(docs: list, banco, seed: int | None = None) -> list:
    """
    Convierte el banco de preguntas (interpretación de las normas) en preguntas
    listas para la trivia, validando cada una contra el texto real:

      1. La cita textual debe existir en el documento de origen.
      2. Exactamente UNA de las claves debe estar respaldada por la cita: la
         que corresponde a la opción marcada como correcta. Si la cita respalda
         dos opciones (ambigua) o ninguna, la pregunta se descarta.
      3. Se mezclan las 4 opciones conservando claves y respuesta correcta.

    También se acepta una ruta a un JSON de banco.
    """
    rng = random.Random(seed)
    if isinstance(banco, (str, Path)):
        banco = cargar_banco(banco)

    por_nombre = {d.nombre: d for d in docs}
    preguntas = []

    for entrada in banco:
        doc = por_nombre.get(entrada.get("norma"))
        if doc is None:
            continue
        cita = (entrada.get("cita") or "").strip()
        if not cita:
            continue
        cita_n = normalizar(cita)
        if cita_n not in doc.texto_normalizado():
            continue

        opciones = list(entrada.get("opciones") or [])
        claves = list(entrada.get("claves") or opciones)
        try:
            correcta = int(entrada["correcta"])
        except (KeyError, TypeError, ValueError):
            continue
        if len(opciones) != 4 or len(claves) != 4 or not (0 <= correcta < 4):
            continue

        # la cita debe respaldar únicamente la opción correcta
        respaldadas = [i for i, k in enumerate(claves) if _clave_presente(k, cita_n)]
        if respaldadas != [correcta]:
            continue

        articulo = (entrada.get("articulo") or "").strip()
        # si el banco informa un artículo, la cita debería estar en ese artículo
        if articulo and doc.articulos and not _existe_articulo_con_cita(doc, articulo, cita_n):
            continue

        orden = list(range(4))
        rng.shuffle(orden)
        opciones_sh = [opciones[i] for i in orden]
        claves_sh = [claves[i] for i in orden]
        correcta_sh = orden.index(correcta)

        preguntas.append(Pregunta(
            tipo="interpretacion",
            categoria=entrada.get("categoria", "Normativa"),
            enunciado=entrada["enunciado"].strip(),
            opciones=opciones_sh,
            correcta=correcta_sh,
            fundamento=cita,
            documento=doc.nombre,
            articulo=articulo,
            jurisdiccion=doc.jurisdiccion,
            verificacion={
                "tipo": "interpretacion",
                "cita": cita,
                "claves": claves_sh,
                "documento": doc.nombre,
            },
        ))

    rng.shuffle(preguntas)
    return preguntas


# ---------------------------------------------------------------------------
# VALIDACIÓN REAL CONTRA LA FUENTE (no un flag hardcodeado)
# ---------------------------------------------------------------------------

def validar_respuesta_contra_fuente(pregunta: Pregunta, indice_elegido: int, docs: list) -> dict:
    """
    Re-verifica la respuesta elegida contra el texto ORIGINAL del documento.

    La corrección se re-deriva de la fuente: se busca la cita textual en el
    documento y se comprueba cuál de las claves de las opciones está respaldada
    por esa cita. La opción elegida es correcta sólo si es la única respaldada.

    Devuelve dict con:
      correcta, elegida, correcta_valor, fundamento, documento, articulo,
      jurisdiccion, tipo, verificacion_textual, opciones_respaldadas,
      coincide_flag_almacenado y detalle.
    """
    ver = pregunta.verificacion or {}
    elegida = pregunta.opciones[indice_elegido] if 0 <= indice_elegido < len(pregunta.opciones) else ""

    doc = next((d for d in docs if d.nombre == pregunta.documento), None)
    texto_doc = doc.texto_normalizado() if doc else ""
    cita = ver.get("cita", pregunta.fundamento)
    cita_n = normalizar(cita)
    claves = ver.get("claves") or []

    verificacion_textual = bool(texto_doc) and cita_n in texto_doc
    respaldadas = [i for i, k in enumerate(claves) if _clave_presente(k, cita_n)]

    if len(respaldadas) == 1:
        indice_real = respaldadas[0]
        correcta = verificacion_textual and indice_elegido == indice_real
        detalle = ("La opción correcta se desprende de la cita textual de la norma; "
                   "las demás no están respaldadas por el texto.")
    elif len(respaldadas) > 1:
        indice_real = pregunta.correcta
        correcta = False
        detalle = ("La cita respalda más de una opción: la pregunta es ambigua. "
                   "Se recomienda revisar el banco.")
    else:
        indice_real = pregunta.correcta
        correcta = False
        detalle = "No se pudo verificar la cita en el documento de origen."

    correcta_valor = pregunta.opciones[indice_real] if pregunta.opciones else ""

    return {
        "correcta": bool(correcta),
        "elegida": elegida,
        "correcta_valor": correcta_valor,
        "fundamento": cita,
        "documento": pregunta.documento,
        "articulo": pregunta.articulo,
        "jurisdiccion": pregunta.jurisdiccion,
        "tipo": ver.get("tipo", pregunta.tipo),
        "verificacion_textual": bool(verificacion_textual),
        "opciones_respaldadas": respaldadas,
        "coincide_flag_almacenado": bool(indice_elegido == pregunta.correcta),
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
# CLI: regenerar corpus y validar el banco de preguntas
# ---------------------------------------------------------------------------

def main(argv=None):
    argv = argv if argv is not None else sys.argv[1:]
    carpeta = argv[0] if argv else "recursos"
    salida = argv[1] if len(argv) > 1 else "normativa_corpus.json"
    banco = argv[2] if len(argv) > 2 else "banco_preguntas.json"
    docs = cargar_normativas(carpeta)
    guardar_corpus(docs, salida)
    print(f"{len(docs)} documentos -> {salida}")
    for d in docs:
        print(f"  - {d.nombre} [{d.jurisdiccion}] articulos={len(d.articulos)} chars={len(d.texto)}")

    entradas = cargar_banco(banco)
    preguntas = generar_preguntas(docs, entradas, seed=12345)
    print(f"banco: {len(entradas)} preguntas redactadas; "
          f"{len(preguntas)} verificadas contra la fuente")
    descartadas = len(entradas) - len(preguntas)
    if descartadas:
        print(f"ATENCIÓN: {descartadas} preguntas del banco no pasaron la validación")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
