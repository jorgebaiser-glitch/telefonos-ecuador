"""Tests for telefonos_ecuador. All phone numbers are made up."""

import time

import pytest

from telefonos_ecuador import mismo_telefono, normalizar, separar_numeros


@pytest.mark.parametrize(
    "texto",
    [
        "0987654321",
        "987654321",
        "593987654321",
        "+593 98 765 4321",
        "+593 987654321",
        "00593987654321",
        "5930987654321",
        "098-765-4321",
        "  098 765 4321  ",
        "098\u00a0765\u00a04321",  # non-breaking spaces
        "\u200e+593\u200b987654321\ufeff",  # invisible characters
    ],
)
def test_normalizar_formatos_validos(texto):
    # Arrange
    esperado = "593987654321"

    # Act
    resultado = normalizar(texto)

    # Assert
    assert resultado == esperado


@pytest.mark.parametrize(
    "texto",
    ["0987654321 ext 12", "0987654321 Ext. 12", "0987654321x12"],
)
def test_normalizar_con_extension(texto):
    # Arrange
    esperado = "593987654321"

    # Act
    resultado = normalizar(texto)

    # Assert
    assert resultado == esperado


@pytest.mark.parametrize(
    "texto",
    [
        "",
        "   ",
        None,
        "sin telefono",
        "0987abc321",
        "098765432",  # too short
        "09876543210",  # too long
        "022345678",  # landline
        "0987654321 / 0991234567",  # two numbers in one field
    ],
)
def test_normalizar_rechaza_invalidos(texto):
    # Arrange: the invalid text comes from parametrize

    # Act
    resultado = normalizar(texto)

    # Assert
    assert resultado is None


@pytest.mark.parametrize(
    "texto",
    ["+1 599 999 9999", "001 599 999 9999", "+987654321", "+0987654321"],
)
def test_normalizar_rechaza_extranjeros(texto):
    # Arrange: the foreign number comes from parametrize

    # Act
    resultado = normalizar(texto)

    # Assert
    assert resultado is None


def test_mismo_telefono_formatos_distintos():
    # Arrange
    local = "098 765 4321"
    internacional = "+593 98 765 4321"

    # Act
    resultado = mismo_telefono(local, internacional)

    # Assert
    assert resultado is True


@pytest.mark.parametrize(
    "otro",
    ["0991234567", "+1 987 654 321"],
)
def test_mismo_telefono_numeros_distintos(otro):
    # Arrange
    numero = "0987654321"

    # Act
    resultado = mismo_telefono(numero, otro)

    # Assert
    assert resultado is False


def test_mismo_telefono_ambos_invalidos():
    # Arrange
    a = "sin telefono"
    b = ""

    # Act
    resultado = mismo_telefono(a, b)

    # Assert
    assert resultado is False


@pytest.mark.parametrize(
    "texto, esperado",
    [
        ("0987654321 / 0991234567", ["593987654321", "593991234567"]),
        ("0987654321, 0991234567", ["593987654321", "593991234567"]),
        ("0987654321 y 0991234567", ["593987654321", "593991234567"]),
        ("0987654321 O 0991234567", ["593987654321", "593991234567"]),
        ("0987654321 ext 12 / 0991234567 x3", ["593987654321", "593991234567"]),
        ("0987654321, ext 12", ["593987654321"]),
        ("0987654321 / +1 599 999 9999", ["593987654321"]),
        ("0987654321", ["593987654321"]),
        ("sin telefono", []),
        ("", []),
        (None, []),
    ],
)
def test_separar_numeros(texto, esperado):
    # Arrange: the field and the expected list come from parametrize

    # Act
    resultado = separar_numeros(texto)

    # Assert
    assert resultado == esperado


DOS_NUMEROS = ["593987654321", "593991234567"]


@pytest.mark.parametrize(
    "texto",
    [
        "0987654321 y/o 0991234567",
        "0987654321 Y/O 0991234567",
        "0987654321\n0991234567",
        "0987654321\r\n0991234567",
        "0987654321; 0991234567",
        "0987654321 - 0991234567",
        "098 765 4321 - 099 123 4567",
    ],
)
def test_separar_numeros_con_mas_separadores(texto):
    # Arrange
    esperado = DOS_NUMEROS

    # Act
    resultado = separar_numeros(texto)

    # Assert
    assert resultado == esperado


@pytest.mark.parametrize(
    "texto",
    [
        "0987654321 0991234567",
        "+593 98 765 4321 +593 99 123 4567",
        "098 765 4321 099 123 4567",
        "0987654321 ext 12 0991234567",
    ],
)
def test_separar_numeros_por_espacios(texto):
    # Arrange
    esperado = DOS_NUMEROS

    # Act
    resultado = separar_numeros(texto)

    # Assert
    assert resultado == esperado


@pytest.mark.parametrize(
    "texto",
    ["+593 98 765 4321", "098 - 765 - 4321"],
)
def test_separar_numeros_no_rompe_un_numero_con_espacios(texto):
    # Arrange
    esperado = ["593987654321"]

    # Act
    resultado = separar_numeros(texto)

    # Assert
    assert resultado == esperado


@pytest.mark.parametrize(
    "texto",
    [
        "+1 987 654 321",  # foreign: no piece of it may be extracted
        "001 987 654 321",
        "+1 - 987 654 321",
        "0987654321 x 0991234567",
    ],
)
def test_separar_numeros_no_extrae_pedazos(texto):
    # Arrange: the ambiguous or foreign text comes from parametrize

    # Act
    resultado = separar_numeros(texto)

    # Assert
    assert resultado == []


@pytest.mark.parametrize(
    "texto, esperado",
    [
        ("0987654321 / +593 98 765 4321", ["593987654321"]),
        ("0991234567, 0987654321, 593991234567", DOS_NUMEROS[::-1]),
    ],
)
def test_separar_numeros_sin_duplicados(texto, esperado):
    # Arrange: the repeated numbers come from parametrize

    # Act
    resultado = separar_numeros(texto)

    # Assert
    assert resultado == esperado


@pytest.mark.parametrize(
    "texto",
    ["0987654321 x 0991234567", "0987654321 ext 1234567"],
)
def test_normalizar_rechaza_extension_demasiado_larga(texto):
    # Arrange: the text comes from parametrize

    # Act
    resultado = normalizar(texto)

    # Assert
    assert resultado is None


@pytest.mark.parametrize(
    "texto",
    ["0987654321 x1", "0987654321 ext 123456"],
)
def test_normalizar_extension_en_los_limites(texto):
    # Arrange
    esperado = "593987654321"

    # Act
    resultado = normalizar(texto)

    # Assert
    assert resultado == esperado


@pytest.mark.parametrize("guion", [chr(c) for c in range(0x2010, 0x2016)])
def test_normalizar_guiones_unicode(guion):
    # Arrange
    texto = f"098{guion}765{guion}4321"

    # Act
    resultado = normalizar(texto)

    # Assert
    assert resultado == "593987654321"


@pytest.mark.parametrize(
    "texto",
    [
        "0987654321\ny 0991234567",
        "0987654321\no 0991234567",
        "0987654321\r\nY 0991234567",
        "0987654321,\no 0991234567",
        "0987654321\ny/o 0991234567",
        "0987654321 y o 0991234567",
    ],
)
def test_separar_numeros_conector_tras_otro_separador(texto):
    # Arrange
    esperado = DOS_NUMEROS

    # Act
    resultado = separar_numeros(texto)

    # Assert
    assert resultado == esperado


def test_separar_numeros_texto_largo_termina_rapido():
    # Arrange
    texto = "hola " * 1000

    # Act
    inicio = time.perf_counter()
    resultado = separar_numeros(texto)
    segundos = time.perf_counter() - inicio

    # Assert
    assert resultado == []
    assert segundos < 2


def test_separar_numeros_acepta_un_numero_de_ocho_palabras():
    # Arrange
    texto = "+593 9 87 65 43 21 ext 12 0991234567"

    # Act
    resultado = separar_numeros(texto)

    # Assert
    assert resultado == DOS_NUMEROS


@pytest.mark.parametrize("guion", ["\u2212", "\ufe58", "\ufe63", "\uff0d"])
def test_normalizar_signo_menos_y_guiones_anchos(guion):
    # Arrange
    texto = f"098{guion}765{guion}4321"

    # Act
    resultado = normalizar(texto)

    # Assert
    assert resultado == "593987654321"


# EXERCISE: replace every ___ with code, delete the skip line and run pytest.
# Goal: check that a number with hyphens matches the same number with "00593".
@pytest.mark.skip(reason="Exercise: fill in the blanks")
def test_ejercicio():
    # Arrange
    con_guiones = ___
    con_prefijo = ___

    # Act
    resultado = ___

    # Assert
    assert resultado is ___
