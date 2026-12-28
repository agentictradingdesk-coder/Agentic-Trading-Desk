#!/usr/bin/env node
// screens_phone_check V0.1 (builder8): does every tab of a local UI2 server show correctly on a phone and on a computer?
// Drives the headless Chromium already on this Mac over the DevTools protocol, with Node built-ins only (ARCHITECTURE.md).
// One command: node screens_phone_check.mjs --base http://127.0.0.1:PORT --out OUT_DIR, optional --sizes, --wait-s, --tabs.
// Writes OUT_DIR/faults.tsv (tab, size, fault, element, value), one TAB_WxH.png per tab and size, and ends with a PASS or FAIL line.
// Exit 0 PASS, 1 FAIL, 2 refused before anything is written, 3 the browser or a page failed (no PASS).
import { spawn } from "node:child_process";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";

const DEFAULT_CHROME = path.join(os.homedir(), "Library", "Caches", "ms-playwright", "chromium_headless_shell-1255",
  "chrome-headless-shell-mac-arm64", "chrome-headless-shell");
const DEFAULT_SIZES = "375x812,1600x1000";
const DEFAULT_TABS = "/project/,/dashboard/,/live/,/day/,/news/,/trading/,/calendar/,/livemetrics/,/crew/";
const DEFAULT_WAIT_S = 8;
const LOCAL_HOSTS = new Set(["127.0.0.1", "localhost"]);
const HEADER = ["tab", "size", "fault", "element", "value"];
const RUN_LIMIT_MS = 300_000;
const PAGE_LOAD_LIMIT_MS = 90_000;
const BROWSER_START_LIMIT_MS = 30_000;
const PHONE_BELOW_PX = 768;
const EMPTY_GRACE_MS = 20_000;
const DATA_WAIT_MS = 60_000;
const STREAM_TYPES = new Set(["EventSource", "WebSocket"]);
const SETTLE_MS = 2_000;
const POLL_MS = 250;
const RETRY_MS = 1_000;

class Refused extends Error {}

// ---------- L1 arguments ----------

function parseArgs(argv) {
  const opts = { sizes: DEFAULT_SIZES, tabs: DEFAULT_TABS, waitS: String(DEFAULT_WAIT_S) };
  const keys = { "--base": "base", "--out": "out", "--sizes": "sizes", "--tabs": "tabs", "--wait-s": "waitS" };
  for (let i = 0; i < argv.length; i += 2) {
    const key = keys[argv[i]];
    if (!key || i + 1 >= argv.length) throw new Refused(`REFUSED: unknown or empty argument ${argv[i]}`);
    opts[key] = argv[i + 1];
  }
  if (!opts.base || !opts.out) throw new Refused("REFUSED: --base and --out are required");
  return opts;
}

function checkBase(base) {
  let host = base;
  try {
    host = new URL(base).hostname;
  } catch {
    host = base;
  }
  if (!LOCAL_HOSTS.has(host)) throw new Refused(`REFUSED: checks local servers only (127.0.0.1 or localhost), not ${host}`);
}

function parseSizes(text) {
  return text.split(",").map((s) => s.trim()).filter(Boolean).map((s) => {
    const m = /^(\d+)x(\d+)$/.exec(s);
    if (!m) throw new Refused(`REFUSED: a size is WIDTHxHEIGHT in CSS px, not ${s}`);
    return { name: s, width: Number(m[1]), height: Number(m[2]) };
  });
}

function parseTabs(text) {
  const tabs = text.split(/[,\s]+/).filter(Boolean);
  if (tabs.length === 0) throw new Refused("REFUSED: --tabs names no page");
  return tabs;
}

function parseWait(text) {
  const w = Number(text);
  if (!Number.isFinite(w) || w < 0) throw new Refused(`REFUSED: --wait-s is a number of seconds, not ${text}`);
  return w;
}

