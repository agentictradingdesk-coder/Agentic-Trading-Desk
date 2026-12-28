#!/usr/bin/env python3
"""render_settings_v1.py (intel_day_tool V1.0, QUANT 30 Oct 2026): writes the run settings of intel_day_v3 from the home's settings
(tree/team/RESEARCH/tools/intel_dashboard/settings/intel_day_v3.json, whose machine paths are tokens @LAB_DAYS@, @INTEL_OUT@,
@NEWS_ROOT@, @LIVE_HL@) and this machine's values (environment INTEL_LAB_DAYS, INTEL_OUT, INTEL_NEWS_ROOT, INTEL_LIVE_HL, set by intel.sh
from settings/SETTINGS_<machine>.env). Refuses (exit 2) an empty value, a token left over, or an existing output file.
  python3 -B bin/render_settings_v1.py <home settings json> <out json>"""
import json, os, re, sys

TOKENS = {'@LAB_DAYS@': 'INTEL_LAB_DAYS', '@INTEL_OUT@': 'INTEL_OUT', '@NEWS_ROOT@': 'INTEL_NEWS_ROOT', '@LIVE_HL@': 'INTEL_LIVE_HL'}


def render(text, env):
    for tok, key in TOKENS.items():
        v = env.get(key, '')
        if tok in text and not v:
            raise ValueError('%s is empty (settings key for %s)' % (key, tok))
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
