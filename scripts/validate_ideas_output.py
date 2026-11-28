#!/usr/bin/env python3
"""Deterministic validator for linkedin-niche-radar raw copy-paste output.

Enforces:
- Zero text before Idea 1 and zero text after Idea 5
- Exact count of 5 ideas (Idea 1 through Idea 5) with single blank line separation
- Exact required fields: Post Topic:, Post Angle:, Hook Ideas:, and 3 Unicode bullet hooks
- Source platform mention and 48-hour recency cue (with --today defaulting to date.today() for D0/D-1 ISO date validation)
- Hook diversity (distinct non-duplicate hooks, no style labels, no repeated styles/openers)
- Zero banned phrases, generic titles, inflected AI-slop stems, or legacy marketplace terms
- Zero Markdown formatting, zero Unicode/prose dashes, and zero raw HTML entities
- Lowercase tool/company/platform names (with sentence-initial 'Make' exemption) and uppercase AI
- Mandatory niche depth quota:
  - When --niche-terms is provided: >= 2 distinct user-supplied niche terms per qualifying idea (or >= 1 if only 1 term is supplied)
  - When --niche-terms is omitted: >= 1 core default niche term + >= 1 other distinct tech/reliability term per qualifying idea
"""

from __future__ import annotations

import argparse
from datetime import date, timedelta
import json
import re
import sys
from pathlib import Path

BANNED_PHRASES = [
    "5 tips for automation",
    "why ai is changing work",
    "the future of work",
    "the future of ai",
    "consistency is key",
    "top 10 ai tools",
    "top 5 ai tools",
    "how to get started with ai",
    "will ai replace developers",
    "prompts every founder needs",
    "10x my productivity",
    "moreover",
    "furthermore",
    "whereas",
    "it is worth noting",
    "as someone who",
    "in today's world",
    "in today's fast-paced",
    "i am excited to share",
    "let's dive in",
    "thoughts?",
    "agree?",
    "here's the truth",
    "nobody is talking about this",
    "upwork",
    "fiverr",
    "freelancer.com",
    "toptal",
    "peopleperhour",
    "bidding on projects",
    "freelance marketplace",
]

# Inflected banned AI-slop stems (matched after normalize_text().lower()).
BANNED_STEM_PATTERNS = [
    ("leverage*", re.compile(r"(?<!\w)leverag(?:e|ed|ing|es)(?!\w)")),
    ("unlock*", re.compile(r"(?<!\w)unlock(?:s|ed|ing)?(?!\w)")),
    ("delve*", re.compile(r"(?<!\w)delv(?:e|ed|ing|es)(?!\w)")),
    ("elevate*", re.compile(r"(?<!\w)elevat(?:e|ed|ing|es)(?!\w)")),
    ("empower*", re.compile(r"(?<!\w)empower(?:s|ed|ing)?(?!\w)")),
    ("transformative*", re.compile(r"(?<!\w)transformative(?:ly)?(?!\w)")),
    ("seamless*", re.compile(r"(?<!\w)seamless(?:ly)?(?!\w)")),
    ("robust*", re.compile(r"(?<!\w)robust(?:ly|ness)?(?!\w)")),
    ("synergy*", re.compile(r"(?<!\w)synerg(?:y|ies|istic)(?!\w)")),
    ("game-changer*", re.compile(r"(?<!\w)game[- ]changers?(?!\w)")),
    ("cutting-edge", re.compile(r"(?<!\w)cutting[- ]edge(?!\w)")),
    ("groundbreaking*", re.compile(r"(?<!\w)groundbreaking(?:ly)?(?!\w)")),
    ("crucial*", re.compile(r"(?<!\w)crucial(?:ly)?(?!\w)")),
    ("landscape*", re.compile(r"(?<!\w)landscapes?(?!\w)")),
    ("tapestry*", re.compile(r"(?<!\w)tapestr(?:y|ies)(?!\w)")),
]

