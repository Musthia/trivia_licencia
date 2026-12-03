# -*- coding: utf-8 -*-
"""
trivia_moto.py
==============

Módulo de trivia visual sobre señales de tránsito para la licencia de moto.

Fuente de datos
---------------
* ``recursos/señales_pdf/*.pdf``: 139 señales oficiales en PDF.
* Cada PDF contiene el gráfico de la señal y su definición técnica.
* La definición se extrae de la capa de texto del PDF (PyMuPDF). No se usan
  traducciones ni definiciones inventadas de ``senales.json``.

La aplicación muestra la señal con la zona de definición **pixelada** para que
no se pueda leer. Al responder se revela la imagen completa y se valida contra
el texto exacto extraído del PDF.

La ventana principal usa ``buscar_senal_por_texto()`` para asociar las
preguntas del Anexo L con estas mismas señales PDF.

Dependencias: ``pymupdf`` y ``pillow``. Ejecutar::

    python trivia_moto.py
"""

from __future__ import annotations

import math
import random
import re
import tkinter as tk
import unicodedata
from dataclasses import dataclass
from pathlib import Path
from tkinter import messagebox, ttk
from typing import Iterable, Sequence

BASE_DIR = Path(__file__).resolve().parent
CARPETA_RECURSOS = BASE_DIR / "recursos"
SENALES_PDF = CARPETA_RECURSOS / "señales_pdf"

COLOR_FONDO = "#f4f6f9"
COLOR_HEADER = "#0f3d5e"
COLOR_TEXTO = "#1f2937"
COLOR_SUAVE = "#64748b"
COLOR_BORDE = "#cbd5e1"
COLOR_OK = "#166534"
COLOR_OK_BG = "#dcfce7"
COLOR_MAL = "#b91c1c"
COLOR_MAL_BG = "#fee2e2"
COLOR_OPCION = "#ffffff"

CATEGORIAS: tuple[str, ...] = (
    "Reglamentarias",
    "Preventivas",
    "Informativas",
    "Transitorias",
    "Demarcación horizontal",
    "Otras",
)

# ---------------------------------------------------------------------------
# Extracción del catálogo desde los PDF
# ---------------------------------------------------------------------------

_CODE_RE = re.compile(
    r"(?<![A-Za-z0-9])(?P<letra>[RrPpTtIiHh])[.\-]?\s*(?P<num>\d{1,2})"
    r"(?:\s*[./]\s*(?P<num2>\d{1,2}))?"
    r"(?:\s*\((?P<var>[A-Za-z0-9]+)\))?"
)
_LEADING_I_RE = re.compile(
    r"^\s*1[.\-]\s*(?P<num>\d{1,2})"
    r"(?:\s*\((?P<var>[A-Za-z0-9]+)\))?"
)
_STRIP_CODE_RE = re.compile(
    r"^\s*(?:"
    r"[RrPpTtIiHh][.\-]?\s*\d{1,2}(?:\s*[./]\s*\d{1,2})?"
    r"(?:\s*\([A-Za-z0-9]+\))?"
    r"|1[.\-]\s*\d{1,2}(?:\s*\([A-Za-z0-9]+\))?"
    r")\s*"
)

# Correcciones para textos que la capa del PDF trae dañados o abreviados.
_REEMPLAZOS_TEXTO: tuple[tuple[str, str], ...] = (
    (r"\(\s*AnroxT\s*\)?", "(Aprox.)"),
    (r"\bFIN DE W\b", "FIN DE"),
    (r"\bpodiendo\b", "pudiendo"),
    (r"\s*\{\s*", " ("),
    (r"\s*\}\s*", ")"),
    (
        r"([A-Za-zÁÉÍÓÚÜÑ])\(([A-Za-zÁÉÍÓÚÜÑ])",
        r"\1 (\2",
    ),
    (r"\s+([,.;:])", r"\1"),
)

# Entradas que requieren una definición fijada a mano porque el PDF no trae
# un código reconocible o la capa de texto viene incompleta.
_MANUAL: dict[str, dict[str, object]] = {
    "0047": {
        "codigo": "",
        "significado": "VALLAS TIPO I, TIPO II Y TIPO III",
        "categoria": "Transitorias",
        "distorsionar_todo": True,
    },
    "0051": {
        "codigo": "",
        "significado": "CONOS",
        "categoria": "Transitorias",
    },
    "0060": {
        "codigo": "",
        "significado": "TAMBORES",
        "categoria": "Transitorias",
    },
    "0061": {
        "codigo": "",
        "significado": "BARANDAS CANALIZADORAS DE TRÁNSITO",
        "categoria": "Transitorias",
    },
    "0098": {
        "codigo": "",
        "significado": "VELOCIDADES MÁXIMAS PERMITIDAS",
        "categoria": "Informativas",
    },
    "0107": {
        "codigo": "",
        "significado": "ESTACIÓN DE SERVICIO",
        "categoria": "Informativas",
    },
    "0108": {
        "codigo": "",
        "significado": "SERVICIOS TELEFÓNICOS",
        "categoria": "Informativas",
    },
    "0123": {
        "codigo": "H.1",
        "significado": "PARE (Obligación de detener totalmente la marcha)",
        "categoria": "Demarcación horizontal",
    },
    "0129": {
        "codigo": "H.1",
        "significado": (
            "LÍNEAS CONTINUAS Y DISCONTINUAS PARALELAS "
            "(Línea discontinua del lado del carril que se circula: "
            "traspaso autorizado)"
        ),
        "categoria": "Demarcación horizontal",
    },
}

