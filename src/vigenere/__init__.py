"""Vigenère cipher with a ciphertext-only cryptanalysis toolkit."""

from vigenere.cipher import ALPHABET, InvalidKeyError, decrypt, encrypt, normalize
from vigenere.cryptanalysis import (
    CrackResult,
    CryptanalysisError,
    Language,
    crack,
    estimate_key_length,
    index_of_coincidence,
)

__all__ = [
    "ALPHABET",
    "CrackResult",
    "CryptanalysisError",
    "InvalidKeyError",
    "Language",
    "crack",
    "decrypt",
    "encrypt",
    "estimate_key_length",
    "index_of_coincidence",
    "normalize",
]
