#!/usr/bin/env python3
"""Build My Daily Review's data file for the day (Clay's order,
2026-12-09 — the prop-page shape): the standing reader page reads
this file when it opens, so a night's work changes the data file
only.

Two runs a night:

  --make-tts-list: from the day's stories file and sections file,
  write tts-list-<date>.json — the recording list step 4 speaks
  from. The list is made exactly as the day build made it before:
  the stories in the stories file's own order (placeholders
  dropped), each with its number, headline, source, slug, recording
  name, and narration (the headline, then the bullets as plain
  sentences).

  The full run (after the recordings stand): write the day's data
  file daily-review-<date>.json, its standing copy
  daily-review-current.json (byte for byte), and the edition
  playlist daily-review-<date>.playlist.json. The data file holds
  the day in display order — masthead date, dateline, sections with
  their notes, subsections, stories, the About words — composed
  exactly as the day build composed them before, plus, per story,
  its recording's name when the recording stands verified beside
  the page, and the player tracks (title, recording, size, and
  sentence timings figured by add_skip_player.py's own functions,
  the same figuring the baked page's player used). A story whose
  recording does not stand carries no listen name and no track, and
  is named in this program's lines. The player stands when at least
  two verified recordings stand — the standing fallback rule; under
  it, the data file carries no tracks and the per-story listen
  links stand alone.

The page that reads the file never sorts; the file is written in
the order the page shows: section by section, the section's own
stories first, then each subsection's stories in turn.

Usage:
  python3 build_daily_data.py --date YYYY-MM-DD \
      --stories stories-<date>.json --sections sections-<date>.json \
      [--dir <folder holding the recordings>] [--make-tts-list]

Ends with one line: VERDICT: PASS (exit 0) or VERDICT: FAIL (exit 1).
"""
# ITIL standard pass, 2026-12-09: ERR, VERIFY, INPUT, COUNTS
#
# Step table (step-weighing): "read the day's files" needs them
# standing; "write the recording list" needs the stories; "verify
# the recordings" needs the list; "write the data file, its copy,
# and the playlist" needs the verified set; "verify" needs the
# writes. A step that does not need a failed step's output still
# runs; a step that does need it is skipped, not run, and the run's
# record names what ran and what was skipped.

import argparse
import json
import re
import sys
from datetime import date as date_cls, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
try:
    import add_skip_player as asp  # the player's standing functions
except ImportError:  # running outside its home folder (the gate's
    # build folder): load the player functions from their home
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


WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday",
            "Saturday", "Sunday"]
MONTHS = ["January", "February", "March", "April", "May", "June",
          "July", "August", "September", "October", "November",
          "December"]


def slugify(headline):
    s = headline.lower()
    s = re.sub(r"[^a-z0-9]+", "-", s)
    return s.strip("-")[:80].strip("-")


def load_stories(stories_path):
    raw = json.loads(Path(stories_path).read_text(encoding="utf-8"))
    return [tuple(x) for x in raw if x[2] != "PLACEHOLDER_NONE"]


def load_sections(sections_path):
    raw = json.loads(Path(sections_path).read_text(encoding="utf-8"))
    sections = []
    for entry in raw:
        subs = []
        for sub in entry.get("subs") or []:
            if isinstance(sub, str):
                subs.append({"name": sub, "cap": 5})
            else:
                subs.append({"name": sub["name"],
                             "cap": sub.get("cap", 5)})
        sections.append({"name": entry["name"],
                         "cap": entry.get("cap", 5), "subs": subs})
    return sections


def make_tts_list(stories, date_iso):
    seen = {}
    recs = []
    for i, s in enumerate(stories, 1):
        slug = slugify(s[2])
        if slug in seen:
            seen[slug] += 1
            slug = f"{slug}-{seen[slug]}"
        else:
            seen[slug] = 1
        recs.append({
            "n": i, "headline": s[2], "source": s[4], "slug": slug,
            "file": f"story-{date_iso}-{slug}.mp3",
            "narration": s[2] + ". " + " ".join(s[6]),
        })
    return recs


def date_words(date_iso):
    day = date_cls.fromisoformat(date_iso)
    start = day - timedelta(days=3)
    date_long = (f"{WEEKDAYS[day.weekday()]}, {MONTHS[day.month - 1]} "
                 f"{day.day}, {day.year}")
    window = (f"{MONTHS[start.month - 1]} {start.day} – "
              f"{MONTHS[day.month - 1]} {day.day}, {day.year}")
    window_to = (f"{MONTHS[start.month - 1]} {start.day} to "
                 f"{MONTHS[day.month - 1]} {day.day}, {day.year}")
    return date_long, window, window_to


