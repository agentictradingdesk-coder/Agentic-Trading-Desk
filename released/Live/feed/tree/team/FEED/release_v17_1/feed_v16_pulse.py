"""feed_v16_pulse (team/FEED, TEST build of FEED_SCOPE_ARCH_V1_7 s5.4, 5.5; 26 Oct 2026).

THE 5 s PULSE. The recorders' full health line stays every 60 s (12 KB a line; the signed STREAM SILENT counts periods of it), but
HEALTH judges every 5 s (PROCESS DOWN AMBER 30 s, forceOrder 120 s, trades 10 s). Each recorder twin therefore also writes, every
PULSE_S seconds, one small file ROOT/health/PULSE_<process>.json by atomic rename: utc_ns, pid, epoch, and per stream the cumulative
frames received and rows written. It is overwritten in place (no history: the health lines and alert lines keep the history).
The same loop calls the RECV hook's tick (feed_v16_recvhook). Stdlib only."""
import json, os, time

PULSE_S = 5


def pulse_path(health_dir, process):
    return os.path.join(health_dir, 'PULSE_%s.json' % process)


def write_pulse(health_dir, process, pid, epoch, streams, now_ns=None):
    """streams: {stream: {'frames': cumulative int, 'rows': cumulative int}}. -> path."""
    p = pulse_path(health_dir, process); tmp = p + '.tmp'
    doc = {'utc_ns': int(now_ns if now_ns is not None else time.time_ns()), 'pid': pid, 'epoch': str(epoch),
           'streams': {s: {'frames': int(v.get('frames', 0)), 'rows': int(v.get('rows', 0))} for s, v in streams.items()}}
    with open(tmp, 'w') as f:
        json.dump(doc, f, sort_keys=True); f.flush(); os.fsync(f.fileno())
    os.replace(tmp, p)
    return p


def read_pulse(health_dir, process):
    try:
        with open(pulse_path(health_dir, process)) as f:
            d = json.load(f)
        int(d['utc_ns']); d['streams']
        return d
    except (OSError, ValueError, KeyError, TypeError):
        return None
