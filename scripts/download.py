"""Downloads the Stack Overflow survey data (2025 and 2026) into data/raw/.

The SHA-256 of each file is checked. If Stack Overflow changes the archive, the script
stops: otherwise we would get different figures from those in the scoping note.
The code is in src/so_ece/download.py (the app also uses it to download
the data on first launch).

Usage: uv run python scripts/download.py
"""

import sys

from so_ece.download import ChecksumError, ensure_data

if __name__ == "__main__":
    try:
        ensure_data()
    except ChecksumError as e:
        print(f"ERROR {e}", file=sys.stderr)
        sys.exit(1)
