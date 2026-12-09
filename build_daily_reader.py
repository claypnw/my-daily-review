#!/usr/bin/env python3
"""Build the standing reader page for My Daily Review (Clay's order,
2026-12-09 — the prop-page shape): the page stands as code and reads
its data file when it opens, so a night's work changes the data file
only.

The page is the settled newspaper form — the form reference the
nightly job names (~/workspace/daily-review-staging-2026-10-23/
index.html, approved 2026-10-23; its CSS stands below as FORM_CSS,
byte for byte) — plus the per-story listen rule and the story
player's two CSS sets, which it takes from add_skip_player.py so the
player's look is written in one place only. The player bar itself
(the approved seven-button set, hidden at rest, pinned top right
while listening) stands in the page as standing markup; its script
starts only after the day's stories stand rendered, with the day's
tracks from the data file.

The reader fetches daily-review-current.json when it opens — the
standing copy of the day's data file, written by build_daily_data.py
— and lays the stories down in file order, 50 at a time on their
own: the first 50 at once, then the next 50 automatically, no button
and no scroll trigger. The page never sorts. A failed data read
shows one line in place of the records, in the settled words:
"The ledger can't be reached just now — a flash flood blocks the
road ahead. Try again in a little while."

Usage:
  python3 build_daily_reader.py --out <page.html>

Ends with one line: VERDICT: PASS (exit 0) or VERDICT: FAIL (exit 1).
"""
# ITIL standard pass, 2026-12-09: ERR, VERIFY, INPUT, COUNTS
#
# Step table (step-weighing): "load the player constants" needs
# add_skip_player.py standing in its home; "write the page" needs
# the constants; "verify" needs the write. A step that does not need
# a failed step's output still runs; a step that does need it is
# skipped, not run, and the run's record names what ran and what was
# skipped.

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
try:
    import add_skip_player as asp  # the player's standing constants
except ImportError:  # running outside its home folder (the gate's
    # build folder): load the player constants from their home
    sys.path.insert(0, str(Path.home() / "workspace" / "daily-news"))
    import add_skip_player as asp  # noqa: E402


# --- ITIL standard routines, added 2026-12-09 ---
import os as _itil_os  # noqa: E402
import hashlib as _itil_hashlib  # noqa: E402


def _itil_report_error(_exc, _step="main run"):
    """Shared error routine: record the error and its cause through
    shared_error."""
    try:
        sys.path.insert(0, _itil_os.path.expanduser("~/workspace/batch"))
        from shared_error import report_error as _shared_report
        return _shared_report(
            program=_itil_os.path.basename(__file__), step=_step,
            error=_exc, kind="unforeseen")
    except Exception:
        print(f"ERROR: {_exc!r} (shared error record could not be "
              f"written)", file=sys.stderr)
        raise


def _itil_require_input(_path):
    """Input check: the file must stand before it is read."""
    _p = Path(_path)
    assert str(_path), "input path is empty"
    if not _p.exists():
        raise FileNotFoundError(f"required input does not stand: {_p}")
    return _p


def _itil_verify_readback(_path, _expected=None):
    """Verify: read the finished piece back (read_bytes + sha256) and
    compare; print the verdict word."""
    _data = Path(_path).read_bytes()
    _digest = _itil_hashlib.sha256(_data).hexdigest()
    if _expected is not None:
        _ok = _itil_hashlib.sha256(_expected).hexdigest() == _digest
    else:
        _ok = len(_data) > 0 and bool(_digest)
    print("VERDICT: PASS" if _ok else "VERDICT: FAIL")
    return _ok


