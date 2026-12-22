#!/usr/bin/env python3
"""
Clean, deduplicate, and aggregate web citation URLs returned by AI search APIs
(Doubao / DeepSeek / ChatGPT / Gemini).

Zero external dependencies (Python 3.9+ standard library only).
Maintained by GeoCook (https://geo.datacook.cloud).
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import defaultdict
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse

TRACKING_PARAMS = {
    "utm_source",
    "utm_medium",
    "utm_campaign",
    "utm_term",
    "utm_content",
    "fbclid",
    "gclid",
    "msclkid",
    "spm",
    "ref",
    "source",
}


def normalize_url(raw_url: str) -> str:
    parsed = urlparse(raw_url.strip())
    if not parsed.scheme or not parsed.netloc:
        return raw_url.strip()
    filtered_q = [
        (k, v)
        for k, v in parse_qsl(parsed.query, keep_blank_values=True)
        if k.lower() not in TRACKING_PARAMS and not k.lower().startswith("utm_")
    ]
    path = parsed.path.rstrip("/") or "/"
    return urlunparse(
        (
            parsed.scheme.lower(),
            parsed.netloc.lower(),
            path,
            "",
            urlencode(filtered_q, doseq=True),
            "",
        )
    )


def extract_domain(raw_url: str, fallback_title: str = "") -> str:
    host = urlparse(raw_url.strip()).netloc.lower()
    if host.startswith("www."):
        host = host[4:]
    # Google Gemini Search Grounding returns redirect links whose title carries the domain
    if "vertexaisearch.cloud.google.com" in host and "." in fallback_title and " " not in fallback_title.strip():
        host = fallback_title.strip().lower()
        if host.startswith("www."):
            host = host[4:]
    return host


def aggregate(records: list[dict], target_domain: str | None = None) -> list[dict]:
    norm_target = (target_domain or "").strip().lower().removeprefix("www.")
    buckets: dict[str, dict] = defaultdict(
        lambda: {
            "citations": 0,
            "urls": set(),
            "questions": set(),
            "providers": set(),
        }
    )

    for rec in records:
        qid = str(rec.get("question_id") or "")
        prov = str(rec.get("provider") or "")
        for cite in rec.get("citations") or rec.get("sources") or []:
            url = cite.get("url") or ""
            title = cite.get("title") or ""
            if not url:
                continue
            dom = extract_domain(url, title)
            if not dom or "vertexaisearch.cloud.google.com" in dom:
                continue
            clean = normalize_url(url)
            b = buckets[dom]
            b["citations"] += 1
            b["urls"].add(clean)
            if qid:
                b["questions"].add(qid)
            if prov:
                b["providers"].add(prov)

    rows = []
    for dom, b in buckets.items():
        is_target = bool(norm_target and (dom == norm_target or dom.endswith("." + norm_target)))
        rows.append(
            {
                "domain": dom,
                "is_target": is_target,
                "citations": b["citations"],
                "unique_urls": len(b["urls"]),
                "questions": len(b["questions"]),
                "providers": sorted(b["providers"]),
            }
        )
    rows.sort(key=lambda r: (-r["citations"], -r["questions"], r["domain"]))
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description="Aggregate and deduplicate AI search citations by domain.")
    parser.add_argument("--input", required=True, help="Path to JSON array of sampling records")
    parser.add_argument("--target-domain", default="", help="Optional target brand domain to highlight")
    parser.add_argument("--format", choices=["markdown", "csv", "json"], default="markdown")
    parser.add_argument("--top", type=int, default=30, help="Max domains to output")
    args = parser.parse_args()

    records = json.loads(Path(args.input).read_text(encoding="utf-8"))
    rows = aggregate(records, args.target_domain)[: args.top]

    if args.format == "json":
        print(json.dumps(rows, ensure_ascii=False, indent=2))
    elif args.format == "csv":
        writer = csv.writer(sys.stdout)
        writer.writerow(["domain", "is_target", "citations", "unique_urls", "questions", "providers"])
        for r in rows:
            writer.writerow([r["domain"], r["is_target"], r["citations"], r["unique_urls"], r["questions"], ",".join(r["providers"])])
    else:
        print("| # | Domain | Target | Citations | Unique URLs | Questions | Providers |")
        print("| --- | --- | --- | ---: | ---: | ---: | --- |")
        for idx, r in enumerate(rows, 1):
            mark = "★ Official" if r["is_target"] else ""
            print(
                f"| {idx} | `{r['domain']}` | {mark} | {r['citations']} | {r['unique_urls']} | {r['questions']} | {', '.join(r['providers'])} |"
            )


if __name__ == "__main__":
    main()
