#!/usr/bin/env python3
"""Rank the notes for some words, so an agent opens a few files instead of grepping many.

    python -I _tools/search.py "words the note would use" [--limit N] [--root DIR]

ROOT defaults to the folder that holds _tools/. The index is ROOT/_search.db, one SQLite file
with a full-text index (FTS5, porter stemming). It is generated: never edit it, and keep it out
of git. Each search first brings the index up to date: a note whose size or time changed is
fingerprinted (sha256) and re-read only if its content changed, so no timer is needed.

A note is a .md file outside dot-folders, node_modules/, _archive/ and _templates/ (not
_index.md). Each note gives one card row (title and description from frontmatter, else the first
heading) and body rows of 4,000 characters. Card and body hits are ranked apart with bm25() and
merged per note by reciprocal rank fusion (k=60, body weight 0.5).

The first line is the health line: notes, rows, last refresh and the last error. Then one line
per hit: rank, path, title, and a snippet with the matched words in [brackets]. Results are
pointers: open the note before you state a fact from it. Standard library only.
"""
import hashlib
import re
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

SKIP_DIRS = {"node_modules", "_archive", "_templates"}
CHUNK = 4000
K = 60
BODY_WEIGHT = 0.5

SCHEMA = """
CREATE TABLE IF NOT EXISTS files(path TEXT PRIMARY KEY, size INTEGER, mtime REAL, sha TEXT);
CREATE TABLE IF NOT EXISTS state(key TEXT PRIMARY KEY, value TEXT);
CREATE VIRTUAL TABLE IF NOT EXISTS rows USING fts5(
    path UNINDEXED, kind UNINDEXED, title, text, tokenize='porter unicode61');
"""


def split(text):
    if text.startswith("---"):
        end = text.find("\n---", 3)
        if end != -1:
            return text[3:end], text[end + 4:]
    return "", text


def field(front, name):
    m = re.search(rf"^{name}:\s*(.+)$", front, re.M)
    return m.group(1).strip().strip("\"'") if m else ""


def notes(root):
    for p in root.rglob("*.md"):
        rel = p.relative_to(root)
        dirs = rel.parts[:-1]
        if p.name == "_index.md" or any(d.startswith(".") or d in SKIP_DIRS for d in dirs):
            continue
        yield rel.as_posix(), p


def rows_for(rel, text):
    front, body = split(text)
    heading = re.search(r"^# (.+)$", body, re.M)
    title = field(front, "title") or (heading.group(1).strip() if heading else Path(rel).stem)
    card = " ".join(x for x in (field(front, "description"), field(front, "tags"), rel) if x)
    yield "card", title, card
    for i in range(0, max(len(body), 1), CHUNK):
        yield "body", title, body[i:i + CHUNK]


def update(db, root):
    """Bring the index level with the notes on disk. Returns (changed, error or None)."""
    known = {p: (s, m, h) for p, s, m, h in db.execute("SELECT path, size, mtime, sha FROM files")}
    seen, changed, errors = set(), 0, []
    for rel, path in notes(root):
        seen.add(rel)
        st = path.stat()
        old = known.get(rel)
        if old and old[0] == st.st_size and old[1] == st.st_mtime:
            continue
        try:
            raw = path.read_bytes()
        except OSError as e:
            errors.append(f"{rel}: {e.strerror}")
            continue
        sha = hashlib.sha256(raw).hexdigest()
        db.execute("INSERT OR REPLACE INTO files VALUES (?, ?, ?, ?)", (rel, st.st_size, st.st_mtime, sha))
        if old and old[2] == sha:
            continue
        db.execute("DELETE FROM rows WHERE path = ?", (rel,))
        text = raw.decode("utf-8-sig", errors="replace")
        db.executemany("INSERT INTO rows VALUES (?, ?, ?, ?)", ((rel, *r) for r in rows_for(rel, text)))
        changed += 1
    for rel in set(known) - seen:
        db.execute("DELETE FROM rows WHERE path = ?", (rel,))
        db.execute("DELETE FROM files WHERE path = ?", (rel,))
        changed += 1
    error = "; ".join(errors) or None
    db.execute("INSERT OR REPLACE INTO state VALUES ('error', ?)", (error or "none",))
    if not error:
        db.execute("INSERT OR REPLACE INTO state VALUES ('refreshed', ?)",
                   (datetime.now().isoformat(timespec="seconds"),))
    db.commit()
    return changed, error


def ranked(db, query, kind):
    sql = ("SELECT path, title, snippet(rows, 3, '[', ']', '...', 12) FROM rows "
           "WHERE rows MATCH ? AND kind = ? ORDER BY bm25(rows, 0, 0, 5, 1) LIMIT 50")
    return db.execute(sql, (query, kind)).fetchall()


def search(db, words, limit):
    terms = [t for t in re.findall(r"\w+", words) if len(t) > 1]
    if not terms:
        return []
    query = " OR ".join(f'"{t}"' for t in terms)
    score, title, snip = {}, {}, {}
    for kind, weight in (("card", 1.0), ("body", BODY_WEIGHT)):
        best = {}
        for path, t, s in ranked(db, query, kind):
            best.setdefault(path, (len(best) + 1, t, s))
        for path, (rank, t, s) in best.items():
            score[path] = score.get(path, 0) + weight / (K + rank)
            title.setdefault(path, t)
            if kind == "body" or path not in snip:
                snip[path] = s
    top = sorted(score, key=lambda p: (-score[p], p))[:limit]
    return [(p, title[p], " ".join(snip[p].split())) for p in top]


def main():
    args = sys.argv[1:]
    limit, root = 5, Path(__file__).resolve().parent.parent
    for flag in ("--limit", "--root"):
        if flag in args:
            i = args.index(flag)
            if i + 1 >= len(args):
                sys.exit(__doc__)
            value = args.pop(i + 1)
            args.pop(i)
            if flag == "--limit":
                limit = int(value)
            else:
                root = Path(value).resolve()
    if len(args) != 1:
        sys.exit(__doc__)
    db = sqlite3.connect(root / "_search.db", timeout=30)
    db.executescript(SCHEMA)
    changed, _ = update(db, root)
    n_files = db.execute("SELECT count(*) FROM files").fetchone()[0]
    n_rows = db.execute("SELECT count(*) FROM rows").fetchone()[0]
    state = dict(db.execute("SELECT key, value FROM state"))
    print(f"{n_files} notes, {n_rows} rows | refreshed {state.get('refreshed', 'never')} "
          f"({changed} changed) | last error: {state.get('error', 'none')}")
    hits = search(db, args[0], limit)
    if not hits:
        print("no match: search once more with the words the note itself would use")
    for i, (path, t, s) in enumerate(hits, 1):
        print(f"{i}. {path} - {t}\n   {s}")


if __name__ == "__main__":
    main()
