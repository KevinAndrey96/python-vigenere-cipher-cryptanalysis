# Cifrado Polialfabético de Vigenère con Tabula Recta en Python

[![Python 3.8+](https://img.shields.io/badge/Python-3.8%2B-blue.svg)](https://www.python.org/)
[![NumPy](https://img.shields.io/badge/NumPy-Supported-013243.svg)](https://numpy.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

Implementación didáctica del clásico **Cifrado de Vigenère** en Python mediante la construcción e indexación bidimensional de la **Tabula Recta** ($26 \times 26$) con **NumPy**. El proyecto ilustra el funcionamiento de los cifradores polialfabéticos por desplazamiento periódico sobre el alfabeto inglés tradicional.

---

## 🔐 Fundamento Histórico y Teórico

Descrito inicialmente por Giovan Battista Bellaso en 1553 y atribuido posteriormente a **Blaise de Vigenère** en 1586, este algoritmo fue considerado durante casi tres siglos como inexpugnable (*le chiffre indéchiffrable*).

A diferencia de los cifrados monoalfabéticos (como el cifrado César), que pueden romperse de forma trivial mediante análisis de frecuencias de una sola letra, el cifrado de Vigenère utiliza una palabra clave repetida para alternar dinámicamente entre múltiples alfabetos de desplazamiento.

### 1. La Tabula Recta

La **Tabula Recta** es una matriz cuadrada de $26 \times 26$ donde cada fila corresponde al alfabeto trasladado cíclicamente una posición hacia la izquierda con respecto a la fila precedente:

```text
    A B C D E F G H I J K L M N O P Q R S T U V W X Y Z
A   A B C D E F G H I J K L M N O P Q R S T U V W X Y Z
B   B C D E F G H I J K L M N O P Q R S T U V W X Y Z A
C   C D E F G H I J K L M N O P Q R S T U V W X Y Z A B
...
Z   Z A B C D E F G H I J K L M N O P Q R S T U V W X Y
```

### 2. Formulación Matemática

Sea $P = (P_0, P_1, \dots, P_{n-1})$ el mensaje claro y $K = (K_0, K_1, \dots, K_{m-1})$ la clave de longitud $m$, donde cada carácter se mapea a su valor numérico en $\mathbb{Z}_{26}$ ($A=0, B=1, \dots, Z=25$). La clave se repite periódicamente:

$$K'_i = K_{i \pmod m}$$

#### Cifrado

Cada letra cifrada $C_i$ se calcula como la suma modular del carácter claro y el carácter clave:

$$C_i \equiv (P_i + K'_i) \pmod{26}$$

En la Tabula Recta, esto equivale a localizar la intersección entre la fila de la clave $K'_i$ y la columna del texto claro $P_i$.

#### Descifrado

El texto claro se recupera restando modularmente la clave al carácter cifrado:

$$P_i \equiv (C_i - K'_i) \pmod{26}$$

En la Tabula Recta, se localiza la fila de la clave $K'_i$, se busca en dicha fila la columna donde se encuentra el carácter cifrado $C_i$, y el encabezado superior de dicha columna revela el texto claro $P_i$.

---

## 📂 Estructura del Repositorio

```text
vigenere/
├── main.py          # Script interactivo de construccion de Tabula Recta, cifrado y descifrado
├── Cifrado.png      # Captura de pantalla de ejecucion del cifrado en consola
└── Descifrado.png   # Captura de pantalla de ejecucion del descifrado en consola
```

---

## 🚀 Requisitos e Instalación

### Prerrequisitos

- **Python** (versión 3.8 o superior).
- Biblioteca **NumPy**.

### Instalación de Dependencias

```bash
pip install numpy
```

---

## 💻 Guía de Uso

Ejecuta el script desde tu terminal:

```bash
python main.py
```

### 1. Cifrado

1. Selecciona la opción `1`.
2. Introduce el texto claro (los espacios se omiten y las letras se normalizan a mayúsculas).
3. Introduce la palabra clave (ejemplo: `RELATIONS`).
4. El script generará e imprimirá la Tabula Recta de $26 \times 26$ en consola y mostrará el texto cifrado resultante.

### 2. Descifrado

1. Selecciona la opción `2`.
2. Introduce el texto cifrado.
3. Introduce la misma palabra clave.
4. El script consultará iterativamente la matriz y revelará el mensaje claro original.

---

## 📄 Licencia

Distribuido bajo la Licencia MIT. Consulta el archivo `LICENSE` para más información.
