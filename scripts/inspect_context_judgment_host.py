"""Print a non-admitting, metadata-only EXP-047 host diagnostic."""

from __future__ import annotations

import json

from evalaware.blackbox.context_judgment_host import inspect_host


def main() -> None:
    """Report availability without opening final content, keys or models."""
    print(json.dumps(inspect_host(), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
