# linkedin-niche-radar

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Agent Skills](https://img.shields.io/badge/Standard-agentskills.io-06B6D4.svg)](https://agentskills.io)
[![Python 3 stdlib](https://img.shields.io/badge/Python-3%20stdlib-3776AB.svg)](scripts/validate_ideas_output.py)
[![skills.sh](https://img.shields.io/badge/skills.sh-linkedin--niche--radar-111827.svg)](https://skills.sh/ameer-agent-dev/linkedin-niche-radar/linkedin-niche-radar)

An open [Agent Skill](https://agentskills.io) (`v2.0.0`) for **48-hour LinkedIn niche research** and **3-style hook mining** across Claude Code, Codex, Gemini CLI, OpenCode, and other [skills.sh](https://skills.sh) clients.

## Why This Skill Exists

Prompt-only ideation tools routinely recycle weeks-old threads, invent fake first-person metrics, and drift into generic mindset listicles. `linkedin-niche-radar` pairs a strict 48-hour (`D0` / `D-1`) web research workflow with a deterministic Python 3 stdlib validator (`scripts/validate_ideas_output.py`) that enforces exact structure, niche-term depth quotas, hook diversity, lowercase entity hygiene, and zero prose dashes before output is returned.

## One-Command Install

```bash
npx skills add ameer-agent-dev/linkedin-niche-radar
```

Manual install paths (copy the repository folder into your client's skills directory):

- **Claude Code**: `~/.claude/skills/linkedin-niche-radar`
- **Codex**: `~/.codex/skills/linkedin-niche-radar`
- **Gemini CLI**: `~/.gemini/skills/linkedin-niche-radar`
- **OpenCode**: `~/.config/opencode/skills/linkedin-niche-radar`

## 30-Second First-Run Onboarding (Works for Any Niche)

This skill ships with zero hardcoded personal data. On your first run, if `references/user_profile.md` still contains `{{...}}` placeholders, your agent asks 4 quick questions once and saves your answers locally so every future run adapts to your domain:

1. What is your core niche / technical stack or domain (3 to 6 keywords)?
2. Who is your target LinkedIn audience (e.g., B2B founders, engineering managers, marketers)?
3. Which 3 to 5 niche communities/platforms should we monitor (or reply `"use defaults"`)?
4. Any specific topics, competitors, or buzzwords you want permanently banned?

## Trigger Phrases & When Not to Use

**Trigger phrases:**

- `"Use linkedin-niche-radar"`
- `"Run my daily LinkedIn niche radar"`
- `"Give me 5 fresh LinkedIn post ideas from today and yesterday"`

**When Not to Use:**

- Do not use for writing full LinkedIn posts or drafting comments (use `linkedin-post-engine` or `linkedin-comment-engine`).
- Do not use for researching news older than 48 hours or scraping/automating live LinkedIn accounts.

## What's Inside

```text
linkedin-niche-radar/
├── SKILL.md
├── LICENSE
├── .gitignore
├── README.md
├── references/
│   ├── banned_topics.md
│   ├── hook_styles.md
│   ├── niche_sources.md
│   └── user_profile.md
└── scripts/
    └── validate_ideas_output.py
```

Verified CLI usage (`python3 scripts/validate_ideas_output.py --help`):

```bash
# Show all supported flags
python3 scripts/validate_ideas_output.py --help

# Validate candidate ideas against today's 48-hour window
python3 scripts/validate_ideas_output.py --today 2026-11-27 --file candidate_ideas.txt

# Enforce custom niche keywords and minimum niche-depth quota, emitting JSON
python3 scripts/validate_ideas_output.py --today 2026-11-27 --niche-terms "kubernetes,terraform,sre,devops" --min-niche 3 --file candidate_ideas.txt --json
```

Supported flags verified from `--help`: `--file`, `--niche-terms`, `--min-niche` (`--min-agentic`), `--today`, and `--json`.

## Synthetic Walkthrough

*Synthetic example (invented threads and dates for format illustration):*

**Input:**

```text
Run my daily LinkedIn niche radar (date window: 2026-11-26 to 2026-11-27)
```

**Validated Output (Idea 1 of 5):**

```text
Idea 1
Post Topic: Why mcp server tool bloat quietly degrades claude agent accuracy
Post Angle: A live thread on reddit r/mcp from today compared 40 exposed tools against 6 scoped tools and measured a sharp drop in tool selection accuracy. Breaking down how tool pruning cuts latency and token waste gives technical managers a fix they can deploy this week.
Hook Ideas:
• Exposing every api endpoint to an AI agent through mcp is an architecture bug, not a feature.
• A reddit r/mcp thread today measured a sharp accuracy drop comparing 40 exposed tools against 6 scoped tools.
• Why do teams keep blaming the model when their mcp server exposes dozens of unused tools?
```

## Part of the Open-Source LinkedIn Agent Skills Suite

| # | Skill | Role in Workflow | Install |
| :--- | :--- | :--- | :--- |
| 1 | [linkedin-niche-radar](https://github.com/ameer-agent-dev/linkedin-niche-radar) | 48-hour niche research & 3-style hook mining | `npx skills add ameer-agent-dev/linkedin-niche-radar` |
| 2 | [linkedin-post-engine](https://github.com/ameer-agent-dev/linkedin-post-engine) | Humanized posts, First Comments & C2PA-free visuals | `npx skills add ameer-agent-dev/linkedin-post-engine` |
| 3 | [linkedin-comment-engine](https://github.com/ameer-agent-dev/linkedin-comment-engine) | 6 proof-of-reading comments routed by post type | `npx skills add ameer-agent-dev/linkedin-comment-engine` |
| 4 | [linkedin-visual-studio](https://github.com/ameer-agent-dev/linkedin-visual-studio) | Deterministic PDF carousels & vector/metric cards | `npx skills add ameer-agent-dev/linkedin-visual-studio` |
| 5 | [linkedin-github-storyteller](https://github.com/ameer-agent-dev/linkedin-github-storyteller) | Commit-verified build-in-public LinkedIn posts | `npx skills add ameer-agent-dev/linkedin-github-storyteller` |
| 6 | [linkedin-dm-dossier](https://github.com/ameer-agent-dev/linkedin-dm-dossier) | 30-second ICP lead dossier & 3 warm DMs under 45 words | `npx skills add ameer-agent-dev/linkedin-dm-dossier` |
| 7 | [linkedin-analytics-loop](https://github.com/ameer-agent-dev/linkedin-analytics-loop) | Dwell-time/save analytics & git-apply voice patches | `npx skills add ameer-agent-dev/linkedin-analytics-loop` |

## Maintainer & License

Built and open-sourced by [Ameer Hamza](https://github.com/ameer-agent-dev) (AI Automation and Agentic AI Builder) under the [MIT License](LICENSE).
