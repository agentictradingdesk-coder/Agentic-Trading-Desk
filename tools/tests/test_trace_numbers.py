#!/usr/bin/env python3
"""Planted tests for tools/trace_numbers.py, runnable on their own (python3 tools/tests/test_trace_numbers.py) and from
tools/tests/run_tests.py. Each test builds a tiny table whose answer is known, plants one fault, and says whether the
tracer named it. Standard library only, like the tracer: copy both files and the README to reuse it elsewhere.
why: book Part 5 (Part 5, chapters 2 and 4)
"""
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = os.path.join(os.path.dirname(HERE), "trace_numbers.py")
sys.path.insert(0, os.path.dirname(HERE))
import trace_numbers as tn  # noqa: E402

DICT = ("table\tcolumn\tkind\tname\tunit\twords\n"
        "day_*.csv\tcoin\tkey\tCoin\t\tcoin\n"
        "day_*.csv\tday\tkey\tDay\tdate\tday\n"
        "day_*.csv\tclose\tvalue\tClose\tprice\tclose,closed\n"
        "day_*.csv\tchange_pct\tvalue\tChange\tpct\tchange,rose,fell\n"
        "day_*.csv\trange_pct\tvalue\tRange\tpct\trange\n"
        "day_*.csv\thours\tvalue\tHours recorded\tcount\thours\n"
        "day_*.csv\tnote\ttext\tNote\t\tnote\n"
        "snap.csv\tcoin\tkey\tCoin\t\tcoin\n"
        "snap.csv\tprice\tvalue\tPrice\tprice\tprice\n"
        "snap.csv\tprice_known_at\ttime\tPrice known at\ttime\tprice\n")
DAY = ("day,coin,close,change_pct,range_pct,hours,note\n"
       "2026-05-13,BTC,490.4472,-0.2670,5.4548,24,\n"
       "2026-05-13,ETH,403.9881,3.3720,5.9637,24,\n"
       "2026-05-14,BTC,489.6637,0.6078,4.7746,24,\n"
       "2026-05-14,ETH,426.0350,5.4012,8.0576,23,\n"
       "2026-05-14,SOL,105.7300,,5.5016,24,\n")
SNAP = "coin,price,price_known_at\nBTC,899.8693,2026-12-03T13:59:58Z\n"
results = []


def record(name, ok, detail=""):
    results.append(ok)
    print(("PASS  " if ok else "FAIL  ") + name + (f"  ({detail})" if detail and not ok else ""))


def row(cells, period="2026-05-14", head=("Close", "Change (%)", "Range (%)", "Hours recorded")):
    hs = "".join(f"<th>{h}</th>" for h in head)
    return (f'<html><body data-now="2026-12-03T14:00:00Z"><h1>Day {period}</h1><table><caption>Each coin on {period}</caption>'
            f"<thead><tr><th>Coin</th>{hs}</tr></thead><tbody>{cells}</tbody></table></body></html>")


def span(src, shown, extra=""):
    return f'<span class="num" data-src="{src}"{extra}>{shown}</span>'


