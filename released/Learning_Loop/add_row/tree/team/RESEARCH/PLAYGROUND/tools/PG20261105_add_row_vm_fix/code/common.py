"""Shared formats for the research learning loop (V1). One place for the column lists, so every script agrees."""
import csv, datetime, json, os, re

LESSON_COLS = ['id', 'date_utc', 'seat', 'tags', 'what_happened', 'root_cause', 'cost_hours', 'rule_now', 'check_id', 'status', 'evidence']
RESULT_COLS = ['id', 'utc', 'seat', 'step', 'scheme', 'window', 'fires', 'waves', 'days', 'result', 'interval', 'verdict', 'ledger_row', 'evidence']
CHECK_COLS = ['check_id', 'lesson_id', 'plant_cmd', 'owner']
TRIED_COLS = ['id', 'utc', 'process', 'seat', 'run', 'what_tried', 'thought_file', 'expected', 'actual', 'verdict', 'failed_stage', 'fail_layer', 'why',
              'went_well', 'failed', 'slowed', 'gaps', 'improve', 'faster_next', 'not_waste', 'minutes_active', 'minutes_waiting', 'minutes_blocked',
              'closest_existing', 'tools_used', 'playground_ref', 'receipts', 'ledger_row', 'months_read', 'prompt_id', 'prompt_fix', 'model', 'next_action', 'lesson_id', 'reviewed_by']
GAP_COLS = ['id', 'utc', 'process', 'kind', 'what_missing', 'needed_for', 'why_existing_fails', 'playground_ref', 'status', 'evidence']
CHANGE_COLS = ['id', 'utc', 'process', 'what_changed', 'from_lesson', 'measure', 'before', 'after', 'status', 'evidence']
PROMPT_COLS = ['id', 'utc', 'prompt', 'version', 'process', 'file', 'sha16', 'model', 'parent', 'what_changed', 'why', 'eval_ref', 'before', 'after', 'status']
TRIED_VERDICTS = {'PLANNED', 'WORKED', 'FAILED', 'INVALID_TEST', 'NOT_MEASURABLE', 'UNSURE', 'STOPPED'}
FAIL_LAYERS = {'NONE', 'PREMISE', 'MEASURE', 'RULE', 'DATA', 'TOOL', 'PROCESS', 'PROMPT', 'COST'}
GAP_KINDS = {'METRIC', 'TOOL', 'DATA', 'TEST', 'PROCESS', 'SKILL', 'PROMPT'}
GAP_STATUSES = {'OPEN', 'PLAYGROUND', 'CLOSED', 'WONT_DO'}
CHANGE_STATUSES = {'PROPOSED', 'IN_FORCE', 'HELPED', 'NO_HELP', 'UNDONE'}
PROMPT_STATUSES = {'CANDIDATE', 'CURRENT', 'RETIRED', 'HISTORY'}
REPEAT_TAG = 'repeat:'  # a lesson tagged repeat:<old id> is the same mistake happening again
AGENT_KEYS = ['seat', 'updated_utc', 'read_first', 'goal', 'windows', 'tools', 'rules', 'status', 'handover']
HANDOVER_KEYS = ['doing', 'next', 'blocked_on', 'files']
STATUSES = {'OPEN', 'CLOSED', 'RETIRED'}
VERDICTS = {'PASS', 'FAIL', 'UNSURE', 'VOID'}
STAMP = re.compile(r'^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$')

ALWAYS_ON = [
    'coverage table first: every month and store you read has data (a quiet month is usually a hole)',
    'right windows from agent.json (find / check / blind); nothing past the seal',
    'rules, groups and thresholds frozen (sha16) with a PREREG ledger row before any check month is read',
    'count by wave (any coin within 30 min = one), never by fire',
    'no fixed minimum sizes: fires, waves, days and an interval; thin = gather more, not stop',
    'P&L only from raw stored prices, full cost (fees, gap, funding); sign test in the tool',
    'no look-ahead: a value known after the decision time is a label, never an input',
    'no bucketing all fires with one changed setting; group by mechanism first',
    'CPU rules and a dry run for any multi-job launcher',
    '"nothing left to try" is never a conclusion: write the next idea',
    'every metric you use: run reading-metrics metric_brief.py and quote its NEVER USE / EMPTY lines',
]


def now_utc():
    return datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def read_tsv(path):
    with open(path, newline='') as f:
        rows = list(csv.reader(f, delimiter='\t'))
    return (rows[0], rows[1:]) if rows else ([], [])


