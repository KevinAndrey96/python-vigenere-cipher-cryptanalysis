"""Ciphertext-only attack on Vigenère: key length by index of coincidence,
then each key letter by a chi-squared fit against letter frequencies."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from enum import StrEnum

from vigenere.cipher import ALPHABET, decrypt, normalize

ENGLISH_FREQUENCIES = (
    8.167, 1.492, 2.782, 4.253, 12.702, 2.228, 2.015, 6.094, 6.966, 0.153, 0.772, 4.025, 2.406,
    6.749, 7.507, 1.929, 0.095, 5.987, 6.327, 9.056, 2.758, 0.978, 2.360, 0.150, 1.974, 0.074,
)  # fmt: skip
SPANISH_FREQUENCIES = (
    12.53, 1.42, 4.68, 5.86, 13.68, 0.69, 1.01, 0.70, 6.25, 0.44, 0.02, 4.97, 3.15,
    6.71, 8.68, 2.51, 0.88, 6.87, 7.98, 4.63, 3.93, 0.90, 0.01, 0.22, 0.90, 0.52,
)  # fmt: skip


class Language(StrEnum):
    ENGLISH = "en"
    SPANISH = "es"

    @property
    def frequencies(self) -> tuple[float, ...]:
        return ENGLISH_FREQUENCIES if self is Language.ENGLISH else SPANISH_FREQUENCIES

    @property
    def coincidence(self) -> float:
        """Expected index of coincidence of plaintext in this language."""
        total = sum(self.frequencies)

        return sum((share / total) ** 2 for share in self.frequencies)


DIVISOR_RATIO = 0.9


class CryptanalysisError(ValueError):
    """Raised when the ciphertext is too short to attack."""


@dataclass(frozen=True, slots=True)
class CrackResult:
    key: str
    plaintext: str
    coincidence_by_length: dict[int, float]


def index_of_coincidence(text: str) -> float:
    """Probability that two letters drawn without replacement are equal.

    About 0.066 for English, 0.077 for Spanish and 0.038 for uniform random
    letters, which is what makes the key length visible.
    """
    letters = normalize(text)
    total = len(letters)
    if total < 2:
        return 0.0
    counts = Counter(letters)

    return sum(count * (count - 1) for count in counts.values()) / (total * (total - 1))


def columns(text: str, key_length: int) -> list[str]:
    """Letters enciphered with the same key letter, one string per column."""
    letters = normalize(text)

    return [letters[offset::key_length] for offset in range(key_length)]


def average_coincidence(text: str, key_length: int) -> float:
    return sum(index_of_coincidence(column) for column in columns(text, key_length)) / key_length


def estimate_key_length(ciphertext: str, max_length: int = 20) -> tuple[int, dict[int, float]]:
    """Key length whose columns look most like natural language.

    Multiples of the true length score as high or higher (their columns are
    shorter samples of the same alphabets), so the answer is the smallest
    divisor of the best length that keeps at least 90% of its score. Partial
    divisors such as 6 for a 12-letter key only mix alphabets and fall short.
    """
    letters = normalize(ciphertext)
    longest = min(max_length, len(letters) // 2)
    if longest < 1:
        raise CryptanalysisError("ciphertext needs at least two letters")
    scores = {length: average_coincidence(letters, length) for length in range(1, longest + 1)}
    best = max(scores, key=lambda length: scores[length])
    length = next(
        divisor
        for divisor in range(1, best + 1)
        if best % divisor == 0 and scores[divisor] >= DIVISOR_RATIO * scores[best]
    )

    return length, scores


def chi_squared(column: str, shift: int, language: Language) -> float:
    """Goodness of fit of a column decrypted with shift to the language."""
    total = len(column)
    counts = Counter(ALPHABET[(ALPHABET.index(letter) - shift) % 26] for letter in column)
    weights = language.frequencies
    scale = total / sum(weights)

    return sum(
        (counts.get(letter, 0) - weight * scale) ** 2 / (weight * scale)
        for letter, weight in zip(ALPHABET, weights, strict=True)
    )


def best_shift(column: str, language: Language) -> int:
    return min(range(26), key=lambda shift: chi_squared(column, shift, language))


def crack(
    ciphertext: str, language: Language = Language.ENGLISH, max_length: int = 20
) -> CrackResult:
    """Recovers the key and plaintext from ciphertext alone.

    Works reliably when the text has a few dozen letters per key letter.
    """
    length, scores = estimate_key_length(ciphertext, max_length)
    key = "".join(ALPHABET[best_shift(column, language)] for column in columns(ciphertext, length))

    return CrackResult(key, decrypt(ciphertext, key), scores)