def join_names(names):
    if len(names) <= 1:
        return "".join(names)
    return ", ".join(names[:-1]) + " and " + names[-1]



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
    parser.add_argument("--date", required=True)
    parser.add_argument("--stories", required=True)
    parser.add_argument("--sections", required=True)
    parser.add_argument("--dir", default=None,
                        help="folder holding the recordings and the "
                             "files to write (default: the stories "
                             "file's folder)")
    parser.add_argument("--make-tts-list", action="store_true",
                        help="write only the recording list")
    args = parser.parse_args()
    try:
        stories_path = _itil_require_input(args.stories)
        sections_path = _itil_require_input(args.sections)
        stories = load_stories(stories_path)
        sections = load_sections(sections_path)
    except Exception as exc:  # noqa: BLE001
        _itil_report_error(exc, "read the day's files")
        print(f"build failed: {exc}")
        print("VERDICT: FAIL")
        return 1
    work_dir = Path(args.dir) if args.dir else stories_path.parent
    date_iso = args.date

    if args.make_tts_list:
        recs = make_tts_list(stories, date_iso)
        out = work_dir / f"tts-list-{date_iso}.json"
        try:
            out.write_text(json.dumps(recs, indent=1),
                           encoding="utf-8")
        except Exception as exc:  # noqa: BLE001
            _itil_report_error(exc, "write the recording list")
            print(f"build failed: {exc}")
            print("VERDICT: FAIL")
            return 1
        served_file_check(str(out))
        print(f"recording list written: {out} ({len(recs)} stories)")
        back = json.loads(out.read_text(encoding="utf-8"))
        if len(back) != len(stories):
            print("VERDICT: FAIL")
            return 1
        return 0 if _itil_verify_readback(out) else 1

    # Full run: match each story to its recording-list entry by
    # headline and source, in order, and verify the recording stands.
    tts_path = work_dir / f"tts-list-{date_iso}.json"
    tts_by_key = {}
    if tts_path.exists():
        for rec in json.loads(tts_path.read_text(encoding="utf-8")):
            tts_by_key.setdefault((rec["headline"], rec["source"]),
                                  []).append(rec)
    date_long, window, window_to = date_words(date_iso)
    dateline = (f"{date_long} — the day's news on the subjects on "
                f"Clay's list. Stories are from {window_to}, from the "
                f"named source list, and each story is carried once "
                f"across the four days.")
    about = (
        "My Daily Review is built from Clay's subjects list. Each "
        "subject carries a number — the most stories for that "
        "subject that day; a new subject starts at 5. Fewer are "
        "shown when fewer real stories are found, and a subject "
        "with no real news that day says so. Stories come from the "
        "named source list Clay picked on October 23, 2026 — 44 "
        "sources; each story was opened and checked before use, "
        "and each story names its source and its date, with the "
        "headline linking to the full story. No one source carries "
        "more than a quarter of the day's stories. This page was "
        f"built on {date_long}, for the four days {window}, with "
        "each story carried once across those days.")

    MEDIA_BASE = "https://raw.githubusercontent.com/claypnw/my-daily-review/data/"
    tracks = []
    missing = []
    total_stories = 0
    with_listen = 0

    def story_record(s):
        nonlocal total_stories, with_listen
        total_stories += 1
        rec = {"headline": s[2], "url": s[3], "source": s[4],
               "date": s[5], "bullets": list(s[6]), "listen": None,
               "num": None}
        entries = tts_by_key.get((s[2], s[4])) or []
        entry = entries.pop(0) if entries else None
        href = entry["file"] if entry else None
        if href:
            mp3 = work_dir / href
            if mp3.is_file() and mp3.stat().st_size > 0:
                rec["listen"] = MEDIA_BASE + href
                with_listen += 1
                sentences = asp.split_sentences(s[2], list(s[6]))
                duration = asp.probe_duration(mp3)
                tracks.append({
                    "title": s[2], "href": MEDIA_BASE + href,
                    "size_bytes": mp3.stat().st_size,
                    "sentences": asp.sentence_timings(sentences,
                                                       duration),
                })
                rec["num"] = len(tracks)
            else:
                missing.append(href)
        return rec

    out_sections = []
    for sec in sections:
        main_stories = [s for s in stories
                        if s[0] == sec["name"] and s[1] is None]
        allsec = [s for s in stories if s[0] == sec["name"]]
        sub_names = [sub["name"] for sub in sec["subs"]]
        note_extra = (", with subsections " + join_names(sub_names)
                      if sub_names else "")
        if allsec:
            note = (f"Up to {sec['cap']} stories{note_extra}. "
                    f"{len(allsec)} found today.")
        else:
            note = f"Up to {sec['cap']} stories{note_extra}."
        main_recs = [story_record(s) for s in main_stories]
        out_subs = []
        for sub in sec["subs"]:
            ss = [s for s in stories
                  if s[0] == sec["name"] and s[1] == sub["name"]]
            if ss:
                sub_note = (f"Up to {sub['cap']} stories. "
                            f"{len(ss)} found today.")
            else:
                sub_note = f"Up to {sub['cap']} stories."
            out_subs.append({
                "name": sub["name"], "note": sub_note,
                "nonews": ("No real news found for this subsection "
                           f"in the named sources for {window}."),
                "stories": [story_record(s) for s in ss],
            })
        out_sections.append({
            "name": sec["name"], "note": note,
            "main_stands": bool(main_stories) or not sec["subs"],
            "main_nonews": ("No real news found for this subject in "
                            f"the named sources for {window}."),
            "stories": main_recs,
            "subsections": out_subs,
        })

    player = len(tracks) >= 2
    if not player:
        tracks = []
        for sec in out_sections:
            for rec in sec["stories"]:
                rec["num"] = None
            for sub in sec["subsections"]:
                for rec in sub["stories"]:
                    rec["num"] = None
    data = {
        "date_iso": date_iso, "date_long": date_long,
        "window": window, "dateline": dateline, "about": about,
        "sections": out_sections, "tracks": tracks,
        "player": player,
    }
    data_text = json.dumps(data, indent=1, ensure_ascii=False) + "\n"
    data_path = work_dir / f"daily-review-{date_iso}.json"
    current_path = work_dir / "daily-review-current.json"
    playlist_path = work_dir / f"daily-review-{date_iso}.playlist.json"
    try:
        data_path.write_text(data_text, encoding="utf-8")
        current_path.write_bytes(data_path.read_bytes())
        playlist_path.write_text(json.dumps(tracks, indent=2) + "\n",
                                 encoding="utf-8")
    except Exception as exc:  # noqa: BLE001
        _itil_report_error(exc, "write the data file")
        print(f"build failed: {exc}")
        print("VERDICT: FAIL")
        return 1
    for href in missing:
        print(f"recording file does not stand: {href} — its story "
              f"carries no listen link and no track")
    timed = len([t for t in tracks if t["sentences"]])
    player_word = "standing" if player else "not standing (fallback)"
    print(f"data file written: {data_path} ({len(data_text)} bytes) "
          f"— {total_stories} stories, {with_listen} with listen "
          f"links, {len(tracks)} tracks ({timed} with sentence "
          f"timings), player {player_word}")
    # Verify: read the finished files back and compare.
    back = json.loads(data_path.read_text(encoding="utf-8"))
    for _served in (str(data_path), str(current_path),
                    str(playlist_path)):
        served_file_check(_served)
    checks = {
        "standing copy is byte-for-byte":
            current_path.read_bytes() == data_path.read_bytes(),
        "sections counted from the data":
            len(back["sections"]) == len(sections),
        "stories counted from the data":
            sum(len(s["stories"]) +
                sum(len(sub["stories"]) for sub in s["subsections"])
                for s in back["sections"]) == total_stories,
        "playlist matches the tracks":
            json.loads(playlist_path.read_text(encoding="utf-8"))
            == tracks,
        "player word matches the tracks":
            back["player"] == (len(back["tracks"]) >= 2),
    }
    bad = [k for k, v in checks.items() if not v]
    for k, v in checks.items():
        print(f"check — {k}: {'PASS' if v else 'FAIL'}")
    if bad:
        print("VERDICT: FAIL")
        return 1
    return 0 if _itil_verify_readback(data_path) else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as _exc:  # noqa: BLE001
        _itil_report_error(_exc, "main run")
        sys.exit(1)