CONFIG = 'LOOP.json'  # at the loop root: {roster, tools_process, ledger, ledger_id_col, ledger_from, ledger_result_col, ledger_result_value}


def find_root(start, depth=3):
    """the loop root is the nearest folder holding LOOP.json, at most `depth` levels up; never a tree walk"""
    d = os.path.abspath(start)
    for _ in range(depth + 1):
        if os.path.isfile(os.path.join(d, CONFIG)):
            return d
        d = os.path.dirname(d)
    return ''


def load_config(root):
    """refuse a config that could pass an empty or partial check"""
    p = os.path.join(root, CONFIG)
    if not os.path.isfile(p):
        return None
    cfg = json.load(open(p))
    if not cfg.get('roster') or len(set(cfg['roster'])) != len(cfg['roster']):
        raise ValueError(f'{p}: roster must be a non-empty list of distinct folder names')
    if cfg.get('ledger') and not (cfg.get('ledger_id_col') and re.match(r'^\d{8}$', str(cfg.get('ledger_from', '')))):
        raise ValueError(f'{p}: a ledger needs ledger_id_col and ledger_from YYYYMMDD')
    cfg['ledger'] = os.path.expanduser(cfg.get('ledger', '')) if cfg.get('ledger') else ''
    if cfg['ledger'] and not os.path.isabs(cfg['ledger']):
        cfg['ledger'] = os.path.join(root, cfg['ledger'])
    return cfg


def ledger_ids(cfg):
    """the ids of the trial ledger, in file order, with their date (first 8 characters of the first column)"""
    with open(cfg['ledger']) as f:
        lines = [l.rstrip('\n').split('\t') for l in f if not l.startswith('#')]
    head = lines[0]
    k = head.index(cfg['ledger_id_col'])
    rc, rv = cfg.get('ledger_result_col', ''), cfg.get('ledger_result_value', '')
    j = head.index(rc) if rc else -1
    keep = [l for l in lines[1:] if len(l) > max(k, j) and l[k].strip()]
    if j >= 0:  # only result rows must be logged; a registration is not a try
        keep = [l for l in keep if l[j] == rv]
    return [(l[0][:8], l[k]) for l in keep], len([l for l in lines[1:] if not (j >= 0 and len(l) > j and l[j] != rv)])


# KNOWLEDGE table (SCO-A166R, 6 Nov 2026; asked for by the owner; plan team/RESEARCH/plans/PLAN_KNOWLEDGE_STORE_20261106.md section 12):
# market knowledge rows of one seat, KNOWLEDGE_<SEAT>_V1.tsv, written only by add_row; a correction is a new row naming the old kid in supersedes.
KNOWLEDGE_COLS = ['kid', 'utc', 'seat', 'mechanism', 'layer', 'claim', 'metric_codes', 'evidence_ref', 'evidence_kind', 'waves', 'tries', 'status',
                  'depends_on', 'supersedes', 'curator_ref', 'topic']
K_LAYERS_ORDER = ['OBSERVE', 'MECHANISM', 'ARCHETYPE', 'GOOD', 'BAD', 'BACKGROUND']  # the order of a mechanism page
K_LAYERS = set(K_LAYERS_ORDER)
K_EVIDENCE = {'OUR_GRADE', 'OUR_CARD', 'PAPER', 'NOTE'}
K_STATUSES = {'HYPOTHESIS', 'SUPPORTED', 'REFUTED', 'REVIEW', 'RETIRED'}
DEAD = {'REFUTED', 'RETIRED'}  # a row whose status is one of these puts the rows that depend on it under REVIEW
NO_WORDS = {'', 'none', 'unknown', 'n/a', '-'}
KNOW_FILE = re.compile(r'^KNOWLEDGE_([A-Z0-9]+)_V\d+\.tsv$')


def lab_root(start, depth=8):
    """the folder holding team/LAB3/METRICS_V1.tsv, at most `depth` levels up from `start`; never a tree walk. '' when none."""
    d = os.path.abspath(start)
    for _ in range(depth + 1):
        if os.path.isfile(os.path.join(d, 'team', 'LAB3', 'METRICS_V1.tsv')):
            return d
        d = os.path.dirname(d)
    return ''


def metric_codes(root):
    """the code column of team/LAB3/METRICS_V1.tsv (comment lines skipped)"""
    with open(os.path.join(root, 'team', 'LAB3', 'METRICS_V1.tsv'), newline='') as f:
        lines = [l.rstrip('\n').split('\t') for l in f if l.strip() and not l.startswith('#')]
    k = lines[0].index('code')
    return {l[k] for l in lines[1:] if len(l) > k}


