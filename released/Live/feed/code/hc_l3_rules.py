"""hc_l3_rules.py (Live/feed V1.4, LIVE4 31 Oct 2026; layer L3, the health service): the process, disk and memory rows' levels.
feed_v16_health_proc's process_level, disk_level and mem_level moved verbatim (the levels named from L0). Pure."""
from hc_l0_base import AMBER, DISK_FLOORS_GB, GREEN, MEM_AMBER, MEM_RED, PROC_AMBER_S, PROC_LIMITS_S, PROC_RED_S, RED


def process_level(age_s, name=None):
    """age of the newest sign of life (5 s pulse or health row) -> level, by the process's own limits (PROC_LIMITS_S, else 30/90 s)."""
    if age_s is None: return RED
    amber_s, red_s = PROC_LIMITS_S.get(name, (PROC_AMBER_S, PROC_RED_S))
    return RED if age_s > red_s else AMBER if age_s > amber_s else GREEN


def disk_level(kind, free_gb):
    if free_gb is None: return AMBER
    amber, red = DISK_FLOORS_GB[kind]
    if free_gb < red: return RED
    if amber is not None and free_gb < amber: return AMBER
    return GREEN


def mem_level(rss_mb, ceiling_mb):
    if rss_mb is None or not ceiling_mb: return GREEN
    f = rss_mb / float(ceiling_mb)
    return RED if f > MEM_RED else AMBER if f > MEM_AMBER else GREEN
