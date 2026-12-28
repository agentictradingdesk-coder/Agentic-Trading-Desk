#!/usr/bin/env python3
"""render_settings_v1.py (hl_live_day_tool V1.0, QUANT 30 Oct 2026): writes the run settings of hl_live_day_v1 from the home's settings
(tree/team/RESEARCH/tools/hl_live_day/settings/hl_live_day_v1.json, whose machine paths are tokens) and this machine's values (environment
HLT_<KEY>, set by hl.sh from settings/SETTINGS_<machine>.env). Lists: ["@TEST_ROOTS@"] and ["@BLOCKED_ROOTS@"] take colon-separated
values. Refuses (exit 2) an empty value, a token left over, or an existing output file.
  python3 -B bin/render_settings_v1.py <home settings json> <out json>"""
import json, os, re, sys

SCALARS = ('HL_RAW', 'HL_COLS', 'LIVE_HL', 'HL_RUNS', 'LAB_DAYS', 'GATE')
LISTS = ('TEST_ROOTS', 'BLOCKED_ROOTS')


def render(text, env):
    for k in LISTS:
        tok = '["@%s@"]' % k
        if tok in text:
            v = [x for x in env.get('HLT_' + k, '').split(':') if x]
            if not v:
                raise ValueError('HLT_%s is empty' % k)
            text = text.replace(tok, json.dumps(v))
    for k in SCALARS:
        tok = '@%s@' % k
        if tok in text:
            v = env.get('HLT_' + k, '')
            if not v:
                raise ValueError('HLT_%s is empty' % k)
            text = text.replace(tok, json.dumps(v)[1:-1])
    left = sorted(set(re.findall(r'@[A-Z_]+@', text)))
    if left:
        raise ValueError('tokens left: %s' % ', '.join(left))
    json.loads(text)
    return text


def main(argv):
    if len(argv) != 2:
        print(__doc__); return 2
    src, out = argv
    if os.path.lexists(out):
        print('REFUSED: %s exists' % out); return 2
    try:
        t = render(open(src).read(), os.environ)
    except ValueError as e:
        print('REFUSED: %s' % e); return 2
    with open(out + '.part', 'x') as f:
        f.write(t)
    os.replace(out + '.part', out)
    print('SETTINGS %s' % out); return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
