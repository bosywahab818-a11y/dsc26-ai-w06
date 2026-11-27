"""Offline lexical retrieval over the ten Hisn SOC runbooks."""
from __future__ import annotations

import math
import re
from pathlib import Path
from collections import Counter

_RUNBOOK_DIR = Path(__file__).resolve().parent / "data" / "runbooks"
_TOKEN_RE = re.compile(r"[a-z0-9]+", re.IGNORECASE)


def _tokens(text: str) -> list[str]:
    return _TOKEN_RE.findall(text.lower())


def _load_runbooks() -> list[dict]:
    documents = []
    for path in sorted(_RUNBOOK_DIR.glob("RB-*.md")):
        raw = path.read_text(encoding="utf-8")
        front, _, body = raw.partition("---\n")
        metadata = {}
        for line in front.replace("---", "").splitlines():
            if ":" in line:
                key, value = line.split(":", 1)
                metadata[key.strip()] = value.strip()
        title = metadata.get("title") or path.stem
        rid = metadata.get("id") or path.stem
        documents.append({"id": rid, "title": title, "body": body.strip()})
    return documents


_RUNBOOKS = _load_runbooks()


def search_runbooks(query: str, k: int = 3) -> list[dict]:
    """Search runbooks with a deterministic BM25-style lexical ranker."""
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
        tf = Counter(terms)
        dl = len(terms)
        score = 0.0
        for term in qterms:
            freq = tf[term]
            if not freq:
                continue
            idf = math.log(1 + (n - df[term] + 0.5) / (df[term] + 0.5))
            score += idf * (freq * 2.2) / (freq + 1.2 * (0.25 + 0.75 * dl / avgdl))
        # A title match is a strong, useful signal for short topic queries.
        title_terms = set(_tokens(doc["title"]))
        score += sum(0.8 for term in qterms if term in title_terms)
        snippet = doc["body"][:420]
        scored.append({"id": doc["id"], "title": doc["title"], "snippet": snippet, "score": float(score)})
    scored.sort(key=lambda item: (-item["score"], item["id"]))
    return scored[:limit]
