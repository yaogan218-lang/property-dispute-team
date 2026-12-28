#!/usr/bin/env python3
"""Analyze WeChat chat-record exports for legal-evidence extraction.

Supports HTML / JSON / TXT / CSV exports produced by third-party WeChat
export tools. WeChat's native encrypted `.bak` backup is NOT supported.

What it does:
  - Walks the given path for chat files.
  - Extracts every message that contains an image/media reference, with
    sender, timestamp, source file/group, and surrounding text.
  - Groups messages by sender and flags accounts that repost identical
    content across multiple groups (candidate 小号 / alternate accounts).
  - Writes a JSON report plus a human-readable summary to stdout.

Usage:
  python3 analyze_wechat.py <path> [--out report.json] [--image-only]

The HTML parser is intentionally tolerant: WeChat exporters vary in markup.
If a user's export uses a non-standard layout, tune TS_RE / SENDER_CLASS /
the JSON key hints below.
"""

import argparse
import json
import os
import re
import sys
from html.parser import HTMLParser
from collections import defaultdict, Counter

PARSE_ERRORS = []

TS_RE = re.compile(
    r"(\d{4}[-/]\s?\d{1,2}[-/]\s?\d{1,2}[T\s]\d{1,2}:\d{2}(?::\d{2})?|"
    r"\d{1,2}[-/]\s?\d{1,2}[T\s]\d{1,2}:\d{2})"
)
SENDER_CLASS = re.compile(r"(name|sender|user|nick|author|from|who)", re.I)
IMG_EXT = (".jpg", ".jpeg", ".png", ".gif", ".webp", ".bmp", ".heic")
JSON_MSG_KEYS = ("content", "msg", "text", "message", "say", "word")
JSON_SENDER_KEYS = ("sender", "name", "talker", "from", "nick", "nickname", "user", "author")
JSON_TIME_KEYS = ("time", "timestamp", "datetime", "date", "createtime", "msgtime")


def discover_files(path):
    if os.path.isfile(path):
        return [path]
    out = []
    for root, _, files in os.walk(path):
        for f in files:
            if f.lower().endswith((".html", ".htm", ".json", ".txt", ".csv")):
                out.append(os.path.join(root, f))
    return sorted(out)