# Unified 24 lowercase tool/company/platform names plus 'hacker news' (1-to-1 with Hard Rule 6).
LOWERCASE_TOOLS = [
    "n8n",
    "claude",
    "gemini",
    "chatgpt",
    "openclaw",
    "hermes",
    "python",
    "github",
    "mcp",
    "docker",
    "slack",
    "notion",
    "cursor",
    "langchain",
    "make",
    "zapier",
    "openai",
    "anthropic",
    "linkedin",
    "reddit",
    "shopify",
    "stripe",
    "woocommerce",
    "terraform",
    "hacker news",
]

SOURCE_PLATFORM_PATTERNS = [
    r"\breddit\b",
    r"\br/[a-z0-9_]+\b",
    r"\bcommunity\.n8n\.io\b",
    r"\bn8n community\b",
    r"\bhacker news\b",
    r"\blobste\.rs\b",
    r"\blobsters\b",
    r"\bgithub\b",
    r"\bdev\.to\b",
    r"\bindie hackers\b",
    r"\bproduct hunt\b",
    r"\blinkedin\b",
    r"\bx\.com\b",
    r"\bon x\b",
    r"\bx/twitter\b",
    r"\btwitter\b",
    r"\bbluesky\b",
    r"\bbsky\.app\b",
    r"\bsubstack\b",
    r"\bmedium\b",
    r"\bstack overflow\b",
    r"\bstackoverflow\b",
    r"\bdiscord\b",
    r"\bdiscourse\b",
    r"\byoutube\b",
    r"\bthreads\b",
]

RELATIVE_RECENCY_PATTERNS = [
    r"\btoday\b",
    r"\byesterday\b",
    r"\blast 24 hours\b",
    r"\bpast 24 hours\b",
    r"\blast 48 hours\b",
    r"\bpast 48 hours\b",
]

ISO_DATE_RE = re.compile(r"\b(\d{4}-\d{2}-\d{2})\b")

# Core default niche concepts (used when --niche-terms is not provided):
# each qualifying idea must match at least 1 of these PLUS at least 1 other
# distinct concept from DEFAULT_NICHE_CONCEPTS.
CORE_DEFAULT_CONCEPTS = {
    "agentic",
    "mcp",
    "openclaw",
    "hermes",
    "claude_code",
    "guardrail",
    "eval",
    "llm",
    "rag",
    "automation",
    "workflow",
    "pipeline",
    "devops",
    "sre",
    "kubernetes",
    "terraform",
    "observability",
    "saas",
}

