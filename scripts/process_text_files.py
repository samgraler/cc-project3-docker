#!/usr/bin/env python3
"""Process text files inside the container and write results to /home/data/output/result.txt.

Assignment requirements:
- Count total words in IF.txt and AlwaysRememberUsThisWay.txt (under /home/data).
- Compute grand total.
- Top 3 most frequent words in IF.txt.
- For AlwaysRememberUsThisWay.txt: split contractions by splitting on apostrophes, then compute top 3.
- Determine the IP address of the machine running the container (container IP).
- Write all results to /home/data/output/result.txt and print the file contents to stdout.

Assumptions:
- Words are case-insensitive (lowercased).
- For IF.txt: internal apostrophes are treated as part of a word (e.g., "don't" counts as one word).
- For AlwaysRememberUsThisWay.txt: apostrophes split tokens (e.g., "don't" is split into "don" and "t").
- All other punctuation acts as a separator.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from pathlib import Path
import datetime as _dt
import re
import socket
import sys
from typing import List, Tuple

DATA_DIR = Path("/home/data")
IF_PATH = DATA_DIR / "IF.txt"
ALWAYS_PATH = DATA_DIR / "AlwaysRememberUsThisWay.txt"

OUTPUT_DIR = DATA_DIR / "output"
RESULT_PATH = OUTPUT_DIR / "result.txt"

# REGEX Patterns for tokenization:
_WORD_RE_WITH_APOS = re.compile(r"[A-Za-z0-9]+(?:[’'][A-Za-z0-9]+)*") # Matches words that may contain internal apostrophes (e.g., don't, I'm), considers hyphenated words as separate tokens (e.g., "well-known" -> "well", "known")
_WORD_RE_PLAIN = re.compile(r"[A-Za-z0-9]+") # Matches plain words without apostrophes (used after splitting contractions)

def tokenize_if(text: str) -> List[str]:
    """Tokenize IF.txt (contractions kept together)."""
    return _WORD_RE_WITH_APOS.findall(text.lower())

def tokenize_always_split_contractions(text: str) -> List[str]:
    """Tokenize AlwaysRememberUsThisWay.txt (contractions split on apostrophes)."""
    text = text.lower().replace("'", " ")
    return _WORD_RE_PLAIN.findall(text)

def read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="ignore")
    except FileNotFoundError:
        raise FileNotFoundError(f"Required input file not found: {path}")

def top_n(counter: Counter[str], n: int = 3) -> List[Tuple[str, int]]:
    return counter.most_common(n)

def get_container_ip() -> str:
    """Container IP discovery.

    Strategy:
    1) Create a UDP socket and 'connect' to a public IP (no packets sent),
       then read the local side of the socket.
    2) Fallback to hostname resolution.

    Returns 'unknown' if no non-loopback IP can be determined.
    """
    # 1) UDP connect trick (does not require the remote host to be reachable,
    # but it does require a route).
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("8.8.8.8", 80)) # Google's public DNS server (arbitrary choice)
            ip = s.getsockname()[0]
            if ip and not ip.startswith("127."):
                return ip
    except OSError:
        pass

    # 2) Hostname resolution fallback
    try:
        ip = socket.gethostbyname(socket.gethostname())
        if ip and not ip.startswith("127."):
            return ip
    except OSError:
        pass

    return "unknown"

@dataclass(frozen=True)
class FileReport:
    filename: str
    total_words: int
    top3: List[Tuple[str, int]]

def build_report() -> str:
    if_text = read_text(IF_PATH)
    always_text = read_text(ALWAYS_PATH)

    if_tokens = tokenize_if(if_text)
    always_tokens = tokenize_always_split_contractions(always_text)

    if_counter = Counter(if_tokens)
    always_counter = Counter(always_tokens)

    if_report = FileReport(
        filename=IF_PATH.name,
        total_words=len(if_tokens),
        top3=top_n(if_counter, 3),
    )
    always_report = FileReport(
        filename=ALWAYS_PATH.name,
        total_words=len(always_tokens),
        top3=top_n(always_counter, 3),
    )

    grand_total = if_report.total_words + always_report.total_words
    ip = get_container_ip()
    timestamp = _dt.datetime.now(tz=_dt.timezone.utc).isoformat(timespec="seconds")

    lines: List[str] = []
    lines.append("Text Processing Results")
    lines.append("=" * 24)
    lines.append(f"Generated (UTC): {timestamp}")
    lines.append("")

    lines.append(f"File: {if_report.filename}")
    lines.append(f"- Total words: {if_report.total_words}")
    lines.append("- Top 3 most frequent words:")
    for i, (w, c) in enumerate(if_report.top3, start=1):
        lines.append(f"  {i}) {w}: {c}")
    lines.append("")

    lines.append(f"File: {always_report.filename} (contractions split)")
    lines.append(f"- Total words: {always_report.total_words}")
    lines.append("- Top 3 most frequent words (after splitting contractions):")
    for i, (w, c) in enumerate(always_report.top3, start=1):
        lines.append(f"  {i}) {w}: {c}")
    lines.append("")

    lines.append(f"Grand total words (both files): {grand_total}")
    lines.append(f"Container IP address: {ip}")
    lines.append("")
    lines.append("Notes:")
    lines.append("- Word matching is case-insensitive and ignores punctuation.")
    lines.append("- IF.txt considers internal apostrophes as a part of the word; AlwaysRememberUsThisWay.txt splits words on apostrophes.")

    return "\n".join(lines) + "\n"

def main() -> int:
    try:
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        report = build_report()
        RESULT_PATH.write_text(report, encoding="utf-8")
        
        # Print the file contents to the console before exiting
        sys.stdout.write(RESULT_PATH.read_text(encoding="utf-8"))
        return 0
    except Exception as e:
        # Print error to stderr for easier debugging in container logs
        sys.stderr.write(f"ERROR: {e}\n")
        return 1

if __name__ == "__main__":
    raise SystemExit(main())