function checkOut(out) {
  if (!fs.existsSync(out)) return;
  if (!fs.statSync(out).isDirectory() || fs.readdirSync(out).length > 0) {
    throw new Refused(`REFUSED: --out must be a new or empty folder, and ${out} holds files`);
  }
}

function readOptions(argv) {
  const opts = parseArgs(argv);
  checkBase(opts.base);
  const run = { base: opts.base, out: path.resolve(opts.out), sizes: parseSizes(opts.sizes), tabs: parseTabs(opts.tabs),
    waitS: parseWait(opts.waitS) };
  checkOut(run.out);
  return run;
}

// ---------- L2 browser ----------

class Cdp {
  constructor(ws) {
    this.ws = ws;
    this.lastId = 0;
    this.pending = new Map();
    this.listeners = new Set();
    ws.addEventListener("message", (ev) => this.onMessage(ev.data));
  }

  send(method, params = {}, sessionId = undefined) {
    const id = ++this.lastId;
    const msg = sessionId ? { id, method, params, sessionId } : { id, method, params };
    return new Promise((resolve, reject) => {
      this.pending.set(id, { resolve, reject, method });
      this.ws.send(JSON.stringify(msg));
    });
  }

  on(fn) {
    this.listeners.add(fn);
    return () => this.listeners.delete(fn);
  }

  onMessage(data) {
    const msg = JSON.parse(String(data));
    if (msg.id !== undefined) {
      const p = this.pending.get(msg.id);
      if (!p) return;
      this.pending.delete(msg.id);
      if (msg.error) p.reject(new Error(`${p.method}: ${msg.error.message}`));
      else p.resolve(msg.result);
      return;
    }
    for (const fn of this.listeners) fn(msg);
  }
}

function startChrome(profile) {
  const chrome = process.env.SCREENS_PHONE_CHECK_CHROME || DEFAULT_CHROME;
  const proc = spawn(chrome, ["--headless", "--remote-debugging-port=0", `--user-data-dir=${profile}`, "--no-first-run",
    "--no-default-browser-check", "--hide-scrollbars", "--mute-audio", "about:blank"], { stdio: ["ignore", "ignore", "pipe"] });
  const ready = new Promise((resolve, reject) => {
    let seen = "";
    const timer = setTimeout(() => reject(new Error("the browser did not start in time")), BROWSER_START_LIMIT_MS);
    proc.on("error", (err) => { clearTimeout(timer); reject(new Error(`the browser cannot start: ${err.message}`)); });
    proc.on("exit", (code) => { clearTimeout(timer); reject(new Error(`the browser stopped at start, code ${code}`)); });
    proc.stderr.on("data", (chunk) => {
      seen += String(chunk);
      const m = /DevTools listening on (ws:\/\/\S+)/.exec(seen);
      if (m) { clearTimeout(timer); resolve(m[1]); }
    });
  });
  return { proc, ready };
}

// the one browser and temp profile this run made itself (ruling 19): nothing else is ever stopped or removed
const own = { proc: undefined, profile: undefined };

// no await in here, so it also works in an exit handler; a second call does nothing
function stopBrowser() {
  if (!own.profile) return;
  if (own.proc) own.proc.kill("SIGKILL");
  fs.rmSync(own.profile, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 });
  own.proc = undefined;
  own.profile = undefined;
}

// for the ways out that skip checkAll's finally: a failed clean-up is said, and the exit code stays what it was
function stopBrowserAtExit() {
  try {
    stopBrowser();
  } catch (err) {
    console.error(`WARNING: the browser's temp folder ${own.profile} is not removed: ${err.message}`);
  }
}

// "exit" covers process.exit (the run limit), an unexpected error and a normal end; a signal ends Node without "exit"
function stopBrowserOnEveryWayOut() {
  process.on("exit", stopBrowserAtExit);
  for (const signal of ["SIGINT", "SIGTERM", "SIGHUP"]) {
    process.once(signal, () => {
      // pragma: no cover start: it ends by the signal itself, and Node writes no coverage then
      stopBrowserAtExit();
      process.kill(process.pid, signal);
      // pragma: no cover end
    });
  }
}

