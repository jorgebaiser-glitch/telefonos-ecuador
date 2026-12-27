# telefonos-ecuador

[![tests](https://github.com/jorgebaiser-glitch/telefonos-ecuador/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/jorgebaiser-glitch/telefonos-ecuador/actions/workflows/tests.yml)

A small Python library to normalize and match Ecuadorian mobile phone numbers (+593).

## The problem

The same phone number gets typed in many ways: `0987654321`, `+593 98 765 4321`,
`00593987654321`, or with invisible characters pasted from a chat app. Comparing
those strings directly treats one person as several. Comparing only the last
digits has the opposite flaw: a foreign number can match an Ecuadorian one.

This library turns every supported format into a single one, `593XXXXXXXXX`,
and rejects foreign numbers. It uses only the standard library.

## Usage

```python
from telefonos_ecuador import mismo_telefono, normalizar, separar_numeros

normalizar("+593 98 765 4321")        # "593987654321"
normalizar("098-765-4321 ext 12")     # "593987654321"
normalizar("+1 599 999 9999")         # None

mismo_telefono("0987654321", "00593987654321")   # True
mismo_telefono("0987654321", "+1 987 654 321")   # False

separar_numeros("0987654321 / 0991234567")       # ["593987654321", "593991234567"]
separar_numeros("0987654321 y/o 0991234567")     # ["593987654321", "593991234567"]
separar_numeros("0987654321 0991234567")         # ["593987654321", "593991234567"]
separar_numeros("0987654321 / +593987654321")    # ["593987654321"]
```

The function names are in Spanish: *normalizar* (normalize), *mismo_telefono*
(same phone) and *separar_numeros* (split numbers).

| Function | Returns |
|---|---|
| `normalizar(texto)` | `"593XXXXXXXXX"`, or `None` if the text is not a valid number |
| `mismo_telefono(a, b)` | `True` only if both are valid and equal |
| `separar_numeros(texto)` | List of normalized numbers, without duplicates, in order of appearance |

`separar_numeros` splits on `/`, `,`, `;`, line breaks, ` y `, ` o `, ` y/o `,
a hyphen with spaces around it, and plain spaces. Invalid parts are dropped.

## Limitations

- Mobile numbers only. Landlines return `None`.
- Spaces, hyphens, Unicode dashes and the minus sign are accepted; dots and
  parentheses are not.
- When spaces separate several numbers, each number can take up to 8
  space-separated words, extension included.
- Extensions of 1 to 6 digits (`ext 12`, `x12`) are discarded.
- Spaces and ` - ` can also appear inside a number, so when they separate
  numbers, every piece must be valid or nothing is extracted. For example,
  `0987654321 +1 599 999 9999` returns `[]`; with `/` or `,` it returns the
  Ecuadorian number.

All numbers in this repository are made up.

## Running the tests

Requires Python 3.10 or newer.

```bash
pip install -r requirements-dev.txt
pytest
```

One test is skipped on purpose: it is a fill-in-the-blanks exercise.

## License

[MIT](LICENSE)