# The form reference's CSS, byte for byte (the settled newspaper
# form, approved 2026-10-23), with the per-story listen rule the
# nightly job names appended in the style block below.
FORM_CSS = r"""
  * { box-sizing: border-box; }
  body { margin:0; background:#f3efe4; color:#111; font-family: Georgia, 'Times New Roman', Times, serif; font-size:17px; line-height:1.5; }
  .paper { max-width:1380px; margin:0 auto; background:#fffdf5; padding:28px 38px 40px; box-shadow:0 0 0 1px #d8d2c0, 0 4px 24px rgba(0,0,0,.08); }
  /* Masthead */
  .masthead { text-align:center; padding:10px 0 0; }
  .masthead .kicker { font-family: Arial, Helvetica, sans-serif; font-size:11px; letter-spacing:.28em; text-transform:uppercase; color:#444; margin:0 0 8px; }
  .nameplate { font-size:64px; line-height:1.02; font-weight:700; letter-spacing:.01em; margin:0; font-family: Georgia, 'Times New Roman', serif; }
  .mast-meta { display:flex; justify-content:space-between; gap:16px; border-top:1px solid #111; border-bottom:4px double #111; padding:7px 2px 8px; margin-top:14px; font-family: Arial, Helvetica, sans-serif; font-size:12.5px; color:#222; }
  .dateline { font-size:16px; color:#333; text-align:center; margin:16px auto 0; max-width:980px; }
  .doors { text-align:center; font-family: Arial, Helvetica, sans-serif; font-size:13px; letter-spacing:.06em; margin:10px 0 0; color:#444; }
  .doors a { color:#111; text-decoration:none; font-weight:700; }
  .doors a:hover { text-decoration:underline; }
  .doors .sep { margin:0 10px; color:#999; }
  .summary { border-top:2px solid #111; border-bottom:1px solid #111; padding:12px 4px; margin:18px 0 6px; font-size:17px; text-align:center; }
  .summary strong-label { }
  /* Sections */
  section { margin-top:26px; }
  .section-head { border-top:3px solid #111; border-bottom:1px solid #999; padding:8px 0 7px; margin-bottom:14px; display:flex; align-items:baseline; justify-content:space-between; gap:18px; }
  h2 { font-size:30px; line-height:1.15; margin:0; font-weight:700; letter-spacing:.01em; }
  .subnote { font-family: Arial, Helvetica, sans-serif; font-size:12.5px; color:#555; margin:0; white-space:nowrap; }
  .subhead-wrap { border-top:1px solid #111; margin:18px 0 10px; padding-top:8px; }
  h3.subhead { font-size:22px; margin:0 0 2px; }
  /* Columns */
  .cols { column-count:3; column-gap:34px; column-rule:1px solid #d9d3bf; }
  article { break-inside:avoid; padding:0 0 14px; margin:0 0 14px; border-bottom:1px solid #cfc9b4; }
  article h3 { font-size:21px; line-height:1.25; margin:0 0 6px; font-weight:700; }
  article h3 a { color:#111; text-decoration:none; }
  article h3 a:hover { text-decoration:underline; }
  .byline { font-family: Arial, Helvetica, sans-serif; font-size:12.5px; letter-spacing:.04em; text-transform:uppercase; color:#555; margin:0 0 8px; border-bottom:1px dotted #bbb; padding-bottom:6px; }
  article p { margin:6px 0; }
  article ul { margin:6px 0 0 18px; padding:0; }
  article li { margin:5px 0; }
  .nonews { font-style:italic; color:#333; margin:4px 0 10px; break-inside:avoid; }
  .about-head { font-size:20px; border-top:3px solid #111; padding-top:10px; margin-top:30px; }
  .about { border:1px solid #999; background:#f7f3e6; padding:12px 16px; font-size:15.5px; line-height:1.55; }
  @media (max-width: 1050px) { .cols { column-count:2; } .nameplate { font-size:52px; } }
  @media (max-width: 680px) { .cols { column-count:1; } .paper { padding:20px 18px 30px; } .nameplate { font-size:40px; } .mast-meta { flex-direction:column; text-align:center; gap:2px; } .section-head { flex-direction:column; gap:2px; } .subnote { white-space:normal; } }
"""

LISTEN_CSS = ("  .story-listen { font-family: Arial, Helvetica, "
              "sans-serif; font-size: 13px; font-weight: 700; "
              "white-space: nowrap; margin-left: 10px; }\n")

