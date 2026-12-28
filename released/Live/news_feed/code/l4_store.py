"""l4_store.py (news_feed V1.2, LIVE4 31 Oct 2026): LAYER 4, every file the feed writes, each written whole (tmp, fsync, os.replace;
TOOL_DESIGN 5a): the live segments (live/day=<D>/seg_<HHMMSS>[_k].jsonl), the instrument lists (state/lists/<source>.json), the health
files (health/now.json, health/day=<D>/health_<HH>.json), the sealed day (sealed/day=<D>/items.csv + MANIFEST.json, sec 5) and the
catalog of every file and column (CATALOG_V1.tsv equals catalog_text()). Imports layers 0, 2 and 3.
Each function is the V1.1 code of the same job (news_feed.py a4dec838a55521ad: Feed._write_segments, the list write of
Feed._ingest_list, the files of Feed._write_health, seal, catalog, catalog_text), moved."""
import csv
import os

from l0_base import (ITEM_COLUMNS, SealError, file_sha16, health_hour_path, health_now_path, json_line, list_state_path, live_dir,
                     sealed_dir, write_json, write_whole)
from l2_readback import read_segment_strict, segment_names
from l3_rules import day_of, hms_of, hour_of


# ------------------------------------------------------------------ live segments
def write_segments(root, rows):
    """the rows of one pass -> one segment per UTC day of known_at, named by the first row's time (a second segment of the same second
    gets _1, _2, ...); nothing is written for a pass without rows"""
    by_day = {}
    for r in rows:
        by_day.setdefault(day_of(int(r['known_at_utc'])), []).append(r)
    for D, rs in sorted(by_day.items()):
        d = live_dir(root, D)
        name = 'seg_%s.jsonl' % hms_of(int(rs[0]['known_at_utc']))
        k = 1
        while os.path.exists(os.path.join(d, name)):
            name = 'seg_%s_%d.jsonl' % (hms_of(int(rs[0]['known_at_utc'])), k); k += 1
        write_whole(os.path.join(d, name), ''.join(json_line({c: r[c] for c in ITEM_COLUMNS}) for r in rs))


# ------------------------------------------------------------------ instrument lists (sec 3)
def write_list_state(root, name, known_at, the_list):
    write_json(list_state_path(root, name), {'source': name, 'known_at_utc': known_at, 'list': the_list})


# ------------------------------------------------------------------ health (sec 6)
def write_health(root, now, h):
    """the same health record to health/now.json and to this hour's health/day=<D>/health_<HH>.json"""
    write_json(health_now_path(root), h)
    write_json(health_hour_path(root, day_of(now), hour_of(now)), h)


# ------------------------------------------------------------------ the sealer (sec 5)
def seal(root, D, code_sha='', sources_sha=''):
    """day D's live segments -> sealed/day=D/items.csv (tab separated, ITEM_COLUMNS, rows in (known_at, item_id) order) + MANIFEST.json;
    raises SealError and writes nothing when a segment does not load whole or the written file does not read back equal"""
    D = int(D)
    d = live_dir(root, D)
    rows = []; seg_sha = {}
    for n in segment_names(root, D):
        rows.extend(read_segment_strict(os.path.join(d, n)))
        seg_sha[n] = file_sha16(os.path.join(d, n))
    ids = [r['item_id'] for r in rows]
    if len(ids) != len(set(ids)):
        raise SealError('day %d: an item_id twice in the segments' % D)
    rows.sort(key=lambda r: (int(r['known_at_utc']), r['item_id']))
    text = '\t'.join(ITEM_COLUMNS) + '\n' + ''.join('\t'.join(r[c] for c in ITEM_COLUMNS) + '\n' for r in rows)
    out = sealed_dir(root, D)
    os.makedirs(out, exist_ok=True)
    tmp = os.path.join(out, 'items.csv.check')
    write_whole(tmp, text)
    with open(tmp, encoding='utf-8') as f:
        back = list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))
    if [{c: r[c] for c in ITEM_COLUMNS} for r in back] != rows:
        os.replace(tmp, tmp + '.refused')
        raise SealError('day %d: items.csv does not read back equal to the segments' % D)
    os.replace(tmp, os.path.join(out, 'items.csv'))
    p = os.path.join(out, 'items.csv')
    write_json(os.path.join(out, 'MANIFEST.json'), {'day': D, 'rows': len(rows), 'items_sha16': file_sha16(p), 'segments': seg_sha,
                                                    'code_sha16': code_sha, 'sources_sha16': sources_sha, 'columns': ITEM_COLUMNS})
    return p


