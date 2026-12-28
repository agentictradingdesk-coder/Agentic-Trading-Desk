#!/usr/bin/env python3
"""Read-only exact handover bundle verification. No seat or market commands.
Candidate: --candidate. Accepted: --acceptance-sha256 HASH from the anchored
reviewer board line, not merely the colocated pointer. This is an integrity
check under cooperative local ownership, not cryptographic reviewer identity.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys

class Refused(ValueError):
    pass

def unique_pairs(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            raise Refused('duplicate JSON key: ' + key)
        out[key] = value
    return out

def read(root, rel):
    if not isinstance(rel, str) or not rel or Path(rel).is_absolute() or any(x in ('', '.', '..') for x in rel.split('/')):
        raise Refused('invalid relative path')
    p = root
    for part in rel.split('/'):
        p = p / part
        if p.is_symlink():
            raise Refused('symlink in bundle path: ' + rel)
    if not p.is_file() or p.stat().st_size > 2000000:
        raise Refused('missing, nonregular or oversized file: ' + rel)
    return p.read_bytes()

def obj(raw):
    value = json.loads(raw, object_pairs_hook=unique_pairs)
    if not isinstance(value, dict):
        raise Refused('expected JSON object')
    return value

def digest(raw):
    return hashlib.sha256(raw).hexdigest()

def verify(root, candidate=False, acceptance_sha256=None):
    root = Path(root).resolve()
    pointer = obj(read(root, 'BUNDLE.json'))
    if pointer.get('kind') != 'HANDOVER_BUNDLE_V1' or pointer.get('version') != '1.5':
        raise Refused('unsupported bundle')
    payload_raw = read(root, 'BUNDLE_PAYLOAD.json')
    payload_sha = digest(payload_raw)
    if pointer.get('payload_sha256') != payload_sha:
        raise Refused('payload manifest hash mismatch')
    payload = obj(payload_raw)
    if payload.get('kind') != 'HANDOVER_PAYLOAD_V1' or payload.get('version') != '1.5':
        raise Refused('unsupported payload')
    if not isinstance(payload.get('scope'), str) or not payload['scope'].strip():
        raise Refused('payload scope is required')
    files = payload.get('files')
    if not isinstance(files, list) or not files:
        raise Refused('empty file manifest')
    paths = set()
    for row in files:
        if not isinstance(row, dict) or set(row) != {'path', 'bytes', 'sha256'}:
            raise Refused('invalid file entry')
        path = row['path']
        if not isinstance(path, str) or path in paths or path in ('BUNDLE.json', 'BUNDLE_PAYLOAD.json', 'ACCEPTANCE.json'):
            raise Refused('duplicate or circular file entry')
        paths.add(path)
        raw = read(root, path)
        if type(row['bytes']) is not int or row['bytes'] != len(raw) or row['sha256'] != digest(raw):
            raise Refused('file mismatch: ' + path)
    required = {'SKILL.md', 'SEATS.tsv', 'scripts/handover_v1.py', 'scripts/test_handover_v1.py',
                'scripts/verify_bundle.py', 'prompts/TAKEOVER_V2.md', 'prompts/HANDOVER_V2.md'}
    if not required <= paths:
        raise Refused('missing required payload paths: ' + ', '.join(sorted(required - paths)))
    if candidate:
        if pointer.get('status') not in ('CANDIDATE', 'RELEASE_OK'):
            raise Refused('revoked or invalid bundle')
        return {'status': 'CANDIDATE_INTEGRITY_ONLY', 'files': len(files), 'payload_sha256': payload_sha}
    if pointer.get('status') != 'RELEASE_OK':
        raise Refused('bundle is not RELEASE_OK')
    if not isinstance(acceptance_sha256, str) or not re.fullmatch('[0-9a-f]{64}', acceptance_sha256):
        raise Refused('need full acceptance hash from actual reviewer board approval')
    acceptance_raw = read(root, 'ACCEPTANCE.json')
    if digest(acceptance_raw) != acceptance_sha256 or pointer.get('acceptance_sha256') != acceptance_sha256:
        raise Refused('acceptance hash mismatch')
    acceptance = obj(acceptance_raw)
    if (acceptance.get('kind') != 'HANDOVER_RELEASE_ACCEPTANCE_V1' or acceptance.get('verdict') != 'RELEASE_OK'
            or acceptance.get('payload_sha256') != payload_sha or acceptance.get('reviewer') != 'GPT'
            or acceptance.get('scope') != payload.get('scope')):
        raise Refused('acceptance does not bind this exact payload and scope')
    return {'status': 'RELEASE_OK', 'files': len(files), 'payload_sha256': payload_sha,
            'acceptance_sha256': acceptance_sha256, 'scope': payload['scope']}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root', default=str(Path(__file__).resolve().parent.parent))
    p.add_argument('--candidate', action='store_true', help='integrity only, never adoption approval')
    p.add_argument('--acceptance-sha256')
    args = p.parse_args()
    try:
        print(json.dumps(verify(args.root, args.candidate, args.acceptance_sha256), sort_keys=True))
        return 0
    except (Refused, OSError, ValueError, TypeError) as exc:
        print('REFUSED: ' + str(exc), file=sys.stderr)
        return 2

if __name__ == '__main__':
    raise SystemExit(main())