function connect(url) {
  return new Promise((resolve, reject) => {
    const ws = new WebSocket(url);
    ws.addEventListener("open", () => resolve(new Cdp(ws)));
    ws.addEventListener("error", () => reject(new Error("cannot reach the browser over the DevTools protocol")));
  });
}

function sleep(ms) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

function withLimit(promise, ms, what) {
  let timer;
  const limit = new Promise((_, reject) => { timer = setTimeout(() => reject(new Error(what)), ms); });
  return Promise.race([promise, limit]).finally(() => clearTimeout(timer));
}

function errorText(msg) {
  if (msg.method === "Runtime.exceptionThrown") {
    const d = msg.params.exceptionDetails;
    const first = ((d.exception && d.exception.description) || "").split("\n")[0];
    return [d.text, first].filter(Boolean).join(" ");
  }
  return msg.params.args.map((a) => (a.value !== undefined ? String(a.value) : a.description || a.type)).join(" ");
}

function isError(msg) {
  if (msg.method === "Runtime.exceptionThrown") return true;
  return msg.method === "Runtime.consoleAPICalled" && msg.params.type === "error";
}

// ---------- L3 measure: runs inside the page, one call per tab and size ----------

// pragma: no cover start: runs in the browser page, sent as text
function measurePage(width) {
  const rows = [];
  const doc = document.documentElement;
  const pageWidth = Math.max(width, doc.scrollWidth);
  const skip = new Set(["SCRIPT", "STYLE", "NOSCRIPT", "TEMPLATE", "TITLE", "HEAD"]);

  function cssPath(el) {
    const parts = [];
    for (let e = el; e && e.nodeType === 1 && parts.length < 4; e = e.parentElement) {
      const tag = e.tagName.toLowerCase();
      if (e.id) { parts.unshift(`${tag}#${e.id}`); break; }
      let part = tag;
      const cls = (e.getAttribute("class") || "").trim().split(/\s+/)[0];
      if (cls) part += `.${cls}`;
      const parent = e.parentElement;
      if (parent) {
        const same = Array.from(parent.children).filter((c) => c.tagName === e.tagName);
        if (same.length > 1) part += `:nth-of-type(${same.indexOf(e) + 1})`;
      }
      parts.unshift(part);
      if (tag === "body") break;
    }
    return parts.join(" > ");
  }

  function visible(el) {
    const r = el.getBoundingClientRect();
    if (r.width <= 0 || r.height <= 0 || r.right <= 0 || r.left >= pageWidth) return false;
    const cs = getComputedStyle(el);
    if (cs.display === "none" || cs.visibility === "hidden" || cs.visibility === "collapse") return false;
    for (let e = el; e; e = e.parentElement) if (parseFloat(getComputedStyle(e).opacity) === 0) return false;
    return !clippedAway(el, r);
  }

  // drawn = some of the box shows inside every clipping box above it (overflow not visible, an inner svg's viewport)
  function clippedAway(el, r) {
    for (let e = el.parentElement; e && e !== document.body && e !== doc; e = e.parentElement) {
      const cs = getComputedStyle(e);
      if (cs.overflowX === "visible" && cs.overflowY === "visible" && cs.overflow === "visible") continue;
      if (e instanceof SVGElement && e.tagName.toLowerCase() !== "svg") continue;
      const c = e.getBoundingClientRect();
      const w = Math.min(r.right, c.right) - Math.max(r.left, c.left);
      const h = Math.min(r.bottom, c.bottom) - Math.max(r.top, c.top);
      if (w <= 0 || h <= 0) return true;
    }
    return false;
  }

  function ownText(el) {
    return Array.from(el.childNodes).some((n) => n.nodeType === 3 && n.textContent.trim() !== "");
  }

  function transformed(el) {
    for (let e = el; e; e = e.parentElement) if (getComputedStyle(e).transform !== "none") return true;
    return false;
  }

  function drawnFontPx(el) {
    const fontPx = parseFloat(getComputedStyle(el).fontSize);
    if (el instanceof SVGElement) {
      const m = el.getScreenCTM();
      return m ? fontPx * Math.hypot(m.a, m.b) : fontPx;
    }
    if (!transformed(el) || !el.offsetHeight) return fontPx;
    return fontPx * el.getBoundingClientRect().height / el.offsetHeight;
  }

  function textTooSmall() {
    for (const el of document.body.querySelectorAll("*")) {
      if (skip.has(el.tagName.toUpperCase())) continue;
      if (el instanceof SVGElement && !["text", "tspan"].includes(el.tagName.toLowerCase())) continue;
      if (!ownText(el) || !visible(el)) continue;
      const px = Math.round(drawnFontPx(el) * 100) / 100;
      if (px < 9) rows.push(["TEXT_TOO_SMALL", cssPath(el), `${px.toFixed(2)} px`]);
    }
  }

  function slidesSideways(table) {
    for (let e = table.parentElement; e && e !== doc; e = e.parentElement) {
      const ox = getComputedStyle(e).overflowX;
      if (ox === "auto" || ox === "scroll") return true;
    }
    return false;
  }

  function tableNoSlide() {
    for (const t of document.querySelectorAll("table")) {
      const box = t.parentElement;
      if (!box || t.getBoundingClientRect().width <= 0) continue;
      if (t.scrollWidth > box.clientWidth + 1 && !slidesSideways(t)) {
        rows.push(["TABLE_NO_SLIDE", cssPath(t), `${t.scrollWidth} px in ${box.clientWidth} px`]);
      }
    }
  }

  function overlapShare(a, b) {
    const w = Math.min(a.right, b.right) - Math.max(a.left, b.left);
    const h = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top);
    const smaller = Math.min(a.width * a.height, b.width * b.height);
    if (w <= 0 || h <= 0 || smaller <= 0) return 0;
    return (w * h) / smaller;
  }

  // one label drawn twice in one place (a halo under its text) is one label, not two
  function sameLabelTwice(a, b, share) {
    return share >= 0.95 && a.el.textContent.trim() === b.el.textContent.trim();
  }

  function overlap() {
    const charts = new Map();
    for (const t of document.querySelectorAll("svg text")) {
      if (t.textContent.trim() === "" || !visible(t)) continue;
      const svg = t.closest("svg");
      if (!charts.has(svg)) charts.set(svg, []);
      charts.get(svg).push({ el: t, box: t.getBoundingClientRect() });
    }
    for (const labels of charts.values()) {
      for (let i = 0; i < labels.length; i++) {
        for (let j = i + 1; j < labels.length; j++) {
          const share = overlapShare(labels[i].box, labels[j].box);
          if (share > 0.3 && !sameLabelTwice(labels[i], labels[j], share)) {
            rows.push(["OVERLAP", `${cssPath(labels[i].el)} | ${cssPath(labels[j].el)}`, `${(share * 100).toFixed(1)} %`]);
          }
        }
      }
    }
  }

  if (doc.scrollWidth > width + 1) rows.push(["WIDER_THAN_SCREEN", "page", `${doc.scrollWidth} px`]);
  textTooSmall();
  tableNoSlide();
  overlap();
  const main = document.getElementById("main");
  if (!main || main.children.length === 0) rows.push(["EMPTY", "page", main ? "0 elements in #main" : "no #main"]);
  return rows;
}
// pragma: no cover end

