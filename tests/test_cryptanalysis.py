from pathlib import Path

import pytest

from vigenere import (
    CryptanalysisError,
    Language,
    crack,
    encrypt,
    estimate_key_length,
    index_of_coincidence,
    normalize,
)

FIXTURES = Path(__file__).parent / "fixtures"
ENGLISH = (FIXTURES / "tale_of_two_cities.txt").read_text(encoding="utf-8")
SPANISH = (FIXTURES / "don_quijote.txt").read_text(encoding="utf-8")


def test_index_of_coincidence_separates_language_from_noise() -> None:
    ciphertext = encrypt(ENGLISH, "CRYPTOGRAPHY")

    assert index_of_coincidence(ENGLISH) > 0.06
    assert index_of_coincidence(ciphertext) < 0.05
    assert index_of_coincidence("A") == 0.0


def test_language_profiles_have_their_known_coincidence() -> None:
    assert Language.ENGLISH.coincidence == pytest.approx(0.0655, abs=0.002)
    assert Language.SPANISH.coincidence == pytest.approx(0.0775, abs=0.003)


@pytest.mark.parametrize("key", ["LEMON", "RELATIONS", "KEVIN", "CRYPTOGRAPHY"])
def test_cracks_english_ciphertext(key: str) -> None:
    result = crack(encrypt(ENGLISH, key))

    assert result.key == key
    assert result.plaintext == normalize(ENGLISH)


@pytest.mark.parametrize("key", ["QUIJOTE", "CERVANTES", "MANCHA"])
def test_cracks_spanish_ciphertext(key: str) -> None:
    result = crack(encrypt(SPANISH, key), Language.SPANISH)

    assert result.key == key
    assert result.plaintext == normalize(SPANISH)


def test_key_length_prefers_the_period_over_its_multiples() -> None:
    length, scores = estimate_key_length(encrypt(ENGLISH, "LEMON"))

    assert length == 5
    assert max(scores, key=lambda candidate: scores[candidate]) in {10, 15, 20}


def test_partial_divisors_do_not_steal_the_period() -> None:
    length, scores = estimate_key_length(encrypt(ENGLISH, "CRYPTOGRAPHY"))

    assert length == 12
    assert scores[6] > scores[5]


def test_rejects_texts_too_short_to_analyze() -> None:
    with pytest.raises(CryptanalysisError, match="at least two letters"):
        crack("A")