class MsgExtractor(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.msgs = []
        self.cur = None
        self.in_sender = False
        self.pending_sender = None
        self.group = None

    def _ensure(self):
        if self.cur is None:
            self.cur = {"time": "", "sender": "", "text": "", "images": [], "source": self.group or ""}

    def _flush(self):
        if self.cur and (self.cur["text"].strip() or self.cur["images"]):
            self.msgs.append(self.cur)
        self.cur = None

    def handle_starttag(self, tag, attrs):
        d = dict(attrs)
        if tag == "img":
            src = d.get("src") or d.get("data-src") or ""
            if src and src.lower().split("?")[0].endswith(IMG_EXT):
                self._ensure()
                self.cur["images"].append(src)
        cls = d.get("class", "")
        if SENDER_CLASS.search(cls):
            self.in_sender = True
            self.pending_sender = ""
        # many exporters put the chat/group title in an <h1>/<title>-like tag
        if tag in ("h1", "h2", "title") or "title" in cls.lower():
            self.in_sender = False

    def handle_endtag(self, tag):
        if tag in ("div", "li", "tr", "p", "section"):
            self._flush()
        if tag in ("h1", "h2", "title"):
            self.in_sender = False

    def handle_data(self, data):
        t = data.strip()
        if not t:
            return
        m = TS_RE.search(t)
        if m and not (self.cur and self.cur.get("time")):
            self._flush()
            self.cur = {
                "time": m.group(1).strip(),
                "sender": self.pending_sender or "",
                "text": t[m.end():].strip(),
                "images": [],
                "source": self.group or "",
            }
            self.pending_sender = None
            return
        if self.in_sender:
            self.pending_sender = (self.pending_sender or "") + t
            return
        self._ensure()
        self.cur["text"] += (" " + t)


def parse_html(path):
    ex = MsgExtractor()
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as fh:
            ex.feed(fh.read())
    except Exception as e:
        PARSE_ERRORS.append(f"{path}: {e}")
        print(f"[warn] failed to parse {path}: {e}", file=sys.stderr)
    ex._flush()
    for m in ex.msgs:
        m["source"] = m.get("source") or os.path.basename(path)
    return ex.msgs


def parse_json(path):
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as fh:
            data = json.load(fh)
    except Exception as e:
        PARSE_ERRORS.append(f"{path}: {e}")
        return []
    msgs = data if isinstance(data, list) else data.get("messages", data.get("msglist", []))
    out = []
    for row in msgs:
        if not isinstance(row, dict):
            continue
        text = " ".join(str(row.get(k, "")) for k in JSON_MSG_KEYS if row.get(k))
        sender = next((str(row.get(k, "")) for k in JSON_SENDER_KEYS if row.get(k)), "")
        tstamp = next((str(row.get(k, "")) for k in JSON_TIME_KEYS if row.get(k)), "")
        imgs = []
        for v in row.values():
            if isinstance(v, str) and v.lower().split("?")[0].endswith(IMG_EXT):
                imgs.append(v)
        if text.strip() or imgs:
            out.append({"time": tstamp, "sender": sender, "text": text, "images": imgs, "source": os.path.basename(path)})
    return out


def parse_text(path):
    out = []
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as fh:
            lines = fh.readlines()
    except Exception as e:
        PARSE_ERRORS.append(f"{path}: {e}")
        return []
    cur = None
    for line in lines:
        m = TS_RE.search(line)
        if m:
            if cur:
                out.append(cur)
            cur = {"time": m.group(1).strip(), "sender": "", "text": line[m.end():].strip(), "images": [], "source": os.path.basename(path)}
        elif cur is not None:
            cur["text"] += " " + line.strip()
    if cur:
        out.append(cur)
    return out


def parse_file(path):
    low = path.lower()
    if low.endswith((".html", ".htm")):
        return parse_html(path)
    if low.endswith(".json"):
        return parse_json(path)
    return parse_text(path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path")
    ap.add_argument("--out", help="write JSON report to this path")
    ap.add_argument("--image-only", action="store_true", help="only messages containing images")
    args = ap.parse_args()

    files = discover_files(args.path)
    if not files:
        print(f"[error] no supported chat export files found at: {args.path}", file=sys.stderr)
        sys.exit(2)
    all_msgs = []
    for f in files:
        all_msgs.extend(parse_file(f))

    if args.image_only:
        all_msgs = [m for m in all_msgs if m["images"]]

    if PARSE_ERRORS:
        print(f"[warn] {len(PARSE_ERRORS)} file(s) failed to parse:", file=sys.stderr)
        for err in PARSE_ERRORS:
            print(f"  - {err}", file=sys.stderr)
    if not all_msgs:
        print(
            "[error] 0 messages parsed — 请确认导出格式，非标准布局需调整 "
            "TS_RE / SENDER_CLASS / JSON key hints；不得将 0 条结果直接判为「无侵权证据」",
            file=sys.stderr,
        )
        sys.exit(3)

    # alternate-account analysis: sender -> set of sources + image count
    by_sender = defaultdict(lambda: {"sources": set(), "img": 0, "samples": []})
    for m in all_msgs:
        s = m["sender"] or "(unknown)"
        rec = by_sender[s]
        if m["source"]:
            rec["sources"].add(m["source"])
        rec["img"] += len(m["images"])
        if m["images"] and len(rec["samples"]) < 3:
            rec["samples"].append({"time": m["time"], "source": m["source"], "text": m["text"][:80]})

    report = {
        "total_messages_with_media": sum(1 for m in all_msgs if m["images"]),
        "messages": all_msgs,
        "candidate_alternate_accounts": [
            {
                "sender": s,
                "distinct_sources": sorted(rec["sources"]),
                "image_count": rec["img"],
                "spans_multiple_groups": len(rec["sources"]) > 1,
                "samples": rec["samples"],
            }
            for s, rec in sorted(by_sender.items(), key=lambda kv: -len(kv[1]["sources"]))
            if rec["img"] > 0
        ],
    }

    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            json.dump(report, fh, ensure_ascii=False, indent=2)
        print(f"[ok] report written to {args.out}")

    print(f"\n=== Summary ===")
    print(f"Files scanned        : {len(files)}")
    print(f"Media-bearing msgs   : {report['total_messages_with_media']}")
    print(f"Distinct publishers  : {len(by_sender)}")
    print(f"Parse errors         : {len(PARSE_ERRORS)}")
    print("\n--- Candidate alternate accounts (post images across >1 group) ---")
    for c in report["candidate_alternate_accounts"]:
        flag = " <== 小号嫌疑" if c["spans_multiple_groups"] else ""
        print(f"  {c['sender']!r}: images={c['image_count']}, groups={len(c['distinct_sources'])}{flag}")
        for s in c["samples"]:
            print(f"      [{s['time']}] ({s['source']}) {s['text']}")


if __name__ == "__main__":
    main()
