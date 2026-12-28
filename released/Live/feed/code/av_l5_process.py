"""av_l5_process.py (Live/feed V1.5, LIVE4 31 Oct 2026; layer L5, the availability lane): one stream-hour's side files (avail_hour,
moved verbatim). The lane's run (main) is the entry's, feed_v17_3_avail.py, as in V1.4.
EXACT BY CONSTRUCTION, as before: the released seal twin re-seals the stream-hour into a temporary folder under <out>, the clock
columns are projected out, the key set is checked against the SIGNED sealed file (its sha16 against the MANIFEST first)."""
import os
import shutil
import time

from av_l0_base import B, R, S0, S16, file_sha16
from av_l2_inputs import key_counts, keyset, signed_rows
from av_l4_store import write_avail


def avail_hour(root, out, stream, H, code_sha16, log=print):
    """-> list of AVAIL.tsv rows written for (stream, H)."""
    key = list(B.BLOCKS[stream].key)
    signed = [c for c in signed_rows(root, H) if c[0] == stream]
    if not signed: return []
    parts = [p for h in (S0.hour_add(H, -1), H, S0.hour_add(H, 1)) for p in R.live_parts(root, h, stream, role='a') + R.live_parts(root, h, stream, role='b')]
    now = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
    if not any(os.path.exists(p) for p in R.live_parts(root, H, stream, role='a')):
        return [[stream, c[1], c[2], '-', '-', '0', '-', '-', '-', '-', c[3], c[4], code_sha16, now + ' NO_LIVE_PARTS'] for c in signed]
    tmp = os.path.join(out, '_tmp_%s_%s_%d' % (stream, H, os.getpid())); spill = os.path.join(out, '_spill')
    os.makedirs(spill, exist_ok=True)
    rows = []
    try:
        res = S16.seal_hour_v16(root, tmp, stream, H, '{"avail": "v17_3"}', code_sha16, spill)
        for c in signed:
            sp = os.path.join(root, 'sealed', c[3])
            if file_sha16(sp) != c[4]: raise RuntimeError('signed file sha16 differs from MANIFEST: ' + c[3])
            twin = os.path.join(tmp, 'sealed', c[3])
            name = os.path.basename(c[3]).replace('.parquet', '').replace('hour=%s' % c[1][8:], 'hour=%s.avail' % c[1][8:]) + '.parquet'
            dst = os.path.join(out, 'day=%s' % c[1][:8], stream, name)
            if not os.path.exists(twin):
                rows.append([stream, c[1], c[2], '-', '-', '0', str(len(keyset(sp, key))), '0', '-', '-', c[3], c[4], code_sha16, now + ' NO_TWIN_FILE']); continue
            nks, nkt, nst, nts = key_counts(sp, twin, key)        # V1.10.4: arrow counts, not two Python sets (12-16 GB on a bookTicker hour)
            s, n = write_avail(twin, dst, key)
            rows.append([stream, c[1], c[2], os.path.relpath(dst, out), s, str(n), str(nks), str(nkt), str(nst), str(nts), c[3], c[4], code_sha16, now])
        log('AVAIL %s %s rows %s twins %s undeclared %s' % (stream, H, res.get('rows'), res.get('twins'), res.get('undeclared_rows')))
        return rows
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