// ---------- one tab at one size ----------

function tabFile(tab, size) {
  const name = tab.replace(/^\/+|\/+$/g, "").replace(/[^A-Za-z0-9.-]+/g, "-") || "root";
  return `${name}_${size.name}.png`;
}

async function openTarget(cdp, size) {
  const { targetId } = await cdp.send("Target.createTarget", { url: "about:blank" });
  const { sessionId } = await cdp.send("Target.attachToTarget", { targetId, flatten: true });
  const mobile = size.width < PHONE_BELOW_PX;
  await cdp.send("Page.enable", {}, sessionId);
  await cdp.send("Runtime.enable", {}, sessionId);
  await cdp.send("Network.enable", {}, sessionId);
  await cdp.send("Emulation.setDeviceMetricsOverride",
    { width: size.width, height: size.height, deviceScaleFactor: 1, mobile }, sessionId);
  await cdp.send("Emulation.setTouchEmulationEnabled", { enabled: mobile }, sessionId);
  return { targetId, sessionId };
}

// one navigation; returns the browser's error text, or "" once the load event fired
async function navigateOnce(cdp, sessionId, url) {
  let done;
  const loaded = new Promise((resolve) => { done = resolve; });
  const off = cdp.on((msg) => { if (msg.sessionId === sessionId && msg.method === "Page.loadEventFired") done(); });
  try {
    const nav = await cdp.send("Page.navigate", { url }, sessionId);
    if (nav.errorText) return nav.errorText;
    await withLimit(loaded, PAGE_LOAD_LIMIT_MS, `${url} did not finish loading`);
    return "";
  } finally {
    off();
  }
}

