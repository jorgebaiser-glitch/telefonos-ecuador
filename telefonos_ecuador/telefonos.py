"""Normalize and match Ecuadorian mobile phone numbers (+593)."""

import re
import unicodedata

COUNTRY_CODE = "593"

# "ext 12", "ext. 12" or "x12" at the end of the text.
_EXTENSION = re.compile(r"(?:ext\.?|x)\s*[0-9]+\s*$", re.IGNORECASE)
# Digits, whitespace and hyphens, with an optional leading "+".
_ALLOWED = re.compile(r"\+?[0-9\s-]+")
# An Ecuadorian mobile number without country code or leading zero.
_MOBILE = re.compile(r"9[0-9]{8}")
_SEPARATORS = re.compile(r"/|,|\s+[yo]\s+", re.IGNORECASE)


def _quitar_invisibles(texto: str) -> str:
    """Remove invisible format characters (zero-width space, BOM, etc.)."""
    return "".join(c for c in texto if unicodedata.category(c) != "Cf")


def normalizar(texto: str | None) -> str | None:
    """Return the number as "593XXXXXXXXX", or None if it is not valid."""
    if not isinstance(texto, str):
        return None

    limpio = _EXTENSION.sub("", _quitar_invisibles(texto)).strip()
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


def separar_numeros(texto: str | None) -> list[str]:
    """Split a field holding several numbers; invalid parts are dropped."""
    if not isinstance(texto, str):
        return []

    partes = _SEPARATORS.split(_quitar_invisibles(texto))
    numeros = (normalizar(parte) for parte in partes)
    return [numero for numero in numeros if numero is not None]
