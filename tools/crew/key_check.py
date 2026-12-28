#!/usr/bin/env python3
"""The key check: no exchange key, private key or broker's order address anywhere in the lab.

usage: python3 tools/key_check.py [<folder>]        (default: the lab) prints every finding; exit 1 on any
why: book chapter 22; SEC 15c3-5
     (c)(2)(iii): access to trading only for persons the firm approved in advance. The lab trades on paper: the owner
     keeps the exchange connection outside it, so a key or an order address inside it is always a finding.
Reads every file git tracks or would track in the folder (untracked files included, ignored ones and the data store
left out), as text; a file that is not text is skipped and counted. What counts as a finding:
  K1 an exchange key or secret written as a value: api_key, api_secret, secret_key, private_key, apiKey, ... = a run of
     20 or more letters and digits (a name without a value, or a placeholder such as <your key>, is not a finding);
  K2 a PEM private key block (-----BEGIN ... PRIVATE KEY-----);
  K3 a wallet private key: 0x and 64 hex digits beside the word key, secret, wallet or signer;
  K4 an address that places orders at an exchange (the order and account paths of the big exchanges' interfaces);
     public market-data addresses are not findings.
"""
import os as _os, sys as _sys
_REAL = _os.path.abspath(__file__)
if _os.path.islink(_REAL):   # tools/<name> is a pointer to <folder>/<name>: follow that one link only
    _REAL = _os.path.normpath(_os.path.join(_os.path.dirname(_REAL), _os.readlink(_REAL)))
# tools/<name>, wherever this file sits: its own folder under tools/ (crew, disk, ...) or tools/ itself
_TOOLFILE = (_os.path.join(_os.path.dirname(_os.path.dirname(_REAL)), _os.path.basename(_REAL))
             if _os.path.basename(_os.path.dirname(_REAL)) in ('crew', 'disk', 'data', 'research', 'models', 'trading', 'screens', 'building') else _REAL)
if __name__ == "__main__" and _os.path.dirname(_TOOLFILE) not in _sys.path:
    _sys.path.insert(0, _os.path.dirname(_TOOLFILE))   # sibling tools are imported from tools/
import os
import re
import subprocess
import sys

PATTERNS = {
    "K1 key or secret value": re.compile(
        r"(?i)\b(api[_-]?key|api[_-]?secret|secret[_-]?key|access[_-]?key|private[_-]?key|apikey|apisecret|secret)\b"
        r"\s*[\"']?\s*[:=]\s*[\"']?([A-Za-z0-9+/_-]{20,})"),
    "K2 PEM private key": re.compile(r"-----BEGIN (?:[A-Z]+ )?PRIVATE KEY-----"),
    "K3 wallet private key": re.compile(r"(?i)(key|secret|wallet|signer)[^\n]{0,40}\b0x[0-9a-f]{64}\b"),
    "K4 exchange order address": re.compile(
        r"(?i)(api\.binance\.com/(api|sapi)/v\d/(order|account|margin)|fapi\.binance\.com/fapi/v\d/(order|account|leverage)"
        r"|api\.hyperliquid\.xyz/exchange|api\.bybit\.com/v5/(order|position)|api\.coinbase\.com/api/v3/brokerage/orders"
        r"|api\.kraken\.com/0/private/|www\.okx\.com/api/v5/trade/)"),
}


def files(folder):
    """Every file git tracks or would track (tracked and untracked, not ignored), outside data/."""
    r = subprocess.run(["git", "-C", folder, "ls-files", "-co", "--exclude-standard", "-z"], capture_output=True)
    if r.returncode != 0:
        names = []
        for root, dirs, fs in os.walk(folder):
            dirs[:] = [d for d in dirs if d not in (".git", "data")]
            names += [os.path.relpath(os.path.join(root, f), folder) for f in fs]
    else:
        names = [n for n in r.stdout.decode().split("\0") if n]
    return sorted(n for n in names if not (n == "data" or n.startswith("data/")))


def scan(folder):
    """([(file, line, kind, text)], files read, files skipped as not text)."""
    out, read, skipped = [], 0, 0
    for rel in files(folder):
        p = os.path.join(folder, rel)
        if not os.path.isfile(p) or os.path.islink(p):
            continue
        try:
            with open(p, encoding="utf-8") as fh:
                text = fh.read()
        except (UnicodeDecodeError, OSError):
            skipped += 1
            continue
        read += 1
        for i, ln in enumerate(text.splitlines(), 1):
            for kind, pat in PATTERNS.items():
                if pat.search(ln):
                    out.append((rel, i, kind, ln.strip()[:120]))
    return out, read, skipped


def main():
    folder = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(_TOOLFILE))
    found, read, skipped = scan(folder)
    for rel, i, kind, _ in found:
        print(f"FOUND  {rel}:{i}  {kind}")     # the value itself is never printed
    print(f"{len(found)} finding(s) in {read} text files ({skipped} not text, skipped)")
    sys.exit(1 if found else 0)


if __name__ == "__main__":
    main()