# Broad AI/tech/builder default concepts (used when --niche-terms is omitted).
DEFAULT_NICHE_CONCEPTS = [
    ("agentic", re.compile(r"(?<!\w)(?:agent|agents|agentic)(?!\w)")),
    ("mcp", re.compile(r"(?<!\w)mcp(?!\w)")),
    ("openclaw", re.compile(r"(?<!\w)openclaw(?!\w)")),
    ("hermes", re.compile(r"(?<!\w)hermes(?!\w)")),
    ("claude_code", re.compile(r"(?<!\w)claude code(?!\w)")),
    ("claude", re.compile(r"(?<!\w)claude(?!\w)")),
    ("n8n", re.compile(r"(?<!\w)n8n(?!\w)")),
    ("python", re.compile(r"(?<!\w)python(?!\w)")),
    ("docker", re.compile(r"(?<!\w)docker(?!\w)")),
    ("guardrail", re.compile(r"(?<!\w)guardrails?(?!\w)")),
    ("eval", re.compile(r"(?<!\w)evals?(?!\w)")),
    ("llm", re.compile(r"(?<!\w)llms?(?!\w)")),
    ("rag", re.compile(r"(?<!\w)rag(?!\w)")),
    ("self_hosted", re.compile(r"(?<!\w)self[- ]hosted(?!\w)")),
    ("reliability", re.compile(r"(?<!\w)reliability(?!\w)")),
    ("retry", re.compile(r"(?<!\w)retr(?:y|ies)(?!\w)")),
    ("idempotency", re.compile(r"(?<!\w)idempotency(?!\w)")),
    ("dead_letter", re.compile(r"(?<!\w)dead[- ]letter(?!\w)")),
    ("queue_mode", re.compile(r"(?<!\w)queue mode(?!\w)")),
    ("webhook", re.compile(r"(?<!\w)webhooks?(?!\w)")),
    ("subworkflow", re.compile(r"(?<!\w)subworkflows?(?!\w)")),
    ("hallucination", re.compile(r"(?<!\w)hallucinations?(?!\w)")),
    ("drift", re.compile(r"(?<!\w)drift(?!\w)")),
    ("token_expiry", re.compile(r"(?<!\w)token expiry(?!\w)")),
    ("oauth", re.compile(r"(?<!\w)oauth(?!\w)")),
    ("handoff", re.compile(r"(?<!\w)handoff(?!\w)")),
    ("orchestration", re.compile(r"(?<!\w)orchestration(?!\w)")),
    ("automation", re.compile(r"(?<!\w)automations?(?!\w)")),
    ("workflow", re.compile(r"(?<!\w)workflows?(?!\w)")),
    ("pipeline", re.compile(r"(?<!\w)pipelines?(?!\w)")),
    ("devops", re.compile(r"(?<!\w)devops(?!\w)")),
    ("sre", re.compile(r"(?<!\w)sres?(?!\w)")),
    ("kubernetes", re.compile(r"(?<!\w)(?:kubernetes|k8s)(?!\w)")),
    ("terraform", re.compile(r"(?<!\w)terraform(?!\w)")),
    ("observability", re.compile(r"(?<!\w)observability(?!\w)")),
    ("saas", re.compile(r"(?<!\w)saas(?!\w)")),
    ("latency", re.compile(r"(?<!\w)latency(?!\w)")),
    ("benchmark", re.compile(r"(?<!\w)benchmarks?(?!\w)")),
    ("schema", re.compile(r"(?<!\w)schemas?(?!\w)")),
]

HOOK_STYLE_LABEL_RE = re.compile(
    r"^(bold claim|specific number|uncomfortable truth|punchy statement|"
    r"stinging question|one-line story|shared frustration)\s*:",
    re.IGNORECASE,
)

# Full Unicode dash class + double hyphen
PROSE_DASH_PATTERNS = [
    ("\u2013", "en-dash (U+2013)"),
    ("\u2014", "em-dash (U+2014)"),
    ("\u2015", "horizontal bar dash (U+2015)"),
    ("\u2212", "minus sign dash (U+2212)"),
    ("--", "double hyphen"),
]

HTML_ENTITY_RE = re.compile(r"&(?:[a-zA-Z]{2,12}|#\d{2,6}|#x[0-9a-fA-F]{2,6});")

MARKDOWN_PATTERNS = [
    (re.compile(r"\*\*"), "Markdown bold (**)"),
    (re.compile(r"(?<!\w)\*[^*\n]+\*(?!\w)"), "Markdown italic (*)"),
    (re.compile(r"(?m)^#{1,6}\s+"), "Markdown heading (#)"),
    (re.compile(r"`"), "Markdown backtick"),
    (re.compile(r"\[[^\]]+\]\([^)]+\)"), "Markdown link"),
]


def normalize_text(text: str) -> str:
    """Normalize curly quotes/apostrophes and collapse repeated whitespace."""
    normalized = (
        text.replace("\u2019", "'")
        .replace("\u2018", "'")
        .replace("\u201c", '"')
        .replace("\u201d", '"')
    )
    return re.sub(r"\s+", " ", normalized).strip()


