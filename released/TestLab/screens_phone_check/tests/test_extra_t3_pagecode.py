"""T3 extra tests (tester2, 2026-12-10): the tool's own functions called in node on made-up pages, with no browser, no port.

The keeper draws a new sample of planted faults at every change of the tests, so this file covers the operators of the whole
code at once, not the last sample only. It loads a copy of src/screens_phone_check.mjs with its last line (the run) taken
off, calls its functions on stand-in page elements whose boxes are exact numbers, and compares each answer with the one the
contract gives: ASK.md Output and Design 1a to 1e, decisions.toml, rulings 2 and 13. A browser cannot give a 30.0 % overlap
or a box that just touches an edge exactly; a stand-in element can.
Not tested here, as no source decides it: the 0.95 in sameLabelTwice (one label drawn twice).
"""
import json
import subprocess

import pytest

from test_screens_phone_check import NODE, TOOL

EXPORTS = ("measurePage,readOptions,Refused,isError,errorText,tabFile,openTarget,navigateOnce,trackRequests,waitForMain,"
           "compareRows,checkOut,summary")

HARNESS = r"""
import fs from "node:fs";
import * as T from "./tool.mjs";
const [, , OUTFILE, DESK] = process.argv;

class FakeSVG {}
globalThis.SVGElement = FakeSVG;
const SVG_TAGS = new Set(["svg", "text", "tspan", "g", "desc"]);

function box(l, t, w, h) { return { left: l, top: t, width: w, height: h, right: l + w, bottom: t + h }; }

function el(tag, o = {}, kids = []) {
  const svg = SVG_TAGS.has(tag);
  const e = Object.create(svg ? FakeSVG.prototype : Object.prototype);
  e.tagName = svg ? tag : tag.toUpperCase();
  e.nodeType = 1;
  e.id = o.id || "";
  e.style = o.style || {};
  e.parentElement = null;
  e.children = kids;
  for (const k of kids) k.parentElement = e;
  const texts = [];
  if (o.text !== undefined) texts.push({ nodeType: 3, textContent: o.text });
  if (o.comment !== undefined) texts.push({ nodeType: 8, textContent: o.comment });
  e.childNodes = [...texts, ...kids];
  Object.defineProperty(e, "textContent", { get: () => (o.text || "") + kids.map((k) => k.textContent).join("") });
  const r = o.rect || box(0, 0, 100, 20);
  e.getBoundingClientRect = () => r;
  e.offsetHeight = o.offsetHeight === undefined ? r.height : o.offsetHeight;
  e.scrollWidth = o.scrollWidth === undefined ? r.width : o.scrollWidth;
  e.clientWidth = o.clientWidth === undefined ? r.width : o.clientWidth;
  e.getScreenCTM = () => o.ctm || { a: 1, b: 0 };
  e.getAttribute = (n) => (n === "class" ? o.cls || null : null);
  e.closest = (n) => { let x = e; while (x && x.tagName !== n) x = x.parentElement; return x; };
  return e;
}

globalThis.getComputedStyle = (e) => {
  if (!e) throw new Error("style of nothing");
  const s = { display: "block", visibility: "visible", opacity: "1", transform: "none", fontSize: "16px",
    overflowX: "visible", overflowY: "visible", ...e.style };
  s.overflow = s.overflowX === s.overflowY ? s.overflowX : `${s.overflowX} ${s.overflowY}`;
  return s;
};

function under(e) { return e.children.flatMap((k) => [k, ...under(k)]); }

// one page 1000 px wide: a filled #main, then the elements given; returns the tool's rows
function measure(kids, o = {}) {
  const main = o.main === undefined ? [el("div", { id: "main" }, [el("i")])] : o.main;
  const body = el("body", {}, [...main, ...kids]);
  const doc = el("html", { scrollWidth: o.scrollWidth || 1000 }, [body]);
  const all = under(doc);
  globalThis.document = {
    documentElement: doc, body,
    getElementById: (id) => all.find((e) => e.id === id) || null,
    querySelectorAll: (q) => (q === "table" ? all.filter((e) => e.tagName === "TABLE")
      : all.filter((e) => e.tagName === "text" && e.closest("svg"))),
  };
  body.querySelectorAll = () => under(body);
  return T.measurePage(1000);
}

const six = (o = {}, style = {}) => el("p", { text: "word", ...o, style: { fontSize: "6px", ...style } });
const kinds = (rows) => rows.map((r) => r[0]);
const at = (rect) => kinds(measure([six({ rect })]));
const clip = (style, rect) => kinds(measure([el("div", { style, rect: box(0, 0, 100, 100) }, [six({ rect })])]));
const HID = { overflowX: "hidden", overflowY: "hidden" };
const label = (text, l, t, w = 100, h = 10, style = {}) => el("text", { text, rect: box(l, t, w, h), style });
const chart = (labels) => el("svg", { rect: box(0, 0, 900, 900) }, labels);
const ov = (...labels) => measure([chart(labels)]).map((r) => [r[0], r[2]]);
const table = (o, outer = {}, rect = box(0, 0, 100, 20)) => measure([el("section", { style: outer }, [
  el("div", { clientWidth: 100 }, [el("table", { rect, ...o })])])]).map((r) => [r[0], r[2]]);

function fakeCdp(answer = () => ({})) {
  const fns = new Set();
  const sent = [];
  return { sent, fns, on: (f) => { fns.add(f); return () => fns.delete(f); },
    emit: (m) => { for (const f of fns) f(m); },
    send: async (method, params, sid) => { sent.push([method, params, sid]); return answer(method, params); } };
}

async function ticks() { for (let i = 0; i < 5; i++) await new Promise((r) => setImmediate(r)); }

function options(args) {
  try {
    const r = T.readOptions(args);
    return [r.waitS, r.tabs.length, r.sizes.map((s) => [s.width, s.height])];
  } catch (e) {
    return e instanceof T.Refused ? "refused" : `crash ${e.message}`;
  }
}
const B = ["--base", "http://127.0.0.1:1"];
const O = ["--out", `${DESK}/new`];

// the wait for #main on a made-up clock; returns the whole seconds it took
async function waitSeconds({ filledAt = Infinity, openUntil = 0 }) {
  const real = { st: globalThis.setTimeout, now: Date.now };
  let clock = 1_000_000;
  const t0 = clock;
  const open = new Set(openUntil > 0 ? ["r1"] : []);
  const cdp = fakeCdp((method, params) => {
    const s = (clock - t0) / 1000;
    if (s > 300) throw new Error("waits without end");
    return { result: params.returnByValue ? { value: s >= filledAt } : {} };
  });
  Date.now = () => clock;
  globalThis.setTimeout = (fn, ms) => {
    clock += ms;
    if ((clock - t0) / 1000 >= openUntil) open.clear();
    queueMicrotask(fn);
    return 0;
  };
  try {
    await T.waitForMain(cdp, "s", open);
  } finally {
    Date.now = real.now;
    globalThis.setTimeout = real.st;
  }
  return Math.round((clock - t0) / 1000);
}

async function mobile(width) {
  const cdp = fakeCdp((m) => (m === "Target.createTarget" ? { targetId: "t" } : { sessionId: "s" }));
  await T.openTarget(cdp, { width, height: 800 });
  const get = (name) => cdp.sent.find((x) => x[0] === name)[1];
  return [get("Emulation.setDeviceMetricsOverride").mobile, get("Emulation.setTouchEmulationEnabled").enabled,
    get("Target.attachToTarget").flatten];
}

const S = {
  // ----- visible text under 9 px
  text_plain: () => measure([six()]),
  text_width_zero: () => at(box(10, 0, 0, 20)),
  text_height_zero: () => at(box(0, 0, 100, 0)),
  text_ends_at_left_edge: () => at(box(-10, 0, 10, 20)),
  text_one_px_in_left: () => at(box(-9, 0, 10, 20)),
  text_starts_at_right_edge: () => at(box(1000, 0, 10, 20)),
  text_one_px_in_right: () => at(box(999, 0, 10, 20)),
  text_display_none: () => kinds(measure([six({}, { display: "none" })])),
  text_hidden: () => kinds(measure([six({}, { visibility: "hidden" })])),
  text_collapse: () => kinds(measure([six({}, { visibility: "collapse" })])),
  text_parent_clear: () => kinds(measure([el("div", { style: { opacity: "0" } }, [six()])])),
  clip_inside: () => clip(HID, box(10, 10, 20, 20)),
  clip_right_of: () => clip(HID, box(150, 10, 20, 20)),
  clip_touching_right: () => clip(HID, box(100, 10, 20, 20)),
  clip_below: () => clip(HID, box(10, 150, 20, 20)),
  clip_touching_below: () => clip(HID, box(10, 100, 20, 20)),
  clip_only_up_down: () => clip({ overflowY: "clip" }, box(10, 150, 20, 20)),
  clip_only_sideways: () => clip({ overflowX: "clip" }, box(150, 10, 20, 20)),
  clip_none: () => clip({}, box(150, 150, 20, 20)),
  svg_outside: () => kinds(measure([el("svg", { rect: box(0, 0, 100, 100), style: HID },
    [el("text", { text: "a", rect: box(10, 300, 20, 20), style: { fontSize: "6px" } })])])),
  svg_group_no_clip: () => kinds(measure([el("svg", { rect: box(0, 0, 100, 100), style: HID },
    [el("g", { rect: box(0, 0, 1, 1), style: HID },
      [el("text", { text: "a", rect: box(50, 50, 20, 20), style: { fontSize: "6px" } })])])])),
  own_text_only: () => kinds(measure([el("div", { style: { fontSize: "6px" } }, [el("p", { text: "big" })])])),
  own_text_blank: () => kinds(measure([six({ text: "   " })])),
  own_text_comment: () => kinds(measure([six({ text: undefined, comment: "note" })])),
  script_text: () => kinds(measure([el("script", { text: "x", style: { fontSize: "6px" } })])),
  svg_desc_text: () => kinds(measure([chart([el("desc", { text: "x", style: { fontSize: "6px" } })])])),
  nine_px: () => kinds(measure([six({}, { fontSize: "9px" })])),
  under_nine_px: () => measure([six({}, { fontSize: "8.99px" })]).map((r) => r[2]),
  drawn_low_not_transformed: () => kinds(measure([el("p", { text: "a", rect: box(0, 0, 100, 10), offsetHeight: 20 })])),
  drawn_half_by_parent: () => measure([el("div", { style: { transform: "matrix(1)" } },
    [el("p", { text: "a", rect: box(0, 0, 100, 10), offsetHeight: 20 })])]).map((r) => r[2]),
  svg_half_scale: () => measure([chart([el("text", { text: "a", ctm: { a: 0.5, b: 0 } })])]).map((r) => r[2]),
  // ----- element path
  path_short: () => measure([six({ cls: "x y" })]).map((r) => r[1]),
  path_four_levels: () => measure([el("section", {}, [el("article", {}, [el("ul", {}, [el("li"),
    el("li", {}, [six()])])])])]).map((r) => r[1]),
  path_id: () => measure([el("section", { id: "q" }, [six()])]).map((r) => r[1]),
  // ----- tables
  table_one_over: () => table({ scrollWidth: 101 }),
  table_two_over: () => table({ scrollWidth: 102 }),
  table_auto: () => table({ scrollWidth: 500 }, { overflowX: "auto", overflowY: "auto" }),
  table_scroll: () => table({ scrollWidth: 500 }, { overflowX: "scroll", overflowY: "scroll" }),
  table_hidden: () => table({ scrollWidth: 500 }, { overflowX: "hidden", overflowY: "hidden" }),
  table_not_drawn: () => table({ scrollWidth: 500 }, {}, box(0, 0, 0, 20)),
  // ----- chart labels
  labels_side_by_side: () => ov(label("a", 0, 0), label("b", 200, 0)),
  labels_above_below: () => ov(label("a", 0, 0), label("b", 0, 200)),
  labels_corner: () => ov(label("a", 300, 300), label("b", 0, 0)),
  labels_thirty: () => ov(label("a", 0, 0), label("b", 70, 0)),
  labels_thirty_one: () => ov(label("a", 0, 0), label("b", 69, 0)),
  labels_two_words_one_place: () => ov(label("a", 0, 0), label("b", 0, 0)),
  labels_same_word_half_over: () => ov(label("a", 0, 0), label("a", 50, 0)),
  labels_small_in_big: () => ov(label("a", 0, 0), label("b", 10, 0, 20, 10)),
  labels_one_pair_of_three: () => ov(label("a", 0, 0), label("b", 400, 0), label("c", 40, 0)),
  labels_one_hidden: () => ov(label("a", 0, 0), label("b", 0, 0, 100, 10, { opacity: "0" })),
  labels_one_blank: () => ov(label("a", 0, 0), label(" ", 0, 0)),
  labels_two_charts: () => kinds(measure([chart([label("a", 0, 0)]), chart([label("b", 0, 0)])])),
  // ----- the page
  page_one_over: () => measure([], { scrollWidth: 1001 }).map((r) => r.slice(0, 1)),
  page_two_over: () => measure([], { scrollWidth: 1002 }),
  page_main_empty: () => measure([], { main: [el("div", { id: "main" })] }).map((r) => r[0]),
  page_no_main: () => measure([], { main: [] }).map((r) => r[0]),
  // ----- arguments
  args_defaults: () => options([...B, ...O]),
  args_wait_zero: () => options([...B, ...O, "--wait-s", "0"]),
  args_wait_below: () => options([...B, ...O, "--wait-s", "-1"]),
  args_wait_word: () => options([...B, ...O, "--wait-s", "abc"]),
  args_unknown: () => options([...B, ...O, "--foo", "x"]),
  args_no_value: () => options([...B, ...O, "--sizes"]),
  args_no_out: () => options(B),
  args_no_base: () => options(O),
  args_bad_size: () => options([...B, ...O, "--sizes", "wide"]),
  args_no_tab: () => options([...B, ...O, "--tabs", " , "]),
  args_out_is_file: () => { fs.writeFileSync(`${DESK}/f.txt`, "x"); return options([...B, "--out", `${DESK}/f.txt`]); },
  args_out_is_empty: () => { fs.mkdirSync(`${DESK}/e`); return options([...B, "--out", `${DESK}/e`])[0]; },
  args_out_is_full: () => { fs.mkdirSync(`${DESK}/g`); fs.writeFileSync(`${DESK}/g/a`, "x"); return options([...B, "--out", `${DESK}/g`]); },
  // ----- page errors
  error_thrown: () => { const m = { method: "Runtime.exceptionThrown", params: { exceptionDetails: { text: "Uncaught",
    exception: { description: "Error: boom\n at x" } } } }; return [T.isError(m), T.errorText(m)]; },
  error_thrown_bare: () => T.errorText({ method: "Runtime.exceptionThrown", params: { exceptionDetails: { text: "Uncaught" } } }),
  error_console: () => { const m = { method: "Runtime.consoleAPICalled", params: { type: "error", args: [{ type: "string",
    value: "bad" }, { type: "object", description: "Error: x" }, { type: "undefined" }] } }; return [T.isError(m), T.errorText(m)]; },
  error_not_log: () => T.isError({ method: "Runtime.consoleAPICalled", params: { type: "log" } }),
  error_not_other: () => T.isError({ method: "Page.frameNavigated", params: { type: "error" } }),
  // ----- files and rows
  file_names: () => [T.tabFile("/live/", { name: "1x2" }), T.tabFile("/", { name: "1x2" })],
  last_line_fail: () => T.summary({ tabs: ["/a/", "/b/"], sizes: [{}] }, [["/b/"], ["/b/"]]),
  last_line_pass: () => T.summary({ tabs: ["/a/", "/b/"], sizes: [{}] }, []),
  rows_order: () => [[["a", "2"], ["a", "1"], ["b", "0"]].sort(T.compareRows), T.compareRows(["a"], ["a"]),
    T.compareRows(["a", "1"], ["a", "2"]), T.compareRows(["b"], ["a"])],
  // ----- the browser's side
  mobile_767: () => mobile(767),
  mobile_768: () => mobile(768),
  load_event: async () => {
    const cdp = fakeCdp();
    let state = "waits";
    T.navigateOnce(cdp, "s", "u").then((v) => { state = `done ${v}`; });
    const seen = [];
    await ticks(); seen.push(state);
    cdp.emit({ sessionId: "other", method: "Page.loadEventFired" }); await ticks(); seen.push(state);
    cdp.emit({ sessionId: "s", method: "Page.frameNavigated" }); await ticks(); seen.push(state);
    cdp.emit({ sessionId: "s", method: "Page.loadEventFired" }); await ticks(); seen.push(state);
    return seen;
  },
  open_requests: () => {
    const cdp = fakeCdp();
    const { open } = T.trackRequests(cdp, "s");
    const sent = (sid, id, type) => cdp.emit({ sessionId: sid, method: "Network.requestWillBeSent", params: { requestId: id, type } });
    const ended = (method, id) => cdp.emit({ sessionId: "s", method, params: { requestId: id, type: "Fetch" } });
    const seen = [];
    sent("s", "1", "Fetch"); sent("s", "2", "XHR"); sent("s", "3", "EventSource"); sent("other", "4", "Fetch");
    seen.push([...open]);
    ended("Network.responseReceived", "1"); seen.push([...open]);
    ended("Network.loadingFinished", "1"); seen.push([...open]);
    ended("Network.loadingFailed", "2"); seen.push([...open]);
    ended("Network.dataReceived", "5"); seen.push([...open]);
    return seen;
  },
  wait_filled: () => waitSeconds({ filledAt: 0 }),
  wait_never: () => waitSeconds({}),
  wait_never_open: () => waitSeconds({ openUntil: 1000 }),
  wait_open_until_30: () => waitSeconds({ openUntil: 30 }),
  wait_filled_at_28_open: async () => { const s = await waitSeconds({ filledAt: 28, openUntil: 1000 }); return s > 28 && s < 35; },
  wait_filled_at_28_closed: () => waitSeconds({ filledAt: 28 }),
};

const got = {};
for (const [name, fn] of Object.entries(S)) {
  try { got[name] = await fn(); } catch (e) { got[name] = `crash: ${e.message}`; }
}
fs.writeFileSync(OUTFILE, JSON.stringify(got));
process.exit(0);
"""

