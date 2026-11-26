"""Command line interface: encrypt, decrypt and crack."""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence
from typing import TextIO

from vigenere.cipher import InvalidKeyError, decrypt, encrypt
from vigenere.cryptanalysis import CryptanalysisError, Language, crack


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="vigenere", description="Cifrado de Vigenère y criptoanálisis por coincidencias."
    )
    commands = parser.add_subparsers(dest="command", required=True)
    for name, summary in (("encrypt", "cifrar"), ("decrypt", "descifrar")):
        command = commands.add_parser(name, help=summary)
        command.add_argument("--key", "-k", required=True, help="clave alfabética")
        command.add_argument(
            "--keep-format", action="store_true", help="conservar espacios, signos y mayúsculas"
        )
        command.add_argument("text", nargs="?", help="texto; si se omite se lee de stdin")
    breaker = commands.add_parser("crack", help="recuperar la clave sin conocerla")
    breaker.add_argument(
        "--language", "-l", choices=[item.value for item in Language], default="en"
    )
    breaker.add_argument("--max-length", type=int, default=20, help="longitud máxima de clave")
    breaker.add_argument("text", nargs="?", help="texto cifrado; si se omite se lee de stdin")

    return parser


def main(
    argv: Sequence[str] | None = None,
    stdin: TextIO | None = None,
    stdout: TextIO | None = None,
) -> int:
    arguments = _parser().parse_args(argv)
    text = arguments.text if arguments.text is not None else (stdin or sys.stdin).read()
    target = stdout or sys.stdout
    try:
        if arguments.command == "crack":
            result = crack(text, Language(arguments.language), arguments.max_length)
            target.write(f"clave: {result.key}\n{result.plaintext}\n")

            return 0
        operation = encrypt if arguments.command == "encrypt" else decrypt
        target.write(operation(text, arguments.key, preserve_format=arguments.keep_format) + "\n")
    except (InvalidKeyError, CryptanalysisError) as error:
        print(f"error: {error}", file=sys.stderr)

        return 2

    return 0
