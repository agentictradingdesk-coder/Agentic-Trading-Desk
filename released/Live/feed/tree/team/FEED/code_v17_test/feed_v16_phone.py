"""feed_v16_phone (team/FEED, TEST build of FEED_SCOPE_ARCH_V1_6 s5.5 and ruling F3, RULINGS_RECORD_FINAL_SET 115e07c5; 26 Oct 2026).

F3: the owner's phone gets ONLY (a) an alert that has been RED for 5 minutes in a row, (b) a process down (PROCESS DOWN at RED, sent at
once), and (c) one daily summary. Each episode is sent once; when a sent episode ends, one 'cleared' line follows (same episode, so the
owner is never left with a stale RED). Everything else stays on the LIVE4 board (the alert lines).
Messages go to PHONE_OUTBOX.tsv (utc, kind, text). How the outbox reaches the phone is the owner's setup (installs are the owner's); this
module never sends anything itself. Stdlib only."""
import os, time
import feed_v16_health as H

RED_HOLD_S = 300


def _utc(s): return time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(s))


class PhoneGate(object):
    def __init__(self, out_dir):
        self.out = out_dir; self.red_since = {}; self.sent = set()

    def update(self, now_s, levels):
        """levels: {alert key tuple: level} for every tracked row (Health.trackers -> t.level). -> messages queued now."""
        msgs = []
        for key, lvl in sorted(levels.items()):
            name = '/'.join(key)
            if lvl == H.RED:
                since = self.red_since.setdefault(key, now_s)
                due = key[0] == 'PROCESS DOWN' or now_s - since >= RED_HOLD_S
                if due and key not in self.sent:
                    self.sent.add(key)
                    msgs.append(('RED', 'RED %s (since %s)' % (name, _utc(since))))
            else:
                self.red_since.pop(key, None)
                if key in self.sent:
                    self.sent.discard(key); msgs.append(('CLEARED', 'cleared %s (now %s)' % (name, H.NAMES[lvl])))
        self._write(now_s, msgs)
        return msgs

    def daily_summary(self, day, alerts_tsv):
        """one line for day D from the alert start/end lines: episodes per alert and the worst level reached."""
        worst = {}; starts = {}
        try:
            lines = open(alerts_tsv).read().split('\n')[1:]
        except OSError:
            lines = []
        for l in lines:
            f = l.split('\t')
            if len(f) != 5: continue
            _, key, before, after, kind = f
            if kind == 'START' and before == 'GREEN': starts[key] = starts.get(key, 0) + 1
            worst[key] = max(worst.get(key, 0), H.NAMES.index(after))
        reds = sorted(k for k, v in worst.items() if v == H.RED)
        text = 'FEED %s: %d alert episodes, %d reached RED%s' % (day, sum(starts.values()), len(reds), (': ' + ', '.join(reds)) if reds else '')
        return text

    def _write(self, now_s, msgs):
        if not msgs: return
        p = os.path.join(self.out, 'PHONE_OUTBOX.tsv'); new = not os.path.exists(p)
        with open(p, 'a') as f:
            if new: f.write('utc\tkind\ttext\n')
            for kind, text in msgs: f.write('%s\t%s\t%s\n' % (_utc(now_s), kind, text))

    def send_summary(self, now_s, day, alerts_tsv):
        m = [('SUMMARY', self.daily_summary(day, alerts_tsv))]; self._write(now_s, m); return m