SMALL = ["TEXT_TOO_SMALL"]
WANT = {
    "text_plain": [["TEXT_TOO_SMALL", "body > p", "6.00 px"]],
    "text_width_zero": [], "text_height_zero": [], "text_ends_at_left_edge": [], "text_one_px_in_left": SMALL,
    "text_starts_at_right_edge": [], "text_one_px_in_right": SMALL, "text_display_none": [], "text_hidden": [],
    "text_collapse": [], "text_parent_clear": [],
    "clip_inside": SMALL, "clip_right_of": [], "clip_touching_right": [], "clip_below": [], "clip_touching_below": [],
    "clip_only_up_down": [], "clip_only_sideways": [], "clip_none": SMALL, "svg_outside": [], "svg_group_no_clip": SMALL,
    "own_text_only": [], "own_text_blank": [], "own_text_comment": [], "script_text": [], "svg_desc_text": [],
    "nine_px": [], "under_nine_px": ["8.99 px"], "drawn_low_not_transformed": [], "drawn_half_by_parent": ["8.00 px"],
    "svg_half_scale": ["8.00 px"],
    "path_short": ["body > p.x"], "path_four_levels": ["article > ul > li:nth-of-type(2) > p"], "path_id": ["section#q > p"],
    "table_one_over": [], "table_two_over": [["TABLE_NO_SLIDE", "102 px in 100 px"]], "table_auto": [], "table_scroll": [],
    "table_hidden": [["TABLE_NO_SLIDE", "500 px in 100 px"]], "table_not_drawn": [],
    "labels_side_by_side": [], "labels_above_below": [], "labels_corner": [], "labels_thirty": [],
    "labels_thirty_one": [["OVERLAP", "31.0 %"]], "labels_two_words_one_place": [["OVERLAP", "100.0 %"]],
    "labels_same_word_half_over": [["OVERLAP", "50.0 %"]], "labels_small_in_big": [["OVERLAP", "100.0 %"]],
    "labels_one_pair_of_three": [["OVERLAP", "60.0 %"]], "labels_one_hidden": [], "labels_one_blank": [],
    "labels_two_charts": [],
    "page_one_over": [], "page_two_over": [["WIDER_THAN_SCREEN", "page", "1002 px"]], "page_main_empty": ["EMPTY"],
    "page_no_main": ["EMPTY"],
    "args_defaults": [8, 9, [[375, 812], [1600, 1000]]], "args_wait_zero": [0, 9, [[375, 812], [1600, 1000]]],
    "args_wait_below": "refused", "args_wait_word": "refused", "args_unknown": "refused", "args_no_value": "refused",
    "args_no_out": "refused", "args_no_base": "refused", "args_bad_size": "refused", "args_no_tab": "refused",
    "args_out_is_file": "refused", "args_out_is_empty": 8, "args_out_is_full": "refused",
    "error_thrown": [True, "Uncaught Error: boom"], "error_thrown_bare": "Uncaught",
    "error_console": [True, "bad Error: x undefined"], "error_not_log": False, "error_not_other": False,
    "file_names": ["live_1x2.png", "root_1x2.png"],
    "last_line_fail": "FAIL: 2 faults on /b/", "last_line_pass": "PASS: 2 tabs x 1 sizes, 0 faults",
    "rows_order": [[["a", "1"], ["a", "2"], ["b", "0"]], 0, -1, 1],
    "mobile_767": [True, True, True], "mobile_768": [False, False, True],
    "load_event": ["waits", "waits", "waits", "done "],
    "open_requests": [["1", "2"], ["1", "2"], ["2"], [], []],
    "wait_filled": 0, "wait_never": 20, "wait_never_open": 60, "wait_open_until_30": 30, "wait_filled_at_28_open": True,
    "wait_filled_at_28_closed": 20,
}


