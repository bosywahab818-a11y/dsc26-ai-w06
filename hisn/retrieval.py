"""Offline lexical retrieval over the ten Hisn SOC runbooks."""
from __future__ import annotations
import math
import re
from collections import Counter
from pathlib import Path

_RUNBOOK_DIR = Path(__file__).resolve().parent / "data" / "runbooks"
_TOKEN_RE = re.compile(r"[a-z0-9]+", re.IGNORECASE)

def _tokens(text: str) -> list[str]:
    return _TOKEN_RE.findall(text.lower())

def _load_runbooks() -> list[dict]:
    documents = []
    for path in sorted(_RUNBOOK_DIR.glob("RB-*.md")):
        raw = path.read_text(encoding="utf-8")
        metadata = {}
        body = raw
        if raw.startswith("---"):
            _, _, remainder = raw.partition("---")
            header, separator, remainder = remainder.partition("---")
            if separator:
                for line in header.splitlines():
                    if ":" in line:
                        key, value = line.split(":", 1)
                        metadata[key.strip()] = value.strip()
                body = remainder
        documents.append({"id": metadata.get("id", path.stem),
                          "title": metadata.get("title", path.stem), "body": body.strip()})
    return documents

_RUNBOOKS = _load_runbooks()

def search_runbooks(query: str, k: int = 3) -> list[dict]:
    """Search runbooks with deterministic BM25-style lexical ranking."""
    if not isinstance(query, str) or not query.strip():
        return []
    try:
        limit = max(1, min(10, int(k)))
    except (TypeError, ValueError, OverflowError):
        limit = 1
    qterms = _tokens(query)
    if not qterms:
        return []
    tokenized = [_tokens(d["title"] + " " + d["body"]) for d in _RUNBOOKS]
    n = len(tokenized) or 1
    avgdl = sum(map(len, tokenized)) / n or 1.0
    df = Counter(term for terms in tokenized for term in set(terms))
    scored = []
    for doc, terms in zip(_RUNBOOKS, tokenized):
        tf, dl = Counter(terms), len(terms)
        score = 0.0
        for term in qterms:
            freq = tf[term]
            if freq:
                idf = math.log(1 + (n - df[term] + 0.5) / (df[term] + 0.5))
                score += idf * (freq * 2.2) / (freq + 1.2 * (0.25 + 0.75 * dl / avgdl))
        title_terms = set(_tokens(doc["title"]))
        score += sum(0.8 for term in qterms if term in title_terms)
        scored.append({"id": doc["id"], "title": doc["title"],
                       "snippet": doc["body"][:420], "score": float(score)})
    scored.sort(key=lambda item: (-item["score"], item["id"]))
    return scored[:limit]