// a local server asked for nine pages at once can reset one connection (V2.118 /livemetrics/, 10 Dec): one more try,
// then a page that still does not load stops the run
async function loadPage(cdp, sessionId, url) {
  let err = await navigateOnce(cdp, sessionId, url);
  if (err) {
    await sleep(RETRY_MS);
    err = await navigateOnce(cdp, sessionId, url);
  }
  if (err) throw new Error(`${url} did not load: ${err}`);
}

// the page's requests still in flight (streams that never end are left out): a page waiting for its data is not EMPTY
function trackRequests(cdp, sessionId) {
  const open = new Set();
  const off = cdp.on((msg) => {
    if (msg.sessionId !== sessionId) return;
    if (msg.method === "Network.requestWillBeSent" && !STREAM_TYPES.has(msg.params.type)) open.add(msg.params.requestId);
    if (msg.method === "Network.loadingFinished" || msg.method === "Network.loadingFailed") open.delete(msg.params.requestId);
  });
  return { open, off };
}

// a page still drawing after wait_s (nine pages load at once from one server) gets a short grace before EMPTY is judged,
// longer while its data requests are still in flight (a slow server under load, T3 10 Dec: /calendar/ answered after 28 s);
// once #main has an element, one more settle so its charts finish drawing
async function waitForMain(cdp, sessionId, open) {
  const ask = "(() => { const m = document.getElementById('main'); return !m || m.children.length > 0; })()";
  const start = Date.now();
  let waited = false;
  while (Date.now() - start < EMPTY_GRACE_MS || (open.size > 0 && Date.now() - start < DATA_WAIT_MS)) {
    const res = await cdp.send("Runtime.evaluate", { expression: ask, returnByValue: true }, sessionId);
    if (res.result && res.result.value === true) {
      if (waited) await sleep(SETTLE_MS);
      return;
    }
    waited = true;
    await sleep(POLL_MS);
  }
}