def parse_niche_terms(niche_terms_raw: str | None) -> list[tuple[str, re.Pattern]]:
    """Parse optional comma-separated --niche-terms into compiled regex patterns."""
    if not niche_terms_raw:
        return []
    seen: set[str] = set()
    compiled: list[tuple[str, re.Pattern]] = []
    for raw in niche_terms_raw.split(","):
        term = normalize_text(raw).lower()
        if not term or term in seen:
            continue
        seen.add(term)
        # Allow optional plural 's' for simple alphabetic single-word terms of length >= 3
        if re.fullmatch(r"[a-z]{3,}", term) and not term.endswith("s"):
            pat = re.compile(rf"(?<!\w){re.escape(term)}s?(?!\w)")
        else:
            pat = re.compile(rf"(?<!\w){re.escape(term)}(?!\w)")
        compiled.append((term, pat))
    return compiled


def classify_hook_style(hook: str) -> str:
    """Heuristically classify a hook into one of the 7 allowed styles."""
    text = normalize_text(hook)
    lower = text.lower()
    words = text.split()

    if text.endswith("?"):
        return "stinging_question"
    if re.search(
        r"\b(yesterday|last night|last week|this morning|watched|traced|tracked)\b",
        lower,
    ):
        return "one_line_story"
    if re.search(
        r"\b(every [a-z]+ (builder|team|engineer|founder|monday|operator|on-call)|every (builder|sre|engineer|founder)|nothing drains|knows the panic|tired of|hate when|frustrat)\b",
        lower,
    ):
        return "shared_frustration"
    if len(words) <= 10 and not re.search(r"\d", text):
        return "punchy_statement"
    if re.search(r"\$\d+|\b\d[\d,\.]*\b", text):
        return "specific_number"
    if re.search(
        r"\b(only as reliable|until|quietly|paying twice|fail in production|never|not ready|kill more)\b",
        lower,
    ):
        return "uncomfortable_truth"
    return "bold_claim"


def count_sentences(text: str) -> int:
    """Count sentences while ignoring dots inside domain names."""
    cleaned = re.sub(r"\b[a-z0-9-]+(?:\.[a-z0-9-]+)+\b", "DOMAIN", text, flags=re.IGNORECASE)
    return len([s for s in re.split(r"[.!?]+", cleaned) if s.strip()])


def check_text_hygiene(text: str, location: str, errors: list[str]) -> None:
    """Validate copy-paste hygiene on a text snippet."""
    norm = normalize_text(text)

    for char, label in PROSE_DASH_PATTERNS:
        if char in norm:
            errors.append(f"{location}: contains forbidden {label}.")

    if re.search(r"(?:\s-\s|\s-$|^\s*-\s+)", norm):
        errors.append(f"{location}: contains forbidden prose hyphen or dash bullet.")

    html_match = HTML_ENTITY_RE.search(norm)
    if html_match:
        errors.append(f"{location}: contains forbidden raw HTML entity '{html_match.group(0)}'.")

    for pattern, label in MARKDOWN_PATTERNS:
        if pattern.search(norm):
            errors.append(f"{location}: contains forbidden {label}.")

    # Uppercase AI check (ignore subreddit names like r/AIAgents or r/ai_agents)
    cleaned_for_ai = re.sub(r"\br/[A-Za-z0-9_]+\b", "", norm)
    for match in re.finditer(r"\b(ai|Ai)\b", cleaned_for_ai):
        errors.append(
            f"{location}: '{match.group(0)}' must be uppercase 'AI'."
        )

    # Lowercase tool/company/platform name check
    for entity in LOWERCASE_TOOLS:
        pattern = re.compile(rf"\b{re.escape(entity)}\b", re.IGNORECASE)
        for match in pattern.finditer(norm):
            found = match.group(0)
            if found != entity:
                # Exempt sentence-initial "Make" (common English verb) unless followed by ".com"
                if entity == "make" and found == "Make":
                    before = norm[: match.start()]
                    after = norm[match.end() :]
                    is_sentence_initial = (
                        before.strip() == ""
                        or bool(re.search(r"[.!?]\s+$", before))
                    )
                    is_make_dot_com = bool(re.match(r"^\.com\b", after, re.IGNORECASE))
                    if is_sentence_initial and not is_make_dot_com:
                        continue
                errors.append(
                    f"{location}: entity '{found}' must be lowercase '{entity}'."
                )

    # Banned phrases and inflected stems check
    lower = norm.lower()
    for phrase in BANNED_PHRASES:
        if re.search(rf"(?<!\w){re.escape(phrase)}(?!\w)", lower):
            errors.append(f"{location}: contains banned phrase '{phrase}'.")

    for stem_label, stem_re in BANNED_STEM_PATTERNS:
        match = stem_re.search(lower)
        if match:
            errors.append(
                f"{location}: contains banned vocabulary '{match.group(0)}' (rule: {stem_label})."
            )


