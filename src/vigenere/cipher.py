"""Vigenère polyalphabetic cipher over the 26-letter Latin alphabet."""

from __future__ import annotations

import unicodedata

ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
_SIZE = len(ALPHABET)


class InvalidKeyError(ValueError):
    """Raised when a key has no letters left after normalization."""


def normalize(text: str) -> str:
    """Uppercase letters only, with accents removed (á -> A, ñ -> N)."""
    decomposed = unicodedata.normalize("NFD", text.upper())

    return "".join(char for char in decomposed if char in ALPHABET)


def _shifts(key: str) -> list[int]:
    letters = normalize(key)
    if not letters:
        raise InvalidKeyError("key must contain at least one letter")

    return [ALPHABET.index(letter) for letter in letters]


def _transform(text: str, key: str, direction: int, preserve_format: bool) -> str:
    shifts = _shifts(key)
    if not preserve_format:
        letters = normalize(text)

        return "".join(
            ALPHABET[(ALPHABET.index(letter) + direction * shifts[index % len(shifts)]) % _SIZE]
            for index, letter in enumerate(letters)
        )

    output: list[str] = []
    position = 0
    for char in text:
        base = normalize(char)
        if len(base) != 1:
            output.append(char)
            continue
        shifted = ALPHABET[
            (ALPHABET.index(base) + direction * shifts[position % len(shifts)]) % _SIZE
        ]
        output.append(shifted if char.isupper() else shifted.lower())
        position += 1

    return "".join(output)


def encrypt(plaintext: str, key: str, *, preserve_format: bool = False) -> str:
    """C_i = (P_i + K_(i mod m)) mod 26.

    By default the output keeps only letters, as in the classical cipher.
    With preserve_format=True spaces, punctuation and case are kept and the
    key only advances on letters; accented letters lose their accent.
    """
    return _transform(plaintext, key, 1, preserve_format)


def decrypt(ciphertext: str, key: str, *, preserve_format: bool = False) -> str:
    """P_i = (C_i - K_(i mod m)) mod 26."""
    return _transform(ciphertext, key, -1, preserve_format)
