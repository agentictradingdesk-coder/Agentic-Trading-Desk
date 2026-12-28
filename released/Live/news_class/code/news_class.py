"""news_class.py (BUILD1, 23 Oct 2026; PAPER). TOOL 2, THE NEWS CLASSIFIER: ONE implementation for live and history (ARCH_NEWS_CLASS_V2
d3be7588ce35fae3, the design; the names and shapes of TEST1's INTERFACE_NEWS_CLASS_V1 9045de25; the tests tests/test_news_class_v1.py
a3f9144f, written before this code). Every rule word, number and site list is read from RULES_NEWS_V2.tsv (owner LIVE5) and the coin
phrases from COINS_NEWS_V1.tsv, both pinned by sha16 on every row; no rule lives in this file's text.
  classify(item, memory, roster, roster_sha) -> rows    one item (NEWS_ITEM_V1 dict) at its known_at; memory = the last 6 h of items
  run(items, settings, roster_for_day, tail=())          THE DRIVER: (known_at, item_id) order; tail items only warm the memory
  history_day(D, items_for_day, settings, roster_for_day, out_root) -> class.csv path (D-1's last 6 h as the tail)
  minute_values(rows, D, coins, settings, calendar_items, live) -> {code: {coin: [(value, reason)] x 1440}} (NEWS.COIN, NEWS_CODES_V1)
  budget(rows, now_us, settings), calendar_json(...), date_in_text(text), expiry_events(first, last), catalog_codes()
READINGS of this build (sent to LIVE5 with the draft rule file): a story = the items of the last 6 h about the same coin key whose title
word sets overlap (Jaccard >= story_overlap); the story row is written when the distinct sources reach 3; its level: security of our coin
within 60 min P1 R4, a POLITICAL or TRADFI shock within 60 min P1 R6b, POLITICAL or TRADFI within 60 min P2 R9, else P2 R8. A P1 rule
needs a fresh item (published within fresh_s before known_at), first_poll_after_start 0, and not a single-site GDELT row (trust C):
otherwise the next rules are tried (a guarded P1 falls to its P2 rule). A political-file GDELT row without a shock word stays at P3 or
below. 'phrase' quality counts as a strong name (as 'unique') for R1 to R8; 'generic' only for R10.
Times are integer microseconds UTC. Files whole (tmp, fsync, os.replace). No clock, no randomness, no network.
V1.2 (LIVE4 31 Oct 2026; ARCHITECTURE_TEMPLATE_V1): this file keeps ONLY the public names above (TEST1's
INTERFACE_NEWS_CLASS_V1, the tests, the live process); the code is in the layer modules nc_l0_base to nc_l4_store, moved verbatim
(ARCHITECTURE.md section 6). FAST and MUTANT are the same objects as in nc_l3_classify (the tests switch them here)."""
from nc_l0_base import (CLASS_COLUMNS, COINS_DEFAULT, DAY_US, INT_COLS, KIND_GROUP, KINDS, LABEL_KNOWN_AFTER_S, LIVE_FIELDS, MARKET, MIN_US,
                        NO_TITLE, RULES_DEFAULT, US, day_start, sha16_bytes, utc_day)
from nc_l1_settings import Settings, class_name, load_settings
from nc_l2_inputs import read_class_csv
from nc_l3_classify import FAST, MUTANT, Memory, classify, coins_of, kind_of, kind_of_item, run, stream_of, words_of
from nc_l3_values import catalog_codes, minute_values
from nc_l3_budget import budget
from nc_l3_calendar import calendar_json, date_in_text, expiry_events
from nc_l4_store import history_day, write_class_csv, write_manifest
from nc_l1_settings import default_settings as _default_settings     # V1.1 name: test_fast_path, test_adapter_a4, test_rules_review_c

__all__ = ['CLASS_COLUMNS', 'COINS_DEFAULT', 'DAY_US', 'FAST', 'INT_COLS', 'KINDS', 'KIND_GROUP', 'LABEL_KNOWN_AFTER_S', 'LIVE_FIELDS',
           'MARKET', 'MIN_US', 'MUTANT', 'Memory', 'NO_TITLE', 'RULES_DEFAULT', 'Settings', 'US', 'budget', 'calendar_json',
           'catalog_codes', 'class_name', 'classify', 'coins_of', 'date_in_text', 'day_start', 'expiry_events', 'history_day', 'kind_of',
           'kind_of_item', 'load_settings', 'minute_values', 'read_class_csv', 'run', 'sha16_bytes', 'stream_of', 'utc_day', 'words_of',
           'write_class_csv', 'write_manifest', '_default_settings']
