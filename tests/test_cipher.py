import pytest
from hypothesis import given
from hypothesis import strategies as st

from vigenere import InvalidKeyError, decrypt, encrypt, normalize

letters = st.text(alphabet=st.characters(min_codepoint=65, max_codepoint=90), min_size=1)


def test_reproduces_the_original_2020_example() -> None:
    plaintext = "To be or not to be that is the question"

    assert encrypt(plaintext, "Relations") == "KSMEHZBBLKSMEMPOGAJXSEJCSFLZSY"
    assert decrypt("KSMEHZBBLKSMEMPOGAJXSEJCSFLZSY", "RELATIONS") == normalize(plaintext)


def test_classic_attack_at_dawn_example() -> None:
    assert encrypt("ATTACKATDAWN", "LEMON") == "LXFOPVEFRNHR"


def test_normalize_removes_accents_and_symbols() -> None:
    assert normalize("¡Él comió ñame, 3 veces!") == "ELCOMIONAMEVECES"


def test_preserve_format_keeps_spacing_case_and_key_alignment() -> None:
    ciphertext = encrypt("Attack at dawn!", "lemon", preserve_format=True)

    assert ciphertext == "Lxfopv ef rnhr!"
    assert decrypt(ciphertext, "LEMON", preserve_format=True) == "Attack at dawn!"


def test_key_a_is_the_identity() -> None:
    assert encrypt("HOLA", "A") == "HOLA"


@pytest.mark.parametrize("key", ["", "123", "  ¿? "])
def test_rejects_keys_without_letters(key: str) -> None:
    with pytest.raises(InvalidKeyError, match="at least one letter"):
        encrypt("HOLA", key)


@given(letters, letters)
def test_decrypt_inverts_encrypt(plaintext: str, key: str) -> None:
    assert decrypt(encrypt(plaintext, key), key) == plaintext


@given(st.text(), letters)
def test_preserve_format_round_trips_any_unaccented_text(text: str, key: str) -> None:
    ascii_text = "".join(char for char in text if char.isascii())

    assert decrypt(encrypt(ascii_text, key, preserve_format=True), key, preserve_format=True) == (
        ascii_text
    )