@pytest.fixture(scope="module")
def answers(tmp_path_factory):
    """Every case run once in one node process; {case: the tool's answer}."""
    work = tmp_path_factory.mktemp("pagecode")
    code = TOOL.read_text(encoding="utf-8")
    run_line = "process.exitCode = await main();"
    assert code.count(run_line) == 1, "the tool's run line has moved"
    (work / "tool.mjs").write_text(code.replace(run_line, "export { " + EXPORTS + " };"), encoding="utf-8")
    (work / "harness.mjs").write_text(HARNESS, encoding="utf-8")
    out = work / "answers.json"
    p = subprocess.run([NODE, str(work / "harness.mjs"), str(out), str(work)], capture_output=True, text=True, timeout=60)
    assert out.exists(), p.stderr[-2000:]
    return json.loads(out.read_text(encoding="utf-8"))


@pytest.mark.parametrize("case", sorted(WANT))
def test_extra_function_answer(answers, case):
    """The contract's answer for one made-up page, argument list or browser message (see the case in HARNESS)."""
    assert answers[case] == WANT[case]


def test_extra_first_line_names_the_run(tmp_path, monkeypatch):
    """The first stdout line records base, sizes, tabs and wait_s (answers.toml receipt_fields); no browser is started."""
    monkeypatch.setenv("SCREENS_PHONE_CHECK_CHROME", str(tmp_path / "no_browser_here"))
    args = ["--base", "http://127.0.0.1:1", "--out", str(tmp_path / "out"), "--sizes", "375x812", "--tabs", "/a/,/b/",
            "--wait-s", "3"]
    p = subprocess.run([NODE, str(TOOL), *args], capture_output=True, text=True, timeout=60)
    first = p.stdout.splitlines()[0]
    assert first == "screens_phone_check: base http://127.0.0.1:1, sizes 375x812, tabs /a/,/b/, wait_s 3"


def test_extra_every_case_has_its_answer(answers):
    """No case runs without an expected answer."""
    assert set(answers) == set(WANT)
