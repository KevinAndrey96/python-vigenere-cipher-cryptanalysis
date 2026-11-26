import io
import subprocess
import sys
from pathlib import Path

import pytest

from vigenere import encrypt
from vigenere.cli import main

SPANISH = (Path(__file__).parent / "fixtures" / "don_quijote.txt").read_text(encoding="utf-8")


def run(argv: list[str], stdin: str = "") -> tuple[int, str]:
    output = io.StringIO()
    status = main(argv, stdin=io.StringIO(stdin), stdout=output)

    return status, output.getvalue()


def test_encrypts_and_decrypts_arguments() -> None:
    assert run(["encrypt", "-k", "LEMON", "attack at dawn"]) == (0, "LXFOPVEFRNHR\n")
    assert run(["decrypt", "-k", "LEMON", "LXFOPVEFRNHR"]) == (0, "ATTACKATDAWN\n")


def test_keep_format_and_stdin() -> None:
    assert run(["encrypt", "-k", "lemon", "--keep-format"], "Attack at dawn!") == (
        0,
        "Lxfopv ef rnhr!\n",
    )


def test_cracks_from_stdin() -> None:
    status, output = run(["crack", "-l", "es"], encrypt(SPANISH, "MANCHA"))

    assert status == 0
    assert output.startswith("clave: MANCHA\nENUNLUGARDELAMANCHA")


def test_reports_errors_with_exit_code_two(capsys: pytest.CaptureFixture[str]) -> None:
    assert run(["encrypt", "-k", "123", "hola"]) == (2, "")
    assert run(["crack", "A"]) == (2, "")
    assert capsys.readouterr().err.count("error:") == 2


def test_module_entry_point() -> None:
    completed = subprocess.run(
        [sys.executable, "-m", "vigenere", "encrypt", "-k", "LEMON", "ATTACKATDAWN"],
        capture_output=True,
        text=True,
        check=True,
    )

    assert completed.stdout == "LXFOPVEFRNHR\n"