# ------------------------------------------------------------------ catalog (CATALOG_V1.tsv equals it)
ITEMS_MEANING = {
    'item_id': ('sha16', 'sha16(source + canonical link); no link: sha16(source + folded title + published)'),
    'source': ('name', 'the source name in SOURCES_NEWS_V1.tsv'),
    'source_kind': ('enum', 'venue, list_diff, policy or desk'),
    'trust': ('enum', 'A = the source is the event; B = a desk reporting it; C = a machine list of others'),
    'published_utc': ('us UTC', "the source's own time, integer microseconds; '' when the source gives none"),
    'published_conf': ('enum', 'PUBLISHER, DATE_ONLY or NONE'),
    'known_at_utc': ('us UTC', "the moment the source's answer came back to us; never backdated, never moved"),
    'first_poll_after_start': ('0/1', "1 on the rows of the source's first good poll after this process started"),
    'title': ('text', "the item's title, one line; a list row: '<source> <symbol> <field>: <old> -> <new>'"),
    'url': ('text', 'the link as the source gave it (item_id uses its canonical form)'),
    'symbols': ('text', "the venue's own symbol fields, space separated; a list row: the symbol"),
    'body_hint': ('text', 'the first 300 characters of the summary when the source gives one')}
MANIFEST_MEANING = (('day', 'YYYYMMDD', 'the sealed UTC day'), ('rows', 'count', 'rows in items.csv'),
                    ('items_sha16', 'sha16', 'sha16 of items.csv'), ('segments', '{name: sha16}', 'every live segment sealed'),
                    ('code_sha16', 'sha16', 'news_feed.py that sealed it'), ('sources_sha16', 'sha16', 'SOURCES_NEWS_V1.tsv in use'),
                    ('columns', 'list', 'the items.csv columns'))
HEALTH_MEANING = (('written_utc', 'us UTC', 'this pass'), ('clock_offset_ms', 'ms', 'our clock minus NTP, read once an hour; null if not read'),
                  ('started_utc', 'us UTC', 'this process start'), ('gate', 'enum', 'RUN or PAUSE as read this pass'),
                  ('red', 'list', 'the sources RED now'),
                  ('sources.<name>.status', 'enum', 'GREEN, AMBER (1 or 2 failed polls) or RED (3 failed, silent past its bar, a list poll failed)'),
                  ('sources.<name>.reasons', 'list', 'why AMBER or RED, in words'),
                  ('sources.<name>.last_poll_utc', 'us UTC', 'last poll answer or failure'),
                  ('sources.<name>.last_new_utc', 'us UTC', 'last new row (the process start before any)'),
                  ('sources.<name>.errors', 'count', 'failed polls since start'),
                  ('sources.<name>.fails_in_row', 'count', 'failed polls in a row now'),
                  ('sources.<name>.polls', 'count', 'polls since start'),
                  ('sources.<name>.polls_skipped_gate', 'count', 'big list polls skipped while the gate read PAUSE'),
                  ('sources.<name>.old', 'count', 'items older than 14 days at first sight: counted, not written'),
                  ('sources.<name>.rows_last', 'count', 'rows (or list symbols) in the last good answer'),
                  ('sources.<name>.new_last', 'count', 'new rows written from the last poll'),
                  ('sources.<name>.kind', 'enum', 'the source kind'), ('sources.<name>.trust', 'enum', 'the source trust'))
LIST_MEANING = (('source', 'name', 'the list source'), ('known_at_utc', 'us UTC', 'when this list came back'),
                ('list', '{symbol: {field: value}}', 'the whole list as last read'))


def catalog():
    out = []
    for f in ('sealed/day=<D>/items.csv', 'live/day=<D>/seg_<HHMMSS>.jsonl'):
        for c in ITEM_COLUMNS:
            out.append(dict(file=f, column=c, unit=ITEMS_MEANING[c][0], meaning=ITEMS_MEANING[c][1]))
    for c, u, m in MANIFEST_MEANING:
        out.append(dict(file='sealed/day=<D>/MANIFEST.json', column=c, unit=u, meaning=m))
    for c, u, m in HEALTH_MEANING:
        for f in ('health/now.json', 'health/day=<D>/health_<HH>.json'):
            out.append(dict(file=f, column=c, unit=u, meaning=m))
    for c, u, m in LIST_MEANING:
        out.append(dict(file='state/lists/<source>.json', column=c, unit=u, meaning=m))
    return out


def catalog_text():
    rows = catalog()
    return ('file\tcolumn\tunit\tmeaning\n'
            '# CATALOG_V1 of news_feed (tool 1), generated by news_feed.py --catalog; a test keeps it equal to catalog()\n' +
            ''.join('%s\t%s\t%s\t%s\n' % (r['file'], r['column'], r['unit'], r['meaning']) for r in rows))