def evidence_files(ref, root):
    """the files an evidence_ref names that exist: every word holding a '/', without a #anchor or :line, relative to root (or absolute, or ~)"""
    out = []
    for w in re.split(r'[\s;,]+', ref):
        w = re.sub(r'(#.*|:\d[\d-]*)$', '', w.strip('()[]"\''))
        if '/' not in w or w.startswith(('doi:', 'http')):
            continue
        p = os.path.expanduser(w)
        p = p if os.path.isabs(p) else os.path.join(root, p)
        if os.path.isfile(p):
            out.append(p)
    return out


def knowledge_problems(rec, kids, codes, root):
    """the one rule set of a KNOWLEDGE row, used by add_row (refuse) and loop_check (report). kids: the kids written before this row."""
    p = []
    blank = [k for k, v in rec.items() if not v.strip()]
    if blank:
        p.append(f'empty fields {blank}: write none, never leave a field blank')
        return p
    if rec['layer'] not in K_LAYERS:
        p.append(f'layer must be one of {K_LAYERS_ORDER}')
    if rec['evidence_kind'] not in K_EVIDENCE:
        p.append(f'evidence_kind must be one of {sorted(K_EVIDENCE)}')
    if rec['status'] not in K_STATUSES:
        p.append(f'status must be one of {sorted(K_STATUSES)}')
    if rec['evidence_ref'].strip().lower() in NO_WORDS:
        p.append('no evidence: evidence_ref names the receipt, card, paper (doi:) or note the claim comes from')
    for c in ('waves', 'tries'):
        if not (rec[c].isdigit() or rec[c] == 'none'):
            p.append(f'{c} is a whole number or none')
    if rec['status'] in ('SUPPORTED', 'REFUTED'):
        if rec['evidence_kind'] != 'OUR_GRADE':
            p.append('SUPPORTED or REFUTED only from our own grade receipts: evidence_kind OUR_GRADE')
        if not rec['waves'].isdigit():
            p.append('SUPPORTED or REFUTED needs the wave count of the grade (a whole number)')
        if not evidence_files(rec['evidence_ref'], root):
            p.append(f'SUPPORTED or REFUTED: no evidence file of {rec["evidence_ref"]!r} exists under {root}')
    if rec['evidence_kind'] == 'PAPER' and rec['status'] != 'HYPOTHESIS':
        p.append('a PAPER row is a HYPOTHESIS until our own grade decides it')
    if rec['metric_codes'] != 'none':
        bad = [c for c in rec['metric_codes'].split(',') if c.strip() not in codes]
        if bad:
            p.append(f'metric codes {bad} are not in team/LAB3/METRICS_V1.tsv')
    if rec['depends_on'] != 'none':
        bad = [d for d in rec['depends_on'].split(',') if d.strip() not in kids]
        if bad:
            p.append(f'depends_on {bad}: not a kid written before this row')
    if rec['supersedes'] != 'none' and rec['supersedes'] not in kids:
        p.append(f'supersedes {rec["supersedes"]!r}: not a kid written before this row (one kid)')
    return p


def knowledge_view(rows):
    """computed view, never an edit: (live rows, shown status per kid, review {kid: the dead or REVIEW kid it depends on}).
    A row is replaced by the latest row that supersedes it; a kid's status is the status of the last row of its chain;
    a live row that depends on a REFUTED or RETIRED kid, or on a kid shown REVIEW, shows REVIEW."""
    byid = {r['kid']: r for r in rows}
    later = {}
    for r in rows:
        if r['supersedes'] != 'none':
            later[r['supersedes']] = r['kid']

    def head(k):
        seen = set()
        while k in later and k not in seen:
            seen.add(k)
            k = later[k]
        return k
    live = [r for r in rows if r['kid'] not in later]
    dead = {k for k in byid if byid[head(k)]['status'] in DEAD}
    review = {}
    grew = True
    while grew:
        grew = False
        for r in live:
            if r['kid'] in review or r['status'] in DEAD or r['depends_on'] == 'none':
                continue
            for d in r['depends_on'].split(','):
                h = head(d.strip())
                if h in dead or h in review:
                    review[r['kid']] = d.strip()
                    grew = True
                    break
    shown = {k: 'REVIEW' if k in review else byid[head(k)]['status'] for k in byid}
    return live, shown, review
