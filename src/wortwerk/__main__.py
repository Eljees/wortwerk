"""Allow running WortWerk as ``python -m wortwerk``."""

from .cli import main

if __name__ == "__main__":
    raise SystemExit(main())
