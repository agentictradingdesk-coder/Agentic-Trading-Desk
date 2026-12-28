"""livelayer_v1_roster_switch_v1.py (BUILD1, 22 Oct 2026; LAYERS 19:10:02Z: the layer 0 build moves A1's roster(D) from root_year52r (52 coins) to
root_year52b (rosters_y4, 86 coins) at a day boundary; the live A1 must move on the same day or the ties break).
SwitchRoster: A1's roster(D) read from the OLD folder for every day before from_day and from the NEW folder from that day on. Each day is
read once and cached (a1_v3.Roster), so no day ever mixes the two. The files read are named per folder in `seen` ('<old|new>:<file>'),
since both folders hold files of the same name (ROSTER_20261019.csv in both: 22 Oct reads the old, 23 Oct the new). `folder` describes the
switch for the seal settings. The engine and a1_v3 are untouched: the shadow sets engine.a1.roster to this after a start or a restore."""
import datetime, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import livelayer_v1_a1_v3 as A1B   # noqa: E402

US = 1_000_000


def day_start_us(day):
    return int(datetime.datetime.strptime(str(day), '%Y%m%d').replace(tzinfo=datetime.timezone.utc).timestamp()) * US


class SwitchRoster(object):
    coins_ref = None                                     # the seal reads this attribute (planted mode only)

    def __init__(self, old, new_folder, from_day):
        self.old = old if isinstance(old, A1B.Roster) else A1B.Roster(folder=old)
        self.new = A1B.Roster(folder=new_folder); self.from_day = str(from_day); self.from_d0 = day_start_us(from_day)
        self.folder = '%s until %s, then %s' % (self.old.folder, self.from_day, self.new.folder)

    def coins(self, d0_us):
        return (self.new if d0_us >= self.from_d0 else self.old).coins(d0_us)

    @property
    def seen(self):
        out = {'old:' + k: v for k, v in self.old.seen.items()}
        out.update({'new:' + k: v for k, v in self.new.seen.items()})
        return out

    def same(self, new_folder, from_day):
        return self.new.folder == new_folder and self.from_day == str(from_day)


def apply(engine, switch):
    """switch = {'from_day': 'YYYYMMDD', 'dir': new folder} or None: set engine.a1.roster to a SwitchRoster (kept as is when it is already
    this switch, e.g. after a WARM restore); -> a text for the status"""
    if not switch:
        return None
    r = engine.a1.roster
    if isinstance(r, SwitchRoster) and r.same(switch['dir'], switch['from_day']):
        return 'A1 ROSTER SWITCH kept: %s' % r.folder
    if not os.path.isdir(switch['dir']):
        raise ValueError('SETTINGS ERROR a1_roster_switch dir is not a folder: %s' % switch['dir'])
    engine.a1.roster = SwitchRoster(r.old if isinstance(r, SwitchRoster) else r, switch['dir'], switch['from_day'])
    return 'A1 ROSTER SWITCH set: %s' % engine.a1.roster.folder
