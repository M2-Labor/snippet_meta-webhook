"""Executa a demo offline do webhook da Meta.

Uso::

    python run.py
"""

from __future__ import annotations

import subprocess  # nosec B404 - bootstrap local roda o alvo
import sys
from pathlib import Path

TARGET_SCRIPT = Path(__file__).resolve().parent / "meta_webhook.py"


def main() -> int:
    """Executa ``meta_webhook.py`` com o interpretador atual.

    Returns:
        Código de saída do script alvo.
    """
    return subprocess.call([sys.executable, str(TARGET_SCRIPT)])  # nosec B603 - args fixos


if __name__ == "__main__":
    sys.exit(main())