READER_JS = r"""
<script>
var DATA_URL = 'https://raw.githubusercontent.com/claypnw/my-daily-review/data/daily-review-current.json?t=' + Date.now();
var PAGE_SIZE = 50;
var FLOOD_LINE = "The ledger can't be reached just now — a flash flood blocks the road ahead. Try again in a little while.";

function esc(s) {
  return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
    return {'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c];
  });
}

function articleHtml(s) {
  var h = '<article><h3>';
  if (s.num) h += '<span class="wp-storynum">' + s.num + '.</span> ';
  h += '<a href="' + esc(s.url) + '" target="_blank" rel="noopener">' + esc(s.headline) + '</a>';
  if (s.listen) h += ' <a class="story-listen" href="' + esc(s.listen) + '">▶ Listen</a>';
  h += '</h3>\n<p class="byline">' + esc(s.source) + ' — ' + esc(s.date) + '</p>\n<ul>';
  (s.bullets || []).forEach(function (b) { h += '<li>' + esc(b) + '</li>'; });
  return h + '</ul></article>';
}

function buildOps(data) {
  var ops = [];
  function furniture(html) { ops.push({record: false, html: html}); }
  function record(html) { ops.push({record: true, html: html}); }
  (data.sections || []).forEach(function (sec) {
    furniture('<section><div class="section-head"><h2>' + esc(sec.name) +
      '</h2><p class="subnote">' + esc(sec.note) + '</p></div>');
    if (sec.main_stands) {
      furniture('<div class="cols">');
      if ((sec.stories || []).length) {
        sec.stories.forEach(function (s) { record(articleHtml(s)); });
      } else {
        furniture('<p class="nonews">' + esc(sec.main_nonews) + '</p>');
      }
      furniture('</div>');
    }
    (sec.subsections || []).forEach(function (sub) {
      furniture('<div class="subhead-wrap"><h3 class="subhead">' + esc(sub.name) + '</h3></div><div class="cols">');
      if ((sub.stories || []).length) {
        furniture('<p class="subnote">' + esc(sub.note) + '</p>');
        sub.stories.forEach(function (s) { record(articleHtml(s)); });
      } else {
        furniture('<p class="subnote">' + esc(sub.note) + '</p>');
        furniture('<p class="nonews">' + esc(sub.nonews) + '</p>');
      }
      furniture('</div>');
    });
    furniture('</section>');
  });
  furniture('<h2 class="about-head">About this page</h2>\n  <div class="about">' +
    esc(data.about) + '</div>');
  return ops;
}

var chain = 0;
function runOps(ops, main, done) {
  var myChain = ++chain;
  var i = 0;
  function step() {
    if (myChain !== chain) return;
    var landed = 0;
    var frag = '';
    while (i < ops.length) {
      frag += ops[i].html;
      if (ops[i].record) landed++;
      i++;
      if (landed >= PAGE_SIZE) break;
    }
    if (frag) main.insertAdjacentHTML('beforeend', frag);
    if (i < ops.length) { window.setTimeout(step, 50); }
    else if (done) { done(); }
  }
  step();
}

function showReadError() {
  document.getElementById('reader-main').innerHTML =
    '<p>' + FLOOD_LINE + '</p>';
}

fetch(DATA_URL).then(function (resp) {
  if (!resp.ok) throw new Error('read failed');
  return resp.json();
}).then(function (data) {
  document.title = 'My Daily Review — ' + data.date_long;
  document.getElementById('mast-date').textContent = data.date_long;
  document.getElementById('mast-date-2').textContent = data.date_long;
  document.getElementById('dateline').textContent = data.dateline;
  window.__TRACKS__ = data.tracks || [];
  runOps(buildOps(data), document.getElementById('reader-main'), function () {
    if (data.player && window.__startPlayer) { window.__startPlayer(); }
  });
}).catch(showReadError);
</script>
"""


def player_script():
    """The standing player script, started by the reader once the
    day's stories stand rendered: add_skip_player.py's own script
    with the day's tracks taken from the data file (window.__TRACKS__).
    The template's outer immediate call becomes window.__startPlayer
    (the reader calls it after the fetch, when the tracks stand), and
    its page-load binding becomes an immediate call inside it, since
    the stories stand by the time it starts."""
    js = asp.PLAYER_JS_TEMPLATE.replace(
        "__PLAYLIST__", "window.__TRACKS__ || []")
    head = "(function () {"
    tail = "})();"
    inner_open = "document.addEventListener('DOMContentLoaded', function () {"
    inner_close = "load(0, false);\n  });\n  load(0, false);"
    assert js.startswith(head) and js.rstrip().endswith(tail)
    assert js.count(inner_open) == 1 and js.count(inner_close) == 1
    js = js.replace(inner_open, "(function () {")
    js = js.replace(inner_close,
                    "load(0, false);\n  })();\n  load(0, false);")
    body = js.strip()[len(head):]
    body = body[:body.rfind(tail)].rstrip()
    return ("<script>\nwindow.__startPlayer = function () {"
            + body + "\n};\n</script>")