def check_post_angle_dates(
    angle_val: str,
    loc: str,
    today_date: date,
    errors: list[str],
) -> bool:
    """Validate any ISO dates in Post Angle against D0/D-1 and return whether an in-window ISO date was found."""
    iso_matches = ISO_DATE_RE.findall(angle_val)
    has_valid_iso_recency = False

    d0 = today_date
    d1 = today_date - timedelta(days=1)

    for ds in iso_matches:
        try:
            parsed = date.fromisoformat(ds)
        except ValueError:
            errors.append(f"{loc}: Post Angle contains invalid ISO date '{ds}'.")
            continue

        if parsed in (d0, d1):
            has_valid_iso_recency = True
        else:
            errors.append(
                f"{loc}: Post Angle date '{ds}' is outside the 48-hour window (allowed: {d1.isoformat()} or {d0.isoformat()})."
            )

    return has_valid_iso_recency


def count_niche_terms(
    combined_lower: str,
    custom_patterns: list[tuple[str, re.Pattern]],
) -> tuple[list[str], bool]:
    """Return distinct matched niche concept names and whether the idea qualifies."""
    if custom_patterns:
        matched = [name for name, pat in custom_patterns if pat.search(combined_lower)]
        required_hits = 1 if len(custom_patterns) == 1 else 2
        return matched, len(matched) >= required_hits

    matched: list[str] = []
    for name, pattern in DEFAULT_NICHE_CONCEPTS:
        if pattern.search(combined_lower):
            matched.append(name)
    # Prevent 'claude code' from double-counting with 'claude'
    if "claude_code" in matched and "claude" in matched:
        matched.remove("claude")
    has_core = any(term in CORE_DEFAULT_CONCEPTS for term in matched)
    return matched, (has_core and len(matched) >= 2)


