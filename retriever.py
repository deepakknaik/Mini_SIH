"""
retriever.py — Multi-article Wikipedia context retrieval for the Hallucination Detector.

Fetches up to 3 Wikipedia articles and combines them so NLI has rich factual
context to spot contradictions.
"""

import re
import wikipediaapi

_wiki = wikipediaapi.Wikipedia(
    language="en",
    user_agent="HallucinationDetector/1.0 (local-research-tool)"
)

# ── Words that should NEVER become article titles ─────────────────────────────
_STOP_WORDS = {
    # Question words
    "who", "what", "when", "where", "why", "how", "which", "whose",
    # Auxiliaries / copulas
    "is", "was", "are", "were", "be", "been", "being",
    "do", "does", "did", "have", "has", "had",
    "can", "could", "will", "would", "should", "shall", "may", "might",
    # Generic action verbs (produce useless article titles)
    "invented", "invent", "invention", "discovered", "discover", "discovery",
    "created", "create", "creation", "founded", "found", "founder",
    "born", "died", "made", "make", "built", "build", "wrote", "write",
    "called", "named", "known", "used", "walk", "walked", "walking",
    "step", "stepped", "stepping", "land", "landed", "landing",
    "climb", "climbed", "climbing", "reach", "reached", "travel",
    "traveled", "enter", "entered", "visit", "visited", "went", "gone",
    "became", "become", "started", "start", "began", "begin",
    "said", "told", "asked", "answered", "won", "lost", "took", "given",
    # Adjectives / ordinals that produce noise
    "first", "last", "second", "third", "greatest", "best", "worst",
    "largest", "smallest", "oldest", "youngest", "highest", "lowest",
    # Articles / prepositions / conjunctions
    "the", "a", "an", "of", "in", "on", "at", "to", "for", "and",
    "or", "but", "by", "with", "from", "about", "into", "through",
    "during", "after", "before", "between", "over", "under",
    # Generic nouns
    "person", "people", "someone", "anyone", "thing", "things",
    "time", "year", "place", "name", "part", "world", "life", "way",
}

# ── Question-pattern → article title templates ────────────────────────────────
# {topic}       = primary topic word, capitalised  (e.g. "Moon")
# {topic_lower} = primary topic word, lowercase    (e.g. "moon")
_PATTERNS = [
    # "who invented / discovered / created X"
    (re.compile(r'\b(invent|discover|creat|found|develop)', re.I), [
        "Invention of the {topic_lower}",
        "History of the {topic_lower}",
        "Discovery of {topic_lower}",
        "{topic} inventor",
        "{topic}",
    ]),
    # "who was the first person to [verb] on / in X"
    (re.compile(r'\bfirst\b', re.I), [
        "{topic} landing",
        "{topic} mission",
        "{topic} exploration",
        "First {topic_lower} landing",
        "History of {topic_lower} exploration",
        "{topic}",
    ]),
    # "when did / was X"
    (re.compile(r'\bwhen\b', re.I), [
        "History of {topic_lower}",
        "Timeline of {topic_lower}",
        "{topic}",
    ]),
    # "where is / was X"
    (re.compile(r'\bwhere\b', re.I), [
        "{topic}",
        "{topic} location",
    ]),
    # "who is / was X" (biography questions)
    (re.compile(r'\bwho\b', re.I), [
        "{topic}",
        "History of {topic_lower}",
        "{topic} biography",
    ]),
]


def _fetch(title: str, max_chars: int) -> tuple[str, str] | tuple[None, None]:
    """Return (summary[:max_chars], page_title) or (None, None)."""
    page = _wiki.page(title.strip())
    if page.exists() and len(page.summary.strip()) > 50:
        return page.summary[:max_chars], page.title
    return None, None


def _topic_tokens(query: str) -> list[str]:
    """Return meaningful topic tokens from the query, longest first."""
    tokens = re.findall(r"[a-zA-Z']+", query.lower())
    return sorted(
        {t for t in tokens if t not in _STOP_WORDS and len(t) > 3},
        key=len, reverse=True,
    )


def _build_candidates(query: str) -> list[str]:
    """Build an ordered list of Wikipedia article title candidates."""
    candidates: list[str] = []
    topic_tokens = _topic_tokens(query)

    if not topic_tokens:
        return [query.strip("?. ")]

    # Pick primary topic = longest remaining token after stop-word removal
    primary      = topic_tokens[0]
    primary_cap  = primary.capitalize()
    primary_low  = primary.lower()

    # 1. Pattern-driven candidates (most targeted)
    for pattern, templates in _PATTERNS:
        if pattern.search(query):
            for tpl in templates:
                c = tpl.format(topic=primary_cap, topic_lower=primary_low)
                if c not in candidates:
                    candidates.append(c)

    # 2. Proper noun runs from the original query ("Alexander Graham Bell")
    proper_runs = re.findall(r'(?:[A-Z][a-z]+)(?:\s+[A-Z][a-z]+)*', query)
    for run in proper_runs:
        if run not in candidates:
            candidates.append(run)

    # 3. Secondary topic tokens
    for t in topic_tokens[1:]:
        cap = t.capitalize()
        if cap not in candidates:
            candidates.append(cap)

    # 4. Bigrams of topic tokens
    for i in range(len(topic_tokens) - 1):
        bigram = f"{topic_tokens[i].capitalize()} {topic_tokens[i+1].capitalize()}"
        if bigram not in candidates:
            candidates.append(bigram)

    # 5. Raw query as absolute last resort
    raw = query.strip("?. ")
    if raw not in candidates:
        candidates.append(raw)

    return candidates


def get_wikipedia_context(
    query: str,
    max_chars: int = 2000,
    max_articles: int = 3,
) -> tuple[str, str]:
    """
    Fetch and combine summaries from up to `max_articles` Wikipedia articles.

    Returns:
        (combined_context, pipe-separated source titles)
        combined_context is "" if nothing found.
    """
    per_article = max_chars // max_articles
    seen: set[str] = set()
    collected: list[tuple[str, str]] = []   # (summary, title)

    for candidate in _build_candidates(query):
        if len(collected) >= max_articles:
            break
        if not candidate.strip():
            continue
        summary, title = _fetch(candidate, per_article)
        if summary and title.lower() not in seen:
            seen.add(title.lower())
            collected.append((summary, title))

    if not collected:
        return "", "No Wikipedia source found"

    combined = "\n\n---\n\n".join(
        f"[Source: {title}]\n{summary}" for summary, title in collected
    )
    titles = " | ".join(t for _, t in collected)
    return combined, titles