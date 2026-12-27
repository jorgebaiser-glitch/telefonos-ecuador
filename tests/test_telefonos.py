"""Tests for telefonos_ecuador. All phone numbers are made up."""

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
