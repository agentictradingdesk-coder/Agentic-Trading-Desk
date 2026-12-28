"""Read only: what the keeper's real run (real_run.log) holds just before and after the run behind the failed line (out_k)."""

import sys
from pathlib import Path

LOG = Path(__file__).resolve().parents[1] / '.keeper' / 'real_run.log'


def main():
    text = LOG.read_text(encoding='utf-8', errors='replace')
    at = text.index('RUN out_k took')
    print(text[at - 5000 : at + 1200])
    return 0


if __name__ == '__main__':
    sys.exit(main())
