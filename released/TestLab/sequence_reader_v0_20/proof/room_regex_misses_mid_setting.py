"""Proof: test_known_same_as_v0_19_on_30_days masks the level-made room words only when they come first after 'setting:'.

The failing cell (keeper's outside T3 run, .keeper/t3_outside.json, day1 ETH 2025-11-14 18:37, TEXT row 5) differs only in
'room up 0.5 / down 0.4 costs (location only)' (v0_20) against '... down 0.6 ...' (v0_19). The test's own comment calls
these words "the level-made words of a leg line", and the ask changes the levels (REGFIX_C11_V0_1), so the room must
change. But RX_SETTING is 'setting: room up [^;]*?\\(location only\\)': when another setting item ('book thin ...;')
comes first, it matches nothing, and the level-made room is compared exact. No code can keep v0_19's room while using
the new levels the ask demands.
"""
import re

RX_SETTING = re.compile(r"setting: room up [^;]*?\(location only\)")   # copied from the locked test, line 40

V20 = ("setting: book thin 10 of 14 min (moves run bigger); room up 0.5 / down 0.4 costs (location only).")
V19 = ("setting: book thin 10 of 14 min (moves run bigger); room up 0.5 / down 0.6 costs (location only).")
FIRST = "setting: room up 0.5 / down 0.4 costs (location only)."


def masked(s):
    """the test's untouched() step for text cells"""
    return RX_SETTING.sub("setting: <room>", s)


def main():
    print("room first after 'setting:' is masked:", masked(FIRST))
    print("room after another item, v0_20:", masked(V20))
    print("room after another item, v0_19:", masked(V19))
    print("still different after the mask:", masked(V20) != masked(V19))
    print("WHY: the regex needs 'setting: room up' side by side; with 'book thin ...;' before it, the level-made room "
          "words stay in the exact compare, so a correct v0_20 (new levels, new room) fails. Fix: mask 'room up ... "
          "(location only)' wherever it sits, e.g. r'room up [^;]*?\\(location only\\)'.")


if __name__ == "__main__":
    main()