_STOPWORDS = {
    "A", "AL", "ALGO", "ANTE", "AUN", "CADA", "COMO", "CON", "CUAL",
    "CUALES", "CUANDO", "DE", "DEL", "DONDE", "DOS", "EL", "ELLA", "EN",
    "ENTRE", "ES", "ESA", "ESAS", "ESE", "ESO", "ESOS", "ESTA", "ESTAS",
    "ESTE", "ESTOS", "FISICAMENTE", "HASTA", "IDENTIFICA", "LA", "LAS",
    "LO", "LOS", "MAS", "MEDIANTE", "NO", "O", "PARA", "POR", "QUE",
    "SE", "SEGUN", "SENAL", "SENALES", "SER", "SI", "SIN", "SOBRE", "SON",
    "SU", "SUS", "TIPO", "TRES", "UN", "UNA", "UNO", "UNOS", "Y", "YA",
    "SIGNIFICADO", "SIGNIFICA", "ANEXO",
}


def _normalizar_texto(texto: str) -> str:
    """Pasa a minúsculas, quita tildes y normaliza espacios."""

    descompuesto = unicodedata.normalize("NFKD", texto)
    sin_tildes = "".join(c for c in descompuesto if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", sin_tildes).strip().casefold()


def _normalizar_busqueda(texto: str) -> str:
    descompuesto = unicodedata.normalize("NFKD", texto)
    sin_tildes = "".join(c for c in descompuesto if not unicodedata.combining(c))
    limpio = re.sub(r"[^a-z0-9]+", " ", sin_tildes.lower()).strip()
    return f" {limpio} "


def _singularizar(token: str) -> str:
    """Reducción muy simple para comparar plurales y singulars."""

    if len(token) > 5 and token.endswith("es"):
        return token[:-2]
    if len(token) > 4 and token.endswith("s"):
        return token[:-1]
    return token


def _tokens(texto: str) -> set[str]:
    salida: set[str] = set()
    for token in _normalizar_busqueda(texto).split():
        if len(token) < 3 or token in _STOPWORDS:
            continue
        base = _singularizar(token)
        if len(base) >= 3:
            salida.add(base)
    return salida


def extraer_codigo(texto: str) -> str:
    """Devuelve el código de la señal (R.1, P.2 (1), H.4/5...) o ''."""

    coincidencia = _LEADING_I_RE.search(texto)
    if coincidencia:
        codigo = f"I.{int(coincidencia.group('num'))}"
        if coincidencia.group("var"):
            codigo += f" ({coincidencia.group('var')})"
        return codigo

    coincidencia = _CODE_RE.search(texto)
    if not coincidencia:
        return ""

    letra = coincidencia.group("letra").upper()
    codigo = f"{letra}.{int(coincidencia.group('num'))}"
    if coincidencia.group("num2"):
        codigo += f"/{int(coincidencia.group('num2'))}"
    if coincidencia.group("var"):
        codigo += f" ({coincidencia.group('var')})"
    return codigo


def limpiar_definicion(texto: str, codigo: str) -> str:
    """Quita el código, une líneas y corrige ruidos habituales del PDF."""

    limpio = _STRIP_CODE_RE.sub("", texto, count=1)
    limpio = re.sub(r"\s+", " ", limpio)
    for patron, reemplazo in _REEMPLAZOS_TEXTO:
        limpio = re.sub(patron, reemplazo, limpio, flags=re.IGNORECASE)
    limpio = re.sub(r"\s+", " ", limpio).strip(" .;:-")
    return limpio


def _categoria_de(codigo: str, ident: str) -> str:
    manual = _MANUAL.get(ident)
    if manual and manual.get("categoria"):
        return str(manual["categoria"])

    letra = codigo[:1].upper()
    return {
        "R": "Reglamentarias",
        "P": "Preventivas",
        "I": "Informativas",
        "T": "Transitorias",
        "H": "Demarcación horizontal",
    }.get(letra, "Otras")


def _bloques_definicion(
    page,
    bloques: Sequence[Sequence[object]],
    ident: str,
) -> list[tuple[float, float, float, float]]:
    """Calcula las zonas de texto que deben taparse/pixelarse."""

    manual = _MANUAL.get(ident)
    if manual and manual.get("distorsionar_todo"):
        return [
            (float(b[0]), float(b[1]), float(b[2]), float(b[3]))
            for b in bloques
        ]

    indice_codigo = None
    for indice, bloque in enumerate(bloques):
        if extraer_codigo(str(bloque[4])):
            indice_codigo = indice
            break

    if indice_codigo is not None:
        y_referencia = float(bloques[indice_codigo][1])
        seleccionados = [
            b for b in bloques[indice_codigo:]
            if float(b[1]) >= y_referencia - 2
        ]
    else:
        umbral = float(page.rect.height) * 0.5
        seleccionados = [b for b in bloques if float(b[1]) >= umbral]

    zonas: list[tuple[float, float, float, float]] = []
    ancho = float(page.rect.width)
    alto = float(page.rect.height)
    for bloque in seleccionados:
        x0, y0, x1, y1 = (float(valor) for valor in bloque[:4])
        zonas.append(
            (
                max(0.0, x0 - 2.0),
                max(0.0, y0 - 2.0),
                min(ancho, x1 + 2.0),
                min(alto, y1 + 2.0),
            )
        )
    return zonas


@dataclass(frozen=True)
class Senal:
    """Una señal oficial extraída de un PDF."""

    id: int
    codigo: str
    significado: str
    pdf: Path
    categoria: str
    rects_texto: tuple[tuple[float, float, float, float], ...] = ()

    @property
    def imagen(self) -> Path:
        """Compatibilidad: la fuente visual es el propio PDF."""

        return self.pdf

    @property
    def archivo(self) -> str:
        return self.pdf.name


@dataclass(frozen=True)
class Pregunta:
    """Pregunta preparada para una ronda."""

    senal: Senal
    opciones: tuple[str, ...]
    indice_correcto: int


def _abrir_pdf():
    try:
        import pymupdf  # type: ignore
    except ImportError as exc:  # pragma: no cover - depende del entorno
        raise RuntimeError(
            "Falta la dependencia 'pymupdf'. Instalala con: pip install pymupdf"
        ) from exc
    return pymupdf


def _abrir_pil():
    try:
        from PIL import Image  # type: ignore
    except ImportError as exc:  # pragma: no cover - depende del entorno
        raise RuntimeError(
            "Falta la dependencia 'pillow'. Instalala con: pip install pillow"
        ) from exc
    return Image


def cargar_senales(ruta_pdf: str | Path | None = None) -> list[Senal]:
    """
    Lee todos los PDF de ``recursos/señales_pdf`` y devuelve el catálogo.

    La definición sale de la capa de texto del PDF. Para los pocos archivos
    con texto incompleto se aplican definiciones manuales documentadas arriba.
    """

    carpeta = Path(ruta_pdf) if ruta_pdf is not None else SENALES_PDF
    if not carpeta.is_dir():
        raise FileNotFoundError(f"No se encontró la carpeta de señales: {carpeta}")

    archivos = sorted(carpeta.glob("*.pdf"))
    if not archivos:
        raise RuntimeError(f"No hay archivos PDF en {carpeta}")

    pymupdf = _abrir_pdf()
    salida: list[Senal] = []

    for posicion, ruta in enumerate(archivos, start=1):
        ident = ruta.stem.split(" - ")[-1].strip()
        try:
            id_senal = int(ident)
        except ValueError:
            id_senal = posicion

        documento = pymupdf.open(str(ruta))
        try:
            pagina = documento[0]
            bloques = [
                b for b in pagina.get_text("blocks") if str(b[4]).strip()
            ]
            texto_completo = "\n".join(str(b[4]) for b in bloques)
            codigo = extraer_codigo(texto_completo)
            manual = _MANUAL.get(ident)

            if manual:
                codigo = str(manual.get("codigo", codigo))
                significado = str(manual["significado"])
            else:
                indice_codigo = None
                for indice, bloque in enumerate(bloques):
                    if extraer_codigo(str(bloque[4])):
                        indice_codigo = indice
                        break

                if indice_codigo is not None:
                    y_referencia = float(bloques[indice_codigo][1])
                    seleccionados = [
                        b for b in bloques[indice_codigo:]
                        if float(b[1]) >= y_referencia - 2
                    ]
                else:
                    umbral = float(pagina.rect.height) * 0.5
                    seleccionados = [b for b in bloques if float(b[1]) >= umbral]

                texto_definicion = " ".join(str(b[4]) for b in seleccionados)
                significado = limpiar_definicion(
                    texto_definicion or texto_completo, codigo
                )

            if not significado:
                continue

            zonas = _bloques_definicion(pagina, bloques, ident)
            salida.append(
                Senal(
                    id=id_senal,
                    codigo=codigo,
                    significado=significado,
                    pdf=ruta.resolve(),
                    categoria=_categoria_de(codigo, ident),
                    rects_texto=tuple(zonas),
                )
            )
        finally:
            documento.close()

    if not salida:
        raise RuntimeError(
            "No se pudo cargar ninguna señal desde los PDF. Revisá la carpeta "
            "recursos/señales_pdf."
        )

    salida.sort(key=lambda senal: senal.id)
    return salida


# ---------------------------------------------------------------------------
# Renderizado de los PDF y pixelado de la definición
# ---------------------------------------------------------------------------

def _pixelar_zonas(imagen, zonas, zoom: float):
    """Pixelado por bloques: se baja y se vuelve a subir la zona de texto."""

    Image = _abrir_pil()
    for x0, y0, x1, y1 in zonas:
        izquierda = max(0, int(math.floor(x0 * zoom)) - 2)
        arriba = max(0, int(math.floor(y0 * zoom)) - 2)
        derecha = min(imagen.width, int(math.ceil(x1 * zoom)) + 2)
        abajo = min(imagen.height, int(math.ceil(y1 * zoom)) + 2)
        ancho = derecha - izquierda
        alto = abajo - arriba
        if ancho < 4 or alto < 4:
            continue

        recorte = imagen.crop((izquierda, arriba, derecha, abajo))
        factor = max(
            3,
            min(14, max(3, ancho // 10), max(3, alto // 4)),
        )
        pequeno = recorte.resize(
            (max(1, ancho // factor), max(1, alto // factor)),
            Image.BILINEAR,
        )
        pixelado = pequeno.resize((ancho, alto), Image.NEAREST)
        imagen.paste(pixelado, (izquierda, arriba))
    return imagen


def renderizar_senal(
    senal: Senal,
    distorsionar: bool = True,
    zoom: float | None = None,
):
    """Devuelve una imagen PIL del PDF, con la definición pixelada o no."""

    pymupdf = _abrir_pdf()
    Image = _abrir_pil()

    documento = pymupdf.open(str(senal.pdf))
    try:
        pagina = documento[0]
        if zoom is None:
            mayor = max(float(pagina.rect.width), float(pagina.rect.height))
            zoom = 5.0 if mayor <= 100 else 4.0
            if mayor > 0:
                zoom = min(zoom, 900.0 / mayor)
            zoom = max(1.0, zoom)

        pixmap = pagina.get_pixmap(
            matrix=pymupdf.Matrix(zoom, zoom),
            alpha=False,
        )
        imagen = Image.frombytes(
            "RGB",
            (pixmap.width, pixmap.height),
            pixmap.samples,
        )
        if distorsionar and senal.rects_texto:
            imagen = _pixelar_zonas(imagen, senal.rects_texto, zoom)
        return imagen
    finally:
        documento.close()


def imagen_tk(
    senal: Senal,
    max_size: int = 270,
    distorsionar: bool = True,
):
    """Crea una ``PhotoImage`` de Tk lista para mostrar en la interfaz."""

    try:
        from PIL import ImageTk  # type: ignore
    except ImportError as exc:  # pragma: no cover - depende del entorno
        raise RuntimeError(
            "Falta la dependencia 'pillow'. Instalala con: pip install pillow"
        ) from exc

    Image = _abrir_pil()
    imagen = renderizar_senal(senal, distorsionar=distorsionar)
    imagen.thumbnail((max_size, max_size), Image.LANCZOS)
    return ImageTk.PhotoImage(imagen)


# ---------------------------------------------------------------------------
# Generación de opciones
# ---------------------------------------------------------------------------

def validar_respuesta(senal: Senal, respuesta: str) -> bool:
    """Valida una respuesta contra el texto exacto extraído del PDF."""

    return _normalizar_texto(respuesta) == _normalizar_texto(senal.significado)


def _elegir_distractores(
    correcta: Senal,
    grupo: Sequence[Senal],
    todas: Sequence[Senal],
    rng: random.Random,
) -> list[str]:
    """Elige tres definiciones falsas, priorizando la misma categoría."""

    clave_correcta = _normalizar_texto(correcta.significado)

    def candidatas(fuente: Iterable[Senal]) -> list[str]:
        valores = [
            senal.significado
            for senal in fuente
            if senal.id != correcta.id
            and _normalizar_texto(senal.significado) != clave_correcta
        ]
        rng.shuffle(valores)
        return valores

    opciones = [correcta.significado]
    claves = {clave_correcta}

    for fuente in (grupo, todas):
        for significado in candidatas(fuente):
            clave = _normalizar_texto(significado)
            if clave in claves:
                continue
            claves.add(clave)
            opciones.append(significado)
            if len(opciones) == 4:
                return opciones

    return opciones


def construir_ronda(
    senales: Sequence[Senal],
    categoria: str = "Todas",
    rng: random.Random | None = None,
    maximo: int | None = None,
) -> list[Pregunta]:
    """Prepara una ronda mezclada con cuatro opciones por señal."""

    generador = rng or random.Random()
    disponibles = [
        senal for senal in senales
        if categoria in ("Todas", senal.categoria)
    ]
    if len(disponibles) < 4:
        disponibles = list(senales)

    orden = list(disponibles)
    generador.shuffle(orden)
    if maximo is not None:
        orden = orden[:maximo]

    preguntas: list[Pregunta] = []
    for senal in orden:
        grupo = [otra for otra in disponibles if otra.categoria == senal.categoria]
        opciones = _elegir_distractores(senal, grupo, senales, generador)
        if len(opciones) < 4:
            continue
        generador.shuffle(opciones)
        preguntas.append(
            Pregunta(
                senal=senal,
                opciones=tuple(opciones),
                indice_correcto=opciones.index(senal.significado),
            )
        )
    return preguntas


# ---------------------------------------------------------------------------
# Asociación entre el texto del Anexo L y las señales PDF
# ---------------------------------------------------------------------------

def _tokens_definicion(senal: Senal) -> set[str]:
    """Tokens de la parte principal de la definición, sin variantes."""

    principal = senal.significado.split("(", 1)[0]
    return _tokens(principal)


# Algunos enunciados del Anexo L nombran la familia completa de la señal.
# Estos alias permiten asociarlos con la variante concreta del PDF.
_ALIAS_BUSQUEDA: tuple[tuple[str, str], ...] = (
    ("no circular determinado tipo de transito", "prohibido circular"),
)


def _expandir_alias(texto: str) -> str:
    normalizado = _normalizar_busqueda(texto)
    ampliaciones = [
        alias
        for frase, alias in _ALIAS_BUSQUEDA
        if f" {frase} " in normalizado
    ]
    if not ampliaciones:
        return texto
    return texto + " " + " ".join(ampliaciones)


def buscar_senal_por_texto(
    texto: str,
    senales: Sequence[Senal] | None = None,
) -> Senal | None:
    """
    Busca la señal PDF que mejor corresponde a un enunciado del Anexo L.

    Se comparan los términos significativos del enunciado con la parte
    principal de cada definición. Se exige una coincidencia alta para no
    mostrar una imagen equivocada.
    """

    disponibles = list(senales) if senales is not None else cargar_senales()
    texto_ampliado = _expandir_alias(texto)
    tokens_buscados = _tokens(texto_ampliado)
    if not tokens_buscados:
        return None

    pregunta_niega = " no " in _normalizar_busqueda(texto_ampliado)
    mejor: Senal | None = None
    mejor_puntaje = 0.0
    mejor_coincidencias = 0

    for senal in disponibles:
        tokens_def = _tokens_definicion(senal)
        if not tokens_def:
            continue
        principal = senal.significado.split("(", 1)[0]
        if " no " in _normalizar_busqueda(principal) and not pregunta_niega:
            continue
        coincidencias = tokens_buscados & tokens_def
        if not coincidencias:
            continue
        puntaje = len(coincidencias) / len(tokens_def)
        if puntaje < 0.6:
            continue
        if (
            puntaje > mejor_puntaje
            or (
                math.isclose(puntaje, mejor_puntaje)
                and len(coincidencias) > mejor_coincidencias
            )
        ):
            mejor = senal
            mejor_puntaje = puntaje
            mejor_coincidencias = len(coincidencias)

    return mejor


# ---------------------------------------------------------------------------
# Interfaz
# ---------------------------------------------------------------------------

class TriviaMotoApp:
    """Interfaz tkinter de la trivia visual de señales."""

    def __init__(
        self,
        root: tk.Tk,
        ruta_pdf: str | Path | None = None,
        rng: random.Random | None = None,
        max_preguntas: int | None = None,
    ):
        self.root = root
        self.ruta_pdf = Path(ruta_pdf) if ruta_pdf is not None else SENALES_PDF
        self.rng = rng or random.Random()
        self.max_preguntas = max_preguntas

        self.senales: list[Senal] = []
        self.preguntas: list[Pregunta] = []
        self.indice = 0
        self.aciertos = 0
        self.respondiendo = False
        self._foto: tk.PhotoImage | None = None

        self.filtro_categoria = tk.StringVar(value="Todas")
        self._crear_widgets()
        self.recargar_senales(inicial=True)

    # ------------------------------------------------------------------
    # Interfaz
    # ------------------------------------------------------------------
    def _crear_widgets(self) -> None:
        self.root.title("Trivia de Señales de Tránsito — Licencia de Moto")
        self.root.geometry("940x740")
        self.root.minsize(820, 680)
        self.root.configure(bg=COLOR_FONDO)

        header = tk.Frame(self.root, bg=COLOR_HEADER, padx=22, pady=12)
        header.pack(fill="x")
        tk.Label(
            header,
            text="🛵  Trivia de Señales de Tránsito",
            font=("Segoe UI", 16, "bold"),
            fg="white",
            bg=COLOR_HEADER,
        ).pack(side="left")
        tk.Label(
            header,
            text="Licencia de moto · PDF oficiales",
            font=("Segoe UI", 10),
            fg="#bae6fd",
            bg=COLOR_HEADER,
        ).pack(side="left", padx=(14, 0), pady=(4, 0))

        self.lbl_marcador = tk.Label(
            header,
            text="Aciertos: 0 / 0",
            font=("Segoe UI", 11, "bold"),
            fg="#e0f2fe",
            bg=COLOR_HEADER,
        )
        self.lbl_marcador.pack(side="right")

        barra = tk.Frame(self.root, bg=COLOR_FONDO, padx=22, pady=10)
        barra.pack(fill="x")

        tk.Label(
            barra,
            text="Categoría:",
            font=("Segoe UI", 10),
            fg=COLOR_TEXTO,
            bg=COLOR_FONDO,
        ).pack(side="left")

        self.cmb_categoria = ttk.Combobox(
            barra,
            textvariable=self.filtro_categoria,
            state="readonly",
            width=22,
            values=("Todas",) + CATEGORIAS,
        )
        self.cmb_categoria.pack(side="left", padx=(8, 14))
        self.cmb_categoria.bind(
            "<<ComboboxSelected>>", lambda _evento: self.iniciar_ronda()
        )

        self.btn_nueva = tk.Button(
            barra,
            text="Nueva ronda",
            font=("Segoe UI", 10, "bold"),
            bg="#0ea5e9",
            fg="white",
            activebackground="#0284c7",
            activeforeground="white",
            relief="flat",
            padx=14,
            pady=4,
            cursor="hand2",
            command=self.iniciar_ronda,
        )
        self.btn_nueva.pack(side="left")

        self.btn_recargar = tk.Button(
            barra,
            text="Recargar señales",
            font=("Segoe UI", 9),
            bg="#e2e8f0",
            fg=COLOR_TEXTO,
            activebackground="#cbd5e1",
            relief="flat",
            padx=12,
            pady=4,
            cursor="hand2",
            command=self.recargar_senales,
        )
        self.btn_recargar.pack(side="left", padx=(8, 0))

        self.lbl_estado = tk.Label(
            barra,
            text="",
            font=("Segoe UI", 9),
            fg=COLOR_SUAVE,
            bg=COLOR_FONDO,
        )
        self.lbl_estado.pack(side="right")

        cuerpo = tk.Frame(self.root, bg=COLOR_FONDO, padx=22, pady=4)
        cuerpo.pack(fill="both", expand=True)
        cuerpo.columnconfigure(0, weight=0, minsize=310)
        cuerpo.columnconfigure(1, weight=1)
        cuerpo.rowconfigure(0, weight=1)

        # ---- tarjeta de imagen ----
        tarjeta = tk.Frame(
            cuerpo,
            bg="white",
            highlightbackground=COLOR_BORDE,
            highlightthickness=1,
            padx=12,
            pady=12,
        )
        tarjeta.grid(row=0, column=0, sticky="nsew", padx=(0, 18))

        self.lbl_categoria_senal = tk.Label(
            tarjeta,
            text="",
            font=("Segoe UI", 9, "bold"),
            fg=COLOR_SUAVE,
            bg="white",
        )
        self.lbl_categoria_senal.pack(pady=(0, 6))

        marco_imagen = tk.Frame(
            tarjeta,
            bg="#f8fafc",
            width=280,
            height=280,
            highlightbackground="#e2e8f0",
            highlightthickness=1,
        )
        marco_imagen.pack()
        marco_imagen.pack_propagate(False)

        self.lbl_imagen = tk.Label(
            marco_imagen,
            text="Cargando señal…",
            font=("Segoe UI", 11),
            fg=COLOR_SUAVE,
            bg="#f8fafc",
        )
        self.lbl_imagen.pack(expand=True)

        self.lbl_id_senal = tk.Label(
            tarjeta,
            text="",
            font=("Segoe UI", 9),
            fg=COLOR_SUAVE,
            bg="white",
            wraplength=270,
            justify="center",
        )
        self.lbl_id_senal.pack(pady=(8, 0))

        # ---- panel de pregunta ----
        panel = tk.Frame(cuerpo, bg=COLOR_FONDO)
        panel.grid(row=0, column=1, sticky="nsew")
        panel.columnconfigure(0, weight=1)

        self.lbl_progreso = tk.Label(
            panel,
            text="",
            font=("Segoe UI", 9),
            fg=COLOR_SUAVE,
            bg=COLOR_FONDO,
            anchor="w",
        )
        self.lbl_progreso.grid(row=0, column=0, sticky="ew")

        self.barra_progreso = ttk.Progressbar(
            panel,
            orient="horizontal",
            mode="determinate",
            maximum=100,
        )
        self.barra_progreso.grid(row=1, column=0, sticky="ew", pady=(2, 14))

        self.lbl_pregunta = tk.Label(
            panel,
            text="¿Cuál es la definición técnica de esta señal?",
            font=("Segoe UI", 15, "bold"),
            fg=COLOR_TEXTO,
            bg=COLOR_FONDO,
            anchor="w",
            justify="left",
            wraplength=520,
        )
        self.lbl_pregunta.grid(row=2, column=0, sticky="ew", pady=(0, 12))

        self.marco_opciones = tk.Frame(panel, bg=COLOR_FONDO)
        self.marco_opciones.grid(row=3, column=0, sticky="ew")
        self.marco_opciones.columnconfigure(0, weight=1)

        self.botones: list[tk.Button] = []
        for posicion in range(4):
            boton = tk.Button(
                self.marco_opciones,
                text="",
                font=("Segoe UI", 10),
                anchor="w",
                justify="left",
                wraplength=500,
                bg=COLOR_OPCION,
                fg=COLOR_TEXTO,
                activebackground="#e0f2fe",
                activeforeground=COLOR_TEXTO,
                disabledforeground=COLOR_SUAVE,
                relief="solid",
                bd=1,
                padx=12,
                pady=8,
                cursor="hand2",
                command=lambda indice=posicion: self.responder(indice),
            )
            boton.grid(row=posicion, column=0, sticky="ew", pady=4)
            self.botones.append(boton)

        self.lbl_resultado = tk.Label(
            panel,
            text="",
            font=("Segoe UI", 11, "bold"),
            fg=COLOR_TEXTO,
            bg=COLOR_FONDO,
            anchor="w",
            justify="left",
            wraplength=520,
        )
        self.lbl_resultado.grid(row=4, column=0, sticky="ew", pady=(12, 2))

        self.lbl_fuente = tk.Label(
            panel,
            text="",
            font=("Segoe UI", 9),
            fg=COLOR_SUAVE,
            bg=COLOR_FONDO,
            anchor="w",
            justify="left",
            wraplength=520,
        )
        self.lbl_fuente.grid(row=5, column=0, sticky="ew")

        self.btn_siguiente = tk.Button(
            panel,
            text="Siguiente señal →",
            font=("Segoe UI", 11, "bold"),
            bg=COLOR_HEADER,
            fg="white",
            activebackground="#155e75",
            activeforeground="white",
            relief="flat",
            padx=22,
            pady=8,
            cursor="hand2",
            command=self.siguiente_pregunta,
        )
        self.btn_siguiente.grid(row=6, column=0, sticky="w", pady=(16, 0))
        self.btn_siguiente.grid_remove()

        self.root.bind("<Key-1>", lambda _evento: self.responder(0))
        self.root.bind("<Key-2>", lambda _evento: self.responder(1))
        self.root.bind("<Key-3>", lambda _evento: self.responder(2))
        self.root.bind("<Key-4>", lambda _evento: self.responder(3))
        self.root.bind("<Return>", lambda _evento: self.siguiente_pregunta())

    # ------------------------------------------------------------------
    # Datos y ronda
    # ------------------------------------------------------------------
    def recargar_senales(self, inicial: bool = False) -> None:
        """Relee la carpeta de PDF y comienza una ronda nueva."""

        try:
            senales = cargar_senales(self.ruta_pdf)
        except Exception as exc:  # noqa: BLE001
            if inicial:
                self.lbl_estado.config(text="No se pudieron cargar las señales")
            messagebox.showerror("Error al cargar señales", str(exc))
            return

        self.senales = senales
        disponibles = ["Todas"] + [
            categoria for categoria in CATEGORIAS
            if any(senal.categoria == categoria for senal in self.senales)
        ]
        self.cmb_categoria.config(values=disponibles)
        if self.filtro_categoria.get() not in disponibles:
            self.filtro_categoria.set("Todas")

        self.lbl_estado.config(text=f"{len(self.senales)} señales PDF cargadas")
        self.iniciar_ronda()

    def iniciar_ronda(self) -> None:
        if not self.senales:
            return

        self.preguntas = construir_ronda(
            self.senales,
            categoria=self.filtro_categoria.get(),
            rng=self.rng,
            maximo=self.max_preguntas,
        )
        self.indice = 0
        self.aciertos = 0
        self.respondiendo = False

        if not self.preguntas:
            self.lbl_pregunta.config(
                text="No hay suficientes señales en esta categoría."
            )
            return

        self.cargar_pregunta()

    def cargar_pregunta(self) -> None:
        if not (0 <= self.indice < len(self.preguntas)):
            return

        self.respondiendo = False
        pregunta = self.preguntas[self.indice]
        senal = pregunta.senal

        self.lbl_categoria_senal.config(text=senal.categoria.upper())
        etiqueta = senal.codigo or f"#{senal.id}"
        self.lbl_id_senal.config(
            text=f"Señal {etiqueta} · {senal.archivo}\nDefinición oculta"
        )
        self.lbl_progreso.config(
            text=f"Pregunta {self.indice + 1} de {len(self.preguntas)}"
        )
        self.barra_progreso.config(
            value=((self.indice + 1) / len(self.preguntas)) * 100
        )
        self.lbl_pregunta.config(
            text="¿Cuál es la definición técnica de esta señal?"
        )
        self.lbl_resultado.config(text="")
        self.lbl_fuente.config(text="")
        self.btn_siguiente.grid_remove()
        self.btn_siguiente.config(
            text="Siguiente señal →", command=self.siguiente_pregunta
        )

        self._mostrar_imagen(senal, distorsionar=True)

        for posicion, boton in enumerate(self.botones):
            boton.config(
                text=f"{posicion + 1}.  {pregunta.opciones[posicion]}",
                bg=COLOR_OPCION,
                fg=COLOR_TEXTO,
                state="normal",
                relief="solid",
                bd=1,
                cursor="hand2",
            )

        self._actualizar_marcador()

    def _mostrar_imagen(self, senal: Senal, distorsionar: bool = True) -> None:
        try:
            foto = imagen_tk(
                senal,
                max_size=270,
                distorsionar=distorsionar,
            )
            self._foto = foto
            self.lbl_imagen.config(image=foto, text="")
        except Exception as exc:  # noqa: BLE001
            self._foto = None
            self.lbl_imagen.config(
                image="",
                text=f"No se pudo abrir la señal\n{senal.archivo}\n{exc}",
            )

    # ------------------------------------------------------------------
    # Respuestas
    # ------------------------------------------------------------------
    def responder(self, indice_elegido: int) -> None:
        if self.respondiendo or not (0 <= self.indice < len(self.preguntas)):
            return
        if not (0 <= indice_elegido < len(self.botones)):
            return

        self.respondiendo = True
        pregunta = self.preguntas[self.indice]
        correcto = indice_elegido == pregunta.indice_correcto
        if correcto and not validar_respuesta(
            pregunta.senal, pregunta.opciones[indice_elegido]
        ):
            correcto = False
        if correcto:
            self.aciertos += 1

        for posicion, boton in enumerate(self.botones):
            boton.config(state="disabled", cursor="arrow")
            if posicion == pregunta.indice_correcto:
                boton.config(
                    bg=COLOR_OK_BG,
                    fg=COLOR_OK,
                    disabledforeground=COLOR_OK,
                    relief="solid",
                )
            elif posicion == indice_elegido:
                boton.config(
                    bg=COLOR_MAL_BG,
                    fg=COLOR_MAL,
                    disabledforeground=COLOR_MAL,
                    relief="solid",
                )
            else:
                boton.config(bg="#f1f5f9", fg=COLOR_SUAVE)

        if correcto:
            self.lbl_resultado.config(text="✔  Correcto", fg=COLOR_OK)
        else:
            self.lbl_resultado.config(
                text="✘  Incorrecto. La respuesta correcta está marcada en verde.",
                fg=COLOR_MAL,
            )

        senal = pregunta.senal
        etiqueta = senal.codigo or f"#{senal.id}"
        self.lbl_fuente.config(
            text=(
                f"Definición técnica: {senal.significado}\n"
                f"Fuente: recursos/señales_pdf · señal {etiqueta} "
                f"({senal.categoria}) · {senal.archivo}"
            )
        )
        self._mostrar_imagen(senal, distorsionar=False)
        self.lbl_id_senal.config(
            text=f"Señal {etiqueta} · {senal.archivo}\nDefinición visible"
        )
        self._actualizar_marcador()

        ultimo = self.indice >= len(self.preguntas) - 1
        self.btn_siguiente.config(
            text="Ver resultado" if ultimo else "Siguiente señal →",
            command=self.siguiente_pregunta,
        )
        self.btn_siguiente.grid()

    def siguiente_pregunta(self) -> None:
        if not self.respondiendo:
            return

        if self.indice < len(self.preguntas) - 1:
            self.indice += 1
            self.cargar_pregunta()
        else:
            self.mostrar_resultado()

    def mostrar_resultado(self) -> None:
        total = len(self.preguntas)
        porcentaje = round((self.aciertos / total) * 100) if total else 0

        if porcentaje >= 85:
            mensaje = "¡Excelente! Estás listo para el examen teórico."
        elif porcentaje >= 70:
            mensaje = "Buen resultado. Repasá las señales que fallaste."
        else:
            mensaje = "Conviene repasar el banco completo antes del examen."

        self.lbl_progreso.config(text="Ronda finalizada")
        self.barra_progreso.config(value=100)
        self.lbl_pregunta.config(text="Resultado de la ronda")
        self.lbl_resultado.config(
            text=f"{self.aciertos} de {total} correctas ({porcentaje}%)\n{mensaje}",
            fg=COLOR_OK if porcentaje >= 70 else COLOR_MAL,
        )
        self.lbl_fuente.config(
            text="Podés jugar otra ronda o cambiar la categoría en la barra superior."
        )

        for boton in self.botones:
            boton.config(text="", state="disabled", bg="#f8fafc", relief="flat")

        self._actualizar_marcador()
        self.btn_siguiente.config(
            text="Jugar otra vez", command=self.iniciar_ronda
        )
        self.btn_siguiente.grid()

    def _actualizar_marcador(self) -> None:
        total = len(self.preguntas) if self.preguntas else 0
        self.lbl_marcador.config(text=f"Aciertos: {self.aciertos} / {total}")


def main() -> None:
    root = tk.Tk()
    TriviaMotoApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
