"""ll_l4_catalog.py (Live/live_layer V1.2, LIVE4 helper 31 Oct 2026; ARCHITECTURE.md 6.1, layer L4; V1.1 livelayer_v1_catalog_v3.py, BUILD1
22 Oct 2026 = catalog_v2 49ea2c99 + ONE bookkeeping code, LAB1 ruling 14:25:07Z: LIVE.C0_FIRE_INPUT_HOLED). The catalog rows the seal
writes into every live day (seal_v9.catalog): both GENERATED from code, never typed:
  live_rows(blocks)   the live codes = Engine.blocks() (PRICE, A1.S01, A1.S02 from the engine; NAUTILUS.* with the indicators; C0, A01,
                      A02 from BUILD2's alarms), one row each in lab3.write's columns
  seal_rows()         the engine's bookkeeping codes it seals (LATE.*, LIVE.*): not live codes, so never in blocks() (L-T16)
Moved verbatim: SEAL_CODES, live_rows, seal_rows (the only names the seal reads). NOT moved: the catalog CLI (COLS, text, texts, main:
`livelayer_v1_catalog_v3.py --write | --check <dir>`), which builds its catalog from engine_v7 + seal_v2 (B2, kept as found): it stays
in tree/team/LIVELAYER/code/livelayer_v1_catalog_v3.py, unchanged, and the service never runs it."""

# the engine's bookkeeping codes (sealed in LATE and METRICS_LIVE); one row each: (code, store, clock, scope, meaning, unit)
SEAL_CODES = (
    ('LATE.PRICE.PX', 'ROWS', 'event', 'coin', 'a PRICE bin corrected after it was used: its close (as_of = te, known_at = the correction)', 'price'),
    ('LATE.PRICE.TL', 'ROWS', 'event', 'coin', 'a PRICE bin corrected after it was used: its last trade time', 'timestamp_us'),
    ('LATE.PRICE.N', 'ROWS', 'event', 'coin', 'a PRICE bin corrected after it was used: its trade count', 'count'),
    ('LATE.A1.S01', 'ROWS', 'event', 'coin', 'an A1.S01 step corrected after it was used (the value as used never changes)', 'usd'),
    ('LATE.A1.S02', 'ROWS', 'event', 'coin', 'an A1.S02 step corrected after it was used (the value as used never changes)', 'usd'),
    ('LIVE.STEP.PRICE', 'ROWS', 'event', 'market', 'a PRICE step: known_at minus its close (te + w), us; stale = the trade stream behind', 'us'),
    ('LIVE.STEP.A1', 'ROWS', 'event', 'market', 'an A1 step: known_at minus its close (t_k + w), us; stale = the liq stream behind', 'us'),
    ('LIVE.NROWS.PRICE', 'ROWS', 'event', 'market', 'a PRICE step: trade rows in it over all coins when computed', 'count'),
    ('LIVE.NROWS.A1', 'ROWS', 'event', 'market', 'an A1 step: liquidation rows in it over all coins when computed', 'count'),
    ('LIVE.C0_FIRE_INPUT_HOLED', 'ROWS', 'event', 'coin', 'a C0 fire whose input PRICE bin was found holed (raw trade ids missing) after the bin was used: as_of = the fire, known_at = when the hole was found, value = that bin end te', 'timestamp_us'),
)


def live_rows(blocks):
    out = []
    for b in sorted(blocks, key=lambda b: b['code']):
        st = 'BIN' if b['code'] == 'PRICE' else ('CLOCK' if b.get('kind') == 'CLOCK' else 'ROWS')
        clock = '' if b['code'] == 'PRICE' else ('event' if st == 'ROWS' else str(int(b['step_s'])))
        out.append(dict(code=b['code'], step_s=b['step_s'], kind=b.get('kind', ''), dtype=b.get('dtype', ''), inputs=b.get('inputs', ''),
                        card=b.get('card', ''), store=st, clock=clock, exact_k='0', scope='coin', meaning=b.get('rule', ''),
                        unit=b.get('unit', ''), level='live', block=b.get('block', 'engine' if b['code'] in ('PRICE', 'A1.S01', 'A1.S02') else 'alarms')))
    return out


def seal_rows():
    return [dict(code=c, step_s='event', kind='ROWS', dtype='rows', inputs='engine', card='', store=s, clock=k, exact_k='0', scope=sc,
                 meaning=m, unit=u, level='live', block='engine') for c, s, k, sc, m, u in SEAL_CODES]