def player_bar():
    """The player bar markup — the same block add_skip_player.py
    inserts, minus its script (the reader carries the script in its
    own standing form above)."""
    block = asp.player_block([{"title": "", "href": "",
                               "size_bytes": 0, "sentences": []}])
    return block[:block.index("<script>")] + "  </div>"


def build_page():
    style = (FORM_CSS + LISTEN_CSS + asp.PLAYER_CSS + asp.POPUP_CSS)
    parts = [
        "<!DOCTYPE html>",
        '<html lang="en"><head><meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, '
        'initial-scale=1">',
        "<title>My Daily Review</title>",
        f"<style>{style}</style></head><body>",
        '<div class="paper">',
        '  <header class="masthead">',
        '    <h1 class="nameplate">My Daily Review</h1>',
        '    <div class="mast-meta"><span id="mast-date"></span>'
        '<span id="mast-date-2"></span></div>',
        "  </header>",
        '  <nav class="doors"><a href="https://claypnw.github.io/'
        'menu/admin-menu.html">Admin Menu</a><span class="sep">|'
        '</span><a href="https://morning-scroll-53x.pages.dev/'
        '?from=admin">Morning Scroll</a><span class="sep">|</span>'
        '<a href="sources.html">Sources</a></nav>',
        '  <p class="dateline" id="dateline"></p>',
        player_bar(),
        '<main id="reader-main"></main>',
        "</div>",
        READER_JS,
        player_script(),
        "</body></html>",
    ]
    return "\n".join(parts) + "\n"



def served_file_check(path):
    """File-size check (3.9): a served file at or over 25 MB is split into part files."""
    size = _itil_os.path.getsize(path)
    if size < 25 * 1024 * 1024:
        return [path]
    data = Path(path).read_bytes()
    parts, chunk = [], 20 * 1024 * 1024
    for i in range(0, len(data), chunk):
        part = f"{path}-part{i // chunk + 1}"
        Path(part).write_bytes(data[i:i + chunk])
        parts.append(part)
    return parts

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True,
                        help="the page file to write (HTML)")
    args = parser.parse_args()
    try:
        _itil_require_input(asp.__file__)
        _itil_require_input(Path(args.out).parent)
        page = build_page()
    except Exception as exc:  # noqa: BLE001
        _itil_report_error(exc, "build the reader page")
        print(f"build failed: {exc}")
        print("VERDICT: FAIL")
        return 1
    try:
        out_path = Path(args.out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(page, encoding="utf-8")
        print(f"reader page written: {out_path} ({len(page)} bytes)")
    except Exception as exc:  # noqa: BLE001
        _itil_report_error(exc, "write the reader page")
        print(f"build failed: {exc}")
        print("VERDICT: FAIL")
        return 1
    back = Path(args.out).read_text(encoding="utf-8")
    ids = ["btn-begin", "btn-back", "btn-play", "btn-pause", "btn-fwd",
           "btn-next", "btn-stop", "edition-audio", "np-title",
           "now-playing", "time-line"]
    served_file_check(str(out_path))
    checks = {
        "page reads the standing data file":
            "daily-review-current.json" in back,
        "failed-read line stands": FLOOD_LINE_TEXT in back,
        "player bar stands once": back.count('class="listen '
            'whole-player wp-hidden"') == 1,
        "player element ids stand once each": all(
            back.count(f'id="{i}"') == 1 for i in ids),
        "player script stands": "__startPlayer" in back
            and "window.__TRACKS__" in back,
        "doors line stands": "Admin Menu" in back
            and "Morning Scroll" in back and "Sources" in back,
        "batch size stands": "PAGE_SIZE = 50" in back,
        "listen rule stands": ".story-listen" in back,
        "player CSS stands": ".wp-bar" in back and ".wp-float" in back,
    }
    bad = [k for k, v in checks.items() if not v]
    for k, v in checks.items():
        print(f"check — {k}: {'PASS' if v else 'FAIL'}")
    if bad:
        print("VERDICT: FAIL")
        return 1
    ok = _itil_verify_readback(args.out)
    return 0 if ok else 1


FLOOD_LINE_TEXT = ("The ledger can't be reached just now — a flash "
                   "flood blocks the road ahead. Try again in a "
                   "little while.")


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as _exc:  # noqa: BLE001
        _itil_report_error(_exc, "main run")
        sys.exit(1)
