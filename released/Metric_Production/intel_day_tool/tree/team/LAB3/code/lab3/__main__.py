"""python3 -m lab3 <find|card|rows|asof|at> ... (LAB2, 19 Oct 2026; READER_INTERFACE_V1 0331e0f0). A default answer is at most 600
characters; --tsv prints every row; --p adds the band p (asof, at). A refusal (law, old name, unknown name) prints one line and exits 2. Root: env LAB3_ROOT."""
import sys, argparse
from . import reader as RD, catalog as C

def main(argv=None):
    p = argparse.ArgumentParser(prog='python3 -m lab3')
    s = p.add_subparsers(dest='cmd', required=True)
    f = s.add_parser('find'); f.add_argument('words', nargs='+'); f.add_argument('--hidden', action='store_true')
    c = s.add_parser('card'); c.add_argument('name'); c.add_argument('--full', action='store_true')
    for k in ('rows', 'asof'):
        x = s.add_parser(k); x.add_argument('name'); x.add_argument('coins'); x.add_argument('day0'); x.add_argument('day1', nargs='?')
        x.add_argument('--tsv', action='store_true')
        if k == 'asof':
            x.add_argument('--step', default='minute', choices=('minute', 's30', 's5')); x.add_argument('--stats', action='store_true')
            x.add_argument('--p', action='store_true')
    a = s.add_parser('at'); a.add_argument('name'); a.add_argument('pairs', nargs='+', help='COIN UTC [COIN UTC ...]'); a.add_argument('--p', action='store_true')
    o = p.parse_args(argv)
    try:
        rd = RD.Reader()
        if o.cmd == 'find':
            out = rd.text_find(' '.join(o.words), o.hidden)
        elif o.cmd == 'card':
            out = rd.text_card(o.name, o.full)
        elif o.cmd == 'rows':
            out = (rd.tsv_rows if o.tsv else rd.text_rows)(o.name, o.coins, o.day0, o.day1)
        elif o.cmd == 'asof':
            out = (rd.tsv_asof if o.tsv else rd.text_asof)(o.name, o.coins, o.day0, o.day1, o.step, p=o.p)
        else:
            if len(o.pairs) % 2:
                print('REFUSED: at needs COIN UTC pairs'); return 2
            out = rd.text_at(o.name, list(zip(o.pairs[0::2], o.pairs[1::2])), p=o.p)
    except (RD.Refused, C.Unknown) as e:
        print(str(e)); return 2
    print(out)
    return 0

if __name__ == '__main__':
    sys.exit(main())