def main():
    tmp = tempfile.mkdtemp(prefix="trace_numbers_")
    dpath = os.path.join(tmp, "DICT.tsv")
    open(dpath, "w").write(DICT)
    open(os.path.join(tmp, "day_2026-05.csv"), "w").write(DAY)
    open(os.path.join(tmp, "snap.csv"), "w").write(SNAP)
    d = tn.read_dictionary(dpath)
    T = [tmp]

    def page(html):
        return tn.trace_page(html, T, d)

    def ans(text):
        return tn.trace_answer(text, T, d)

    clean = row("<tr><th>BTC</th><td>" + span("day_2026-05.csv|BTC 2026-05-14|close", "489.66") + "</td><td>"
                + span("day_2026-05.csv|BTC 2026-05-14|change_pct", "0.61") + "</td><td>"
                + span("day_2026-05.csv|BTC 2026-05-14|range_pct", "4.77") + "</td><td>"
                + span("day_2026-05.csv|BTC 2026-05-14|hours", "24") + "</td></tr>")
    r = page(clean)
    record("TN1 a clean page: every number traced, value, binding and support [trace_numbers R1]",
           len(r) == 4 and all(x["verdict"] == "TRACED" for x in r), str(r))
    plants = {
        "no such row": (row("<tr><th>BTC</th><td>" + span("day_2026-05.csv|ALL 2026-05-14|close", "489.66") + "</td></tr>"), "support: day_2026-05.csv has no row"),
        "no such column": (row("<tr><th>BTC</th><td>" + span("day_2026-05.csv|BTC 2026-05-14|avg_change", "0.42") + "</td></tr>"), "has no column avg_change"),
        "no such table": (row("<tr><th>BTC</th><td>" + span("day_2026-04.csv|BTC 2026-05-14|close", "489.66") + "</td></tr>"), "support: no table"),
        "an empty cell": (row("<tr><th>SOL</th><td></td><td>" + span("day_2026-05.csv|SOL 2026-05-14|change_pct", "0.00") + "</td></tr>"), "is empty"),
    }
    caught = {k: any(w in x["why"] for x in page(h)) for k, (h, w) in plants.items()}
    record("TN2 a cited table, row or column that does not exist, or an empty cell, fails as support and says which [trace_numbers R2]",
           all(caught.values()), str(caught))
    r1 = page(row("<tr><th>BTC</th><td>" + span("day_2026-05.csv|BTC 2026-05-14|close", "489.67") + "</td></tr>"))
    r2 = page(row("<tr><th>BTC</th><td>" + span("day_2026-05.csv|BTC 2026-05-14|close", "489.7") + "</td></tr>"))
    r3 = page(row("<tr><th>BTC</th><td></td><td>" + span("day_2026-05.csv|BTC 2026-05-14|change_pct", "0.0061") + "</td></tr>"))
    r4 = page(row("<tr><th>BTC</th><td>" + span("day_2026-05.csv|BTC 2026-05-14|close", "1,489.66") + "</td></tr>"))
    record("TN3 the value is compared at the shown rounding (489.66 and 489.7 pass for 489.6637, 489.67 fails); a percent shown as a fraction is named as a unit slip [trace_numbers R3]",
           r1[0]["verdict"] == "FAIL" and "value" in r1[0]["why"] and r2[0]["verdict"] == "TRACED"
           and r3[0]["verdict"] == "FAIL" and "percent shown as a fraction" in r3[0]["why"] and r4[0]["verdict"] == "FAIL", str(r1 + r3))
    wrong_coin = page(row("<tr><th>BTC</th><td>" + span("day_2026-05.csv|ETH 2026-05-14|close", "426.04") + "</td></tr>"))
    wrong_day = page(row("<tr><th>BTC</th><td>" + span("day_2026-05.csv|BTC 2026-05-13|close", "490.45") + "</td></tr>"))
    a_coin = ans("On 2026-05-14 BTC closed at 426.04 [day_2026-05.csv | ETH 2026-05-14 | close].")
    a_day = ans("On 2026-05-14 ETH rose 3.37% [day_2026-05.csv | ETH 2026-05-13 | change_pct].")
    record("TN4 the right number bound to the wrong row (another coin) or the wrong day fails as binding, on a page and in an answer [trace_numbers R4]",
           "binding" in wrong_coin[0]["why"] and "BTC" in wrong_coin[0]["why"] and "binding" in wrong_day[0]["why"]
           and "binding" in a_coin[0]["why"] and "binding" in a_day[0]["why"], str(wrong_coin + wrong_day + a_coin + a_day))
    wrong_col = page(row("<tr><th>BTC</th><td>" + span("day_2026-05.csv|BTC 2026-05-14|range_pct", "4.77") + "</td></tr>"))
    no_unit = page(row("<tr><th>BTC</th><td></td><td>" + span("day_2026-05.csv|BTC 2026-05-14|change_pct", "0.61") + "</td></tr>",
                       head=("Close", "Change", "Range", "Hours recorded")))
    a_unit = ans("On 2026-05-14 BTC rose 0.61 [day_2026-05.csv | BTC 2026-05-14 | change_pct].")
    a_ok = ans("On 2026-05-14 BTC rose 0.61% [day_2026-05.csv | BTC 2026-05-14 | change_pct] and closed at 489.66 [day_2026-05.csv | BTC 2026-05-14 | close].")
    record("TN5 a number under another column's header, or a percent with no unit beside it or in its header, fails as binding; the same numbers with their words and unit pass [trace_numbers R5]",
           "column" in wrong_col[0]["why"] and "unit" in no_unit[0]["why"] and "unit" in a_unit[0]["why"]
           and all(x["verdict"] == "TRACED" for x in a_ok) and len(a_ok) == 2, str(wrong_col + no_unit + a_unit + a_ok))
    pct_close = page(row("<tr><th>BTC</th><td>" + span("day_2026-05.csv|BTC 2026-05-14|close", "489.66") + "</td></tr>",
                         head=("Close (%)", "Change (%)", "Range (%)", "Hours recorded")))
    usd_change = page(row("<tr><th>BTC</th><td></td><td>" + span("day_2026-05.csv|BTC 2026-05-14|change_pct", "0.61") + "</td></tr>",
                          head=("Close", "Change (usd)", "Range (%)", "Hours recorded")))
    a_pct_close = ans("On 2026-05-14 BTC closed at 489.66% [day_2026-05.csv | BTC 2026-05-14 | close].")
    usd_close = page(row("<tr><th>BTC</th><td>" + span("day_2026-05.csv|BTC 2026-05-14|close", "489.66") + "</td></tr>",
                         head=("Close (usd)", "Change (%)", "Range (%)", "Hours recorded")))
    record("TN10 a right value shown in a unit its cell does not have (a close under 'Close (%)', a percent under 'Change (usd)', a close written 489.66%) fails as binding, naming both units; a close under 'Close (usd)' passes [trace_numbers R5]",
           "shown as pct" in pct_close[0]["why"] and "price" in pct_close[0]["why"] and "shown as usd" in usd_change[0]["why"]
           and "shown as pct" in a_pct_close[0]["why"] and usd_close[0]["verdict"] == "TRACED", str(pct_close + usd_change + a_pct_close + usd_close))
    typed = page(row("<tr><th>BTC</th><td>" + span("day_2026-05.csv|BTC 2026-05-14|close", "489.66") + "</td></tr>").replace(
        "</caption>", " (fees: 0.04% a trade)</caption>"))
    a_untraced = ans("The average change of the coins was 0.42% on 2026-05-14.")
    dates = ans("On 14 May 2026 at 14:03:07Z, from day_2026-05.csv, ETH rose 5.40% [day_2026-05.csv | ETH 2026-05-14 | change_pct].")
    record("TN6 a number with no citation is UNTRACED, on a page and in an answer; dates, clock times and file names are not counted as numbers [trace_numbers R6]",
           any(x["shown"] == "0.04" and x["why"].startswith("untraced") for x in typed) and a_untraced[0]["why"].startswith("untraced")
           and len(dates) == 1 and dates[0]["verdict"] == "TRACED", str(typed + a_untraced + dates))
    live = ('<html><body data-now="2026-12-03T14:00:00Z"><table><thead><tr><th>Coin</th><th>Price</th></tr></thead><tbody><tr><th>BTC</th><td>'
            + span("snap.csv|BTC|price", "899.87") + ' <span class="age" data-src="snap.csv|BTC|price_known_at" data-kind="age">{age}</span> s old'
            '</td></tr></tbody></table></body></html>')
    good_age, bad_age = page(live.format(age="2")), page(live.format(age="40"))
    record("TN7 an age is checked against the page's time and the cited time, within one second [trace_numbers R7]",
           all(x["verdict"] == "TRACED" for x in good_age) and any("age shown is 40" in x["why"] for x in bad_age), str(good_age + bad_age))
    p_ok, p_bad = os.path.join(tmp, "ok.html"), os.path.join(tmp, "bad.html")
    open(p_ok, "w").write(clean)
    open(p_bad, "w").write(row("<tr><th>BTC</th><td>" + span("day_2026-05.csv|ETH 2026-05-14|close", "426.04") + "</td></tr>"))
    e_ok = subprocess.run([sys.executable, TOOL, "page", p_ok, "--tables", tmp, "--dictionary", dpath], capture_output=True, text=True)
    e_bad = subprocess.run([sys.executable, TOOL, "page", p_bad, "--tables", tmp, "--dictionary", dpath], capture_output=True, text=True)
    e_use = subprocess.run([sys.executable, TOOL, "page", p_ok], capture_output=True, text=True)
    record("TN8 the command exits 0 only when every number is traced, 1 when one is not, 2 on bad use, and prints the count [trace_numbers R8]",
           e_ok.returncode == 0 and "4 of 4 numbers traced" in e_ok.stdout and e_bad.returncode == 1 and e_use.returncode == 2, e_ok.stdout[-200:] + e_bad.stdout[-200:])
    y_page = page(row("<tr><th>BTC</th><td>" + span("day_2026-05.csv|BTC 2026-05-14|close", "490.45") + "</td></tr>"))
    y_ans = ans("On 2026-05-14 BTC closed at 490.45 [day_2026-05.csv | BTC 2026-05-14 | close].")
    no_hit = page(row("<tr><th>BTC</th><td>" + span("day_2026-05.csv|BTC 2026-05-14|close", "777.77") + "</td></tr>"))
    record("TN9 a wrong value that is another row's cell in the same column (yesterday's close) names that row, on a page and in an answer; a wrong value found nowhere names none [trace_numbers R9]",
           "BTC 2026-05-13" in y_page[0]["why"] and y_page[0]["why"].startswith("value") and "BTC 2026-05-13" in y_ans[0]["why"]
           and no_hit[0]["why"] == "value: shown 777.77, the cell holds 489.6637", str(y_page + y_ans + no_hit))
    # round 3 of the book's review (Part 5, chapters 2 and 4): three numbers the tracer passed or never saw
    fee_page = page(clean.replace("</table>", "</table><p>Fee: 50bp a trade</p>"))
    fee_ans, hash_ans = ans("The fee was 50bp."), ans("The copy 3a2a102c was tested.")
    record("TN11 a number with letters right after it (Fee: 50bp) is counted and UNTRACED, on a page and in an answer; a hash of letters and digits mixed is not a number [trace_numbers R6]",
           any(x["shown"] == "50" and x["why"].startswith("untraced") for x in fee_page) and len(fee_page) == 5
           and len(fee_ans) == 1 and fee_ans[0]["why"].startswith("untraced") and hash_ans == [], str(fee_page[4:] + fee_ans + hash_ans))
    cl = "<tr><th>BTC</th><td>" + span("day_2026-05.csv|BTC 2026-05-14|close", "489.66") + "</td></tr>"
    y25_page, y26_page = page(row(cl, period="14 May 2025")), page(row(cl, period="14 May 2026"))
    y25_ans = ans("On May 14, 2025 BTC closed at 489.66 [day_2026-05.csv | BTC 2026-05-14 | close].")
    y26_ans = ans("On May 14, 2026 BTC closed at 489.66 [day_2026-05.csv | BTC 2026-05-14 | close].")
    record("TN12 a cell of 2026-05-14 under a heading of 14 May 2025, or in a sentence that says May 14, 2025, fails as binding (the year counts); the same with 2026 passes [trace_numbers R4]",
           "binding" in y25_page[0]["why"] and "2026-05-14" in y25_page[0]["why"] and "binding" in y25_ans[0]["why"] and "2025-05-14" in y25_ans[0]["why"]
           and y26_page[0]["verdict"] == "TRACED" and y26_ans[0]["verdict"] == "TRACED", str(y25_page + y25_ans + y26_page + y26_ans))
    eur_page = page(row(cl, head=("Close (EUR)", "Change (%)", "Range (%)", "Hours recorded")))
    eur_sign = ans("On 2026-05-14 BTC closed at €489.66 [day_2026-05.csv | BTC 2026-05-14 | close].")
    eur_code = ans("On 2026-05-14 BTC closed at 489.66 EUR [day_2026-05.csv | BTC 2026-05-14 | close].")
    usd_sign = ans("On 2026-05-14 BTC closed at $489.66 [day_2026-05.csv | BTC 2026-05-14 | close].")
    record("TN13 a price shown in another currency (under 'Close (EUR)', written €489.66 or 489.66 EUR) fails as binding; $489.66 passes [trace_numbers R5]",
           "shown as eur" in eur_page[0]["why"] and "shown as eur" in eur_sign[0]["why"] and "shown as eur" in eur_code[0]["why"]
           and usd_sign[0]["verdict"] == "TRACED", str(eur_page + eur_sign + eur_code + usd_sign))
    print(f"\n{sum(results)}/{len(results)} as expected")
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
