"""hl_l1_settings.py (Live/feed V1.6, LIVE4 31 Oct 2026; layer L1, FEED-HL): the one path the recorder's code makes itself, the keep-list
(KEEP_DEFAULT, the entry's --keep default). Everything else the recorder reads comes from its settings json, loaded by the signed
loader (M.load_settings: root, symbols, batch_s, batch_bytes, fsync_s; unknown keys refused), and its command line.
V1.6 (by design, DESIGN_feed_V1_6_hl.md D-HL3; LIVE4's ruling 31 Oct): the keep-list is read from where V1.5's entry read it, the
same file: tree/team/FEED/release_v17_1/settings/KEEP_ADD_V1.csv (bae76f23e31a7baf; FEED-A's release folders carry their own
copies). V1.5 named it beside the entry (release_v17_1/settings); the entry now lives in code/, so the path goes up to the home."""
import os

KEEP_DEFAULT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tree', 'team', 'FEED', 'release_v17_1',
                                            'settings', 'KEEP_ADD_V1.csv'))
