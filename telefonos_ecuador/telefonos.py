"""Normalize and match Ecuadorian mobile phone numbers (+593)."""

import re
import unicodedata

COUNTRY_CODE = "593"

# "ext 12", "ext. 12" or "x12" at the end of the text (1 to 6 digits).
_EXTENSION = re.compile(r"(?:ext\.?|x)\s*[0-9]{1,6}\s*$", re.IGNORECASE)
# Digits, whitespace and hyphens, with an optional leading "+".
_ALLOWED = re.compile(r"\+?[0-9\s-]+")
# An Ecuadorian mobile number without country code or leading zero.
_MOBILE = re.compile(r"9[0-9]{8}")
# "y/o" goes first so that "/" does not split it in two. The (?<!\w) check
# does not consume the space before, which another separator may have taken.
_SEPARATORS = re.compile(
    r"(?<!\w)y\s*/\s*o\s+|[/,;\r\n]|(?<!\w)[yo]\s+", re.IGNORECASE
)
_SPACED_HYPHEN = re.compile(r"\s+-\s+")
# Unicode dashes, the minus sign and the small and full-width hyphens.
_DASHES = dict.fromkeys(
    [*range(0x2010, 0x2016), 0x2212, 0xFE58, 0xFE63, 0xFF0D], "-"
)
# Most words one number can take inside a longer text. It bounds the search.
_MAX_PALABRAS = 8


def _limpiar(texto: str) -> str:
    """Remove invisible format characters and unify dashes."""
    visible = "".join(c for c in texto if unicodedata.category(c) != "Cf")
    return visible.translate(_DASHES)


def normalizar(texto: str | None) -> str | None:
    """Return the number as "593XXXXXXXXX", or None if it is not valid."""
    if not isinstance(texto, str):
        return None

    limpio = _EXTENSION.sub("", _limpiar(texto)).strip()
    if not _ALLOWED.fullmatch(limpio):
        return None

    digitos = re.sub(r"[^0-9]", "", limpio)
    es_internacional = limpio.startswith("+")
    if not es_internacional and digitos.startswith("00"):
        es_internacional = True
        digitos = digitos.removeprefix("00")

    if digitos.startswith(COUNTRY_CODE):
        local = digitos.removeprefix(COUNTRY_CODE)
    elif es_internacional:
        return None  # A foreign number.
    else:
        local = digitos

    local = local.removeprefix("0")
    if not _MOBILE.fullmatch(local):
        return None
    return COUNTRY_CODE + local


def mismo_telefono(a: str | None, b: str | None) -> bool:
    """Tell whether two texts hold the same valid Ecuadorian number."""
    numero_a = normalizar(a)
    return numero_a is not None and numero_a == normalizar(b)


def _agrupar_palabras(texto: str) -> list[str]:
    """Read space-separated words as numbers, using every word or none.

    Picking loose pieces could turn part of a foreign number into a local one.
    """
    palabras = texto.split()
    # resto[i] holds the numbers in palabras[i:], or None if a word is left over.
    resto: list[list[str] | None] = [None] * len(palabras) + [[]]
    for i in reversed(range(len(palabras))):
        for j in range(i + 1, min(i + _MAX_PALABRAS, len(palabras)) + 1):
            numero = normalizar(" ".join(palabras[i:j]))
            if numero is not None and resto[j] is not None:
                resto[i] = [numero, *resto[j]]
                break
    return resto[0] or []


def _extraer(parte: str) -> list[str]:
    """Return the numbers in a piece that has no explicit separator left."""
    numero = normalizar(parte)
    if numero is not None:
        return [numero]  # Keeps "+593 98 765 4321" in one piece.

    # Like a space, " - " can sit inside a number, so it is all or nothing.
    grupos = [_agrupar_palabras(trozo) for trozo in _SPACED_HYPHEN.split(parte)]
    if not all(grupos):
        return []
    return [numero for grupo in grupos for numero in grupo]


def separar_numeros(texto: str | None) -> list[str]:
    """Split a field holding several numbers, without repeating any.

    Invalid parts are dropped.
    """
    if not isinstance(texto, str):
        return []

    partes = _SEPARATORS.split(_limpiar(texto))
    numeros = (numero for parte in partes for numero in _extraer(parte))
    return list(dict.fromkeys(numeros))
