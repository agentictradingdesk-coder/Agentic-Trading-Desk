"""code/g5_retired/file_go_v5.py (Daily_Build / daily_chain V1.0, LAYERS 31 Oct 2026): the Seller fallback, RETIRED (the owner 31 Oct 01:0x Berlin,
asked by LAYERS: "Retire it"). file_build_day_v4 (this home's exact copy) hands a day the recorder has not sealed by D+1 06:00Z to the module
it is given as --g5 (the dev chain gives file_go_v5, which files the old Seller build from the dev tree). This home gives this module: it
files nothing, says so once a day on the board (a mark file in the go's marks folder), and the day waits for the recorder's 24 sealed hours;
the next tick decides again. Its names are the ones file_build_day_v4 reads (TGO, TPL, TPIN, THT, THPIN; seller(a, why))."""
import datetime as dt, os

TGO = TPL = THT = 'RETIRED'
TPIN = THPIN = 'RETIRED'


def seller(a, why):
    D = a.day
    msg = ('FEED LATE %s: %s; the Seller fallback is retired (the owner 31 Oct): nothing filed, the day waits for the recorder\'s 24 sealed '
           'hours (the next tick decides again); FOR LAYERS: look by hand' % (D, why))
    print(msg)
    if getattr(a, 'dry', False):
        return 0
    mark = os.path.join(a.marks, 'SELLER_RETIRED_%s.txt' % D)
    try:
        os.makedirs(a.marks, exist_ok=True)
        with open(mark, 'x') as f:
            f.write(msg + '\n')
    except FileExistsError:
        return 0
    with open(a.hb, 'a') as f:
        f.write(('%s LAYERS DAILY CHAIN (release): %s' % (dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'), msg))[:570] + '\n')
    return 0