def validate_output(
    raw_text: str,
    min_niche: int = 3,
    today: str | None = None,
    niche_terms: str | None = None,
) -> dict:
    """Validate raw linkedin-niche-radar output and return structured results."""
    errors: list[str] = []
    warnings: list[str] = []
    custom_patterns = parse_niche_terms(niche_terms)
    niche_mode = "custom" if custom_patterns else "default"

    if today is None:
        today_date = date.today()
    else:
        try:
            today_date = date.fromisoformat(today)
        except ValueError:
            return {
                "valid": False,
                "idea_count": 0,
                "niche_count": 0,
                "agentic_count": 0,
                "niche_mode": niche_mode,
                "errors": [f"Invalid --today date '{today}'. Expected YYYY-MM-DD."],
                "warnings": [],
            }

    text = raw_text.replace("\r\n", "\n").strip("\n")
    if not text.strip():
        return {
            "valid": False,
            "idea_count": 0,
            "niche_count": 0,
            "agentic_count": 0,
            "niche_mode": niche_mode,
            "errors": ["Input is empty."],
            "warnings": [],
        }

    # Global intro/outro checks
    lines = text.split("\n")
    if lines[0].strip() != "Idea 1":
        errors.append(
            f"Line 1: output must start immediately with 'Idea 1' (found '{lines[0][:40]}')."
        )
    if not lines[-1].startswith("\u2022 "):
        errors.append(
            "Last line: output must end immediately with Idea 5's third '\u2022 ' hook (zero outro allowed)."
        )

    # Split into blocks separated by blank lines
    blocks = re.split(r"\n{2,}", text)
    if len(blocks) != 5:
        errors.append(f"Expected exactly 5 idea blocks, found {len(blocks)}.")

    # Enforce single blank line between blocks
    if "\n\n\n" in text:
        errors.append("Use exactly one blank line between idea blocks (found multiple blank lines).")

    niche_count = 0
    idea_summaries = []

    for idx, block in enumerate(blocks, start=1):
        loc = f"Idea {idx}"
        block_lines = [ln for ln in block.split("\n") if ln != ""]
        if len(block_lines) < 7:
            errors.append(
                f"{loc}: expected 7 lines (Idea header, Post Topic, Post Angle, Hook Ideas, 3 hooks), found {len(block_lines)}."
            )
            continue

        header = block_lines[0].strip()
        if header != f"Idea {idx}":
            errors.append(f"{loc}: expected header 'Idea {idx}', found '{header}'.")

        topic_line = block_lines[1]
        if not topic_line.startswith("Post Topic: "):
            errors.append(f"{loc}: line 2 must start with 'Post Topic: '.")
        topic_val = topic_line[len("Post Topic: ") :].strip() if topic_line.startswith("Post Topic: ") else ""
        if not topic_val:
            errors.append(f"{loc}: Post Topic is empty.")

        angle_line = block_lines[2]
        if not angle_line.startswith("Post Angle: "):
            errors.append(f"{loc}: line 3 must start with 'Post Angle: '.")
        angle_val = angle_line[len("Post Angle: ") :].strip() if angle_line.startswith("Post Angle: ") else ""
        if not angle_val:
            errors.append(f"{loc}: Post Angle is empty.")
        else:
            angle_lower = normalize_text(angle_val).lower()
            has_source = any(
                re.search(pat, angle_lower) for pat in SOURCE_PLATFORM_PATTERNS
            )
            if not has_source:
                errors.append(
                    f"{loc}: Post Angle must name a real niche source platform (e.g., reddit, github, hacker news, dev.to, substack, x.com, on x)."
                )
            has_iso_recency = check_post_angle_dates(angle_val, loc, today_date, errors)
            has_rel_recency = any(
                re.search(pat, angle_lower) for pat in RELATIVE_RECENCY_PATTERNS
            )
            if not (has_rel_recency or has_iso_recency):
                errors.append(
                    f"{loc}: Post Angle must state a 48-hour recency cue ('today', 'yesterday', or an in-window ISO date)."
                )
            sentence_count = count_sentences(angle_val)
            if sentence_count > 3:
                warnings.append(
                    f"{loc}: Post Angle has {sentence_count} sentences (target 1 to 2 sentences)."
                )

        hooks_header = block_lines[3].strip()
        if hooks_header != "Hook Ideas:":
            errors.append(f"{loc}: line 4 must be exactly 'Hook Ideas:', found '{hooks_header}'.")

        hook_lines = block_lines[4:]
        if len(hook_lines) != 3:
            errors.append(f"{loc}: expected exactly 3 hook bullets, found {len(hook_lines)}.")

        hooks_text: list[str] = []
        hook_styles: list[str] = []
        hook_openers: list[str] = []

        for h_idx, h_line in enumerate(hook_lines, start=1):
            h_loc = f"{loc} Hook {h_idx}"
            if not h_line.startswith("\u2022 "):
                errors.append(f"{h_loc}: must start with Unicode bullet '\u2022 '.")
                continue
            h_body = h_line[2:].strip()
            if not h_body:
                errors.append(f"{h_loc}: hook text is empty.")
                continue
            if HOOK_STYLE_LABEL_RE.match(h_body):
                errors.append(f"{h_loc}: do not print hook style labels in output.")
            check_text_hygiene(h_body, h_loc, errors)
            norm_h = normalize_text(h_body).lower()
            hooks_text.append(norm_h)
            hook_styles.append(classify_hook_style(h_body))
            opener = " ".join(norm_h.split()[:3])
            hook_openers.append(opener)

        # Check hook diversity within the idea
        if len(hooks_text) == 3:
            if len(set(hooks_text)) < 3:
                errors.append(f"{loc}: duplicate hooks detected.")
            if len(set(hook_openers)) < 3:
                errors.append(f"{loc}: hooks share identical 3-word openers; vary structure.")
            if hook_styles.count("stinging_question") > 1:
                errors.append(f"{loc}: multiple stinging question hooks detected; use 3 distinct styles.")
            if len(set(hook_styles)) < 3:
                errors.append(
                    f"{loc}: hooks must use 3 distinct styles (detected styles: {', '.join(hook_styles)})."
                )

        # Hygiene on topic and angle
        check_text_hygiene(topic_val, f"{loc} Post Topic", errors)
        check_text_hygiene(angle_val, f"{loc} Post Angle", errors)

        # Niche depth quota check
        combined_lower = normalize_text(f"{topic_val} {angle_val} {' '.join(hooks_text)}").lower()
        matched_terms, is_niche_qualified = count_niche_terms(combined_lower, custom_patterns)
        if is_niche_qualified:
            niche_count += 1

        idea_summaries.append(
            {
                "idea": idx,
                "niche_qualified": is_niche_qualified,
                "matched_niche_terms": matched_terms,
                "detected_hook_styles": hook_styles,
            }
        )

    if len(blocks) == 5 and niche_count < min_niche:
        if custom_patterns:
            errors.append(
                f"Niche quota failed: only {niche_count}/5 ideas matched enough terms from --niche-terms (minimum required: {min_niche})."
            )
        else:
            errors.append(
                f"Niche quota failed: only {niche_count}/5 ideas have at least 1 core niche term plus 1 other distinct tech/reliability term (minimum required: {min_niche})."
            )

    return {
        "valid": len(errors) == 0,
        "idea_count": len(blocks),
        "niche_count": niche_count,
        "agentic_count": niche_count,
        "niche_mode": niche_mode,
        "ideas": idea_summaries,
        "errors": errors,
        "warnings": warnings,
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Validate linkedin-niche-radar copy-paste plain-text output."
    )
    parser.add_argument(
        "--file",
        type=str,
        default="-",
        help="Path to the candidate output text file, or '-' to read from stdin (default: '-').",
    )
    parser.add_argument(
        "--niche-terms",
        type=str,
        default=None,
        help="Optional comma-separated niche keywords (e.g., 'kubernetes,terraform,sre,devops,incident,observability'). Falls back to broad AI/tech/builder defaults when omitted.",
    )
    parser.add_argument(
        "--min-niche",
        "--min-agentic",
        dest="min_niche",
        type=int,
        default=3,
        help="Minimum number of ideas meeting the niche depth quota (default: 3).",
    )
    parser.add_argument(
        "--today",
        type=str,
        default=date.today().isoformat(),
        help="Reference date in YYYY-MM-DD format to enforce D0/D-1 ISO date freshness in Post Angle (default: today's local date).",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Print validation report as formatted JSON.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        date.fromisoformat(args.today)
    except ValueError:
        print(
            f"ERROR: Invalid --today date '{args.today}'. Expected YYYY-MM-DD.",
            file=sys.stderr,
        )
        return 2

    try:
        if args.file == "-":
            raw_text = sys.stdin.read()
        else:
            raw_text = Path(args.file).read_text(encoding="utf-8")
    except OSError as exc:
        print(f"ERROR: Could not read input: {exc}", file=sys.stderr)
        return 2

    report = validate_output(
        raw_text,
        min_niche=args.min_niche,
        today=args.today,
        niche_terms=args.niche_terms,
    )

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        status = "PASS" if report["valid"] else "FAIL"
        print(
            f"STATUS: {status} | Ideas: {report['idea_count']}/5 | Niche Quota ({report['niche_mode']}): {report['niche_count']}/{args.min_niche}"
        )
        for warning in report["warnings"]:
            print(f"WARNING: {warning}")
        for error in report["errors"]:
            print(f"ERROR: {error}")

    return 0 if report["valid"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