async function checkTab(cdp, run, size, tab) {
  const { targetId, sessionId } = await openTarget(cdp, size);
  const errors = [];
  const off = cdp.on((msg) => { if (msg.sessionId === sessionId && isError(msg)) errors.push(errorText(msg)); });
  const requests = trackRequests(cdp, sessionId);
  try {
    await loadPage(cdp, sessionId, new URL(tab, run.base).href);
    await sleep(run.waitS * 1000);
    await waitForMain(cdp, sessionId, requests.open);
    const res = await cdp.send("Runtime.evaluate",
      { expression: `(${measurePage.toString()})(${size.width})`, returnByValue: true }, sessionId);
    if (res.exceptionDetails) throw new Error(`measuring ${tab} failed: ${res.exceptionDetails.text}`);
    const shot = await cdp.send("Page.captureScreenshot", { format: "png" }, sessionId);
    const found = res.result.value.concat(errors.map((e) => ["JS_ERROR", "page", e]));
    return { rows: found.map((r) => [tab, size.name, ...r]), png: Buffer.from(shot.data, "base64"), file: tabFile(tab, size) };
  } finally {
    off();
    requests.off();
    await cdp.send("Target.closeTarget", { targetId }).catch(() => undefined);
  }
}

// ---------- L4 writer ----------

function cell(text) {
  return String(text).replace(/[\t\r\n]+/g, " ").replace(/"/g, "'").trim();
}

function compareRows(a, b) {
  for (let i = 0; i < a.length; i++) {
    if (a[i] < b[i]) return -1;
    if (a[i] > b[i]) return 1;
  }
  return 0;
}

function writeOutput(out, results) {
  const rows = results.flatMap((r) => r.rows).map((r) => r.map(cell)).sort(compareRows);
  fs.mkdirSync(out, { recursive: true });
  for (const r of results) fs.writeFileSync(path.join(out, r.file), r.png);
  const lines = [HEADER, ...rows].map((r) => r.join("\t"));
  fs.writeFileSync(path.join(out, "faults.tsv"), `${lines.join("\n")}\n`);
  return rows;
}

// ---------- L5 entry ----------

async function checkAll(run) {
  stopBrowserOnEveryWayOut();
  try {
    own.profile = fs.mkdtempSync(path.join(os.tmpdir(), "screens_phone_check_"));
    const chrome = startChrome(own.profile);
    own.proc = chrome.proc;
    const cdp = await connect(await chrome.ready);
    const results = [];
    for (const size of run.sizes) {
      results.push(...await Promise.all(run.tabs.map((tab) => checkTab(cdp, run, size, tab))));
    }
    await cdp.send("Browser.close").catch(() => undefined);
    return results;
  } finally {
    stopBrowser();
  }
}

function summary(run, rows) {
  if (rows.length === 0) return `PASS: ${run.tabs.length} tabs x ${run.sizes.length} sizes, 0 faults`;
  const tabs = run.tabs.filter((t) => rows.some((r) => r[0] === t));
  return `FAIL: ${rows.length} faults on ${tabs.join(" ")}`;
}

// 300 s; a test may only shorten it, with SCREENS_PHONE_CHECK_LIMIT_S
function runLimitMs() {
  const ms = Number(process.env.SCREENS_PHONE_CHECK_LIMIT_S) * 1000;
  return ms > 0 ? Math.min(ms, RUN_LIMIT_MS) : RUN_LIMIT_MS;
}

async function main() {
  let run;
  try {
    run = readOptions(process.argv.slice(2));
  } catch (err) {
    if (!(err instanceof Refused)) throw err;
    console.log(err.message);
    return 2;
  }
  console.log(`screens_phone_check: base ${run.base}, sizes ${run.sizes.map((s) => s.name).join(",")}, `
    + `tabs ${run.tabs.join(",")}, wait_s ${run.waitS}`);
  const limitMs = runLimitMs();
  const limit = setTimeout(() => {
    console.log(`ERROR: the run passed its limit of ${limitMs / 1000} s, no PASS`);
    process.exit(3);
  }, limitMs);
  limit.unref();
  try {
    const rows = writeOutput(run.out, await checkAll(run));
    console.log(summary(run, rows));
    return rows.length === 0 ? 0 : 1;
  } catch (err) {
    console.log(`ERROR: ${err.message}, no PASS`);
    return 3;
  }
}

process.exitCode = await main();
