# Cifrado de Vigenère y criptoanálisis en Python

[![CI](https://github.com/KevinAndrey96/python-vigenere-cipher-cryptanalysis/actions/workflows/ci.yml/badge.svg)](https://github.com/KevinAndrey96/python-vigenere-cipher-cryptanalysis/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.12%20%7C%203.13%20%7C%203.14-3776AB)
![Cobertura](https://img.shields.io/badge/cobertura-100%25-brightgreen)
![mypy](https://img.shields.io/badge/mypy-strict-2A6DB2)
[![Licencia: MIT](https://img.shields.io/badge/licencia-MIT-yellow.svg)](LICENSE)

Implementación tipada y probada del **cifrado de Vigenère** con un **ataque de solo texto cifrado**: estima la longitud de la clave con el índice de coincidencia, recupera cada letra con una prueba de chi cuadrado contra las frecuencias del inglés o del español y devuelve la clave y el texto plano sin conocer nada más que el criptograma.

## Contenido

- [El cifrado](#el-cifrado)
- [Cómo se rompe](#cómo-se-rompe)
- [Uso](#uso)
- [Arquitectura](#arquitectura)
- [Pruebas y calidad](#pruebas-y-calidad)
- [Historia del proyecto](#historia-del-proyecto)

## El cifrado

Con el alfabeto de 26 letras numerado de 0 a 25 y una clave $K$ de longitud $m$, cada letra se desplaza según la letra de la clave que le corresponde:

$$
C_i = (P_i + K_{i \bmod m}) \bmod 26, \qquad P_i = (C_i - K_{i \bmod m}) \bmod 26.
$$

El ejemplo del trabajo original de 2020 se reproduce exactamente:

```text
texto plano  TOBEORNOTTOBETHATISTHEQUESTION
clave        RELATIONSRELATIONSRELATIONSREL
cifrado      KSMEHZBBLKSMEMPOGAJXSEJCSFLZSY
```

Por defecto la salida conserva solo letras, como en el cifrado clásico. Con `preserve_format=True` se mantienen espacios, signos y mayúsculas, y la clave avanza solo sobre letras. Las tildes y la ñ se normalizan a su letra base (`á` pasa a `A`, `ñ` a `N`).

## Cómo se rompe

**1. Longitud de la clave.** El índice de coincidencia es la probabilidad de que dos letras tomadas al azar del texto sean iguales:

$$
IC = \frac{\sum_{j} n_j (n_j - 1)}{N (N - 1)}.
$$

Vale cerca de 0.066 en inglés, 0.078 en español y $1/26 \approx 0.038$ en letras uniformes. Al dividir el criptograma en $m$ columnas (letras en las posiciones $i, i + m, i + 2m, \dots$), cada columna es un simple desplazamiento César y su IC sube al nivel del idioma solo cuando $m$ es la longitud correcta. Con el primer párrafo de *Historia de dos ciudades* cifrado con `RELATIONS`:

| $m$ | 1 | 3 | 6 | 8 | **9** | 10 | 18 |
| :-- | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| IC medio | 0.041 | 0.048 | 0.050 | 0.042 | **0.073** | 0.042 | 0.075 |

Los múltiplos del periodo puntúan igual o más alto, porque sus columnas son muestras más cortas de los mismos alfabetos. Por eso el algoritmo toma la mejor longitud y devuelve su menor divisor que conserva al menos el 90 % de su puntuación: 9 en lugar de 18 en este ejemplo, y 12 para `CRYPTOGRAPHY` sin caer en el divisor 6, que solo mezcla alfabetos.

**2. Cada letra de la clave.** Para cada columna se prueban los 26 desplazamientos y se elige el que minimiza

$$
\chi^2(s) = \sum_{x} \frac{\big(O_x(s) - E_x\big)^2}{E_x},
$$

donde $O_x(s)$ es la frecuencia observada de la letra $x$ tras deshacer el desplazamiento $s$ y $E_x$ la esperada en el idioma elegido. Con unas pocas decenas de letras por columna el ataque recupera la clave completa.

## Uso

Requiere Python 3.12 o superior y [uv](https://docs.astral.sh/uv/).

```bash
uv sync
uv run vigenere encrypt -k LEMON "attack at dawn"
# LXFOPVEFRNHR
uv run vigenere encrypt -k kevin --keep-format "Ataquen al amanecer"
# Kxvyhor vt nweimpov
uv run vigenere decrypt -k LEMON LXFOPVEFRNHR
# ATTACKATDAWN
uv run vigenere encrypt -k MANCHA "$(cat tests/fixtures/don_quijote.txt)" | uv run vigenere crack -l es
# clave: MANCHA
# ENUNLUGARDELAMANCHADECUYONOMBRENOQUIEROACORDARME...
```

Si se omite el texto, cada comando lo lee de la entrada estándar. `crack` acepta `--language en|es` y `--max-length` (20 por defecto). Una clave sin letras o un criptograma demasiado corto terminan con código 2 y un mensaje en la salida de error.

Como librería:

```python
from vigenere import Language, crack, decrypt, encrypt, index_of_coincidence

cifrado = encrypt("To be or not to be that is the question", "RELATIONS")
decrypt(cifrado, "RELATIONS")          # 'TOBEORNOTTOBETHATISTHEQUESTION'
index_of_coincidence(cifrado)          # cercano a 0.038 en textos largos

resultado = crack(criptograma_largo, Language.SPANISH)
resultado.key, resultado.plaintext, resultado.coincidence_by_length
```

## Arquitectura

```text
src/vigenere/
  cipher.py          normalización, cifrado y descifrado
  cryptanalysis.py   índice de coincidencia, longitud de clave, chi cuadrado, crack
  cli.py             comandos encrypt, decrypt y crack
tests/
  fixtures/          textos de dominio público en inglés y español
```

Todas las funciones son puras y sin dependencias externas. Los errores de entrada se reportan con `InvalidKeyError` y `CryptanalysisError`, subclases de `ValueError`.

## Pruebas y calidad

```bash
uv run pytest --cov
uv run ruff check src tests && uv run ruff format --check src tests
uv run mypy
```

27 pruebas con cobertura del 100 % de líneas y ramas. Las pruebas basadas en propiedades con Hypothesis verifican que descifrar invierte al cifrar para textos y claves arbitrarios, con y sin formato. Las pruebas de criptoanálisis cifran el inicio de *Historia de dos ciudades* y de *Don Quijote* con claves de 5 a 12 letras y exigen recuperar la clave exacta y el texto completo. El pipeline de GitHub Actions ejecuta Ruff y mypy en modo estricto, las pruebas en Python 3.12, 3.13 y 3.14, una prueba de humo del comando instalado y la construcción del paquete con `twine check`.

## Historia del proyecto

El proyecto nació en marzo de 2020 como un script interactivo para la clase de criptografía, que cifraba y descifraba con matrices de caracteres de NumPy. En 2026 se reescribió como un paquete tipado, sin dependencias, con el ataque de Friedman y chi cuadrado, soporte para español, una interfaz de línea de comandos y pruebas automatizadas; además se eliminó del historial el entorno virtual que se había versionado. El código original se conserva en el tag [`v0.1-python-coursework-2020`](https://github.com/KevinAndrey96/python-vigenere-cipher-cryptanalysis/tree/v0.1-python-coursework-2020).

## Autor

**Kevin Andrey Herrera Silva** · [GitHub](https://github.com/KevinAndrey96)

## Licencia

Distribuido bajo la [licencia MIT](LICENSE).
