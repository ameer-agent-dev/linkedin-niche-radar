# Banned Topics, Phrases, and Out-of-Scope Filters

## Contents

- [Instant Rejection Titles and Angles](#instant-rejection-titles-and-angles)
- [Out-of-Niche Rejections](#out-of-niche-rejections)
- [Banned AI-Slop Vocabulary and Formatting](#banned-ai-slop-vocabulary-and-formatting)
- [Custom and Safety Exclusions](#custom-and-safety-exclusions)
- [Weak-to-Strong Angle Rewrites](#weak-to-strong-angle-rewrites)

## Instant Rejection Titles and Angles

Discard any candidate idea that matches or paraphrases these generic patterns:

- `5 tips for automation` or any generic numbered tips listicle
- `why AI is changing work` or `AI is changing everything`
- `the future of work` or `the future of AI`
- `consistency is key` or generic creator mindset advice
- `top 10 AI tools` or recycled tool roundup lists
- `how to get started with AI` or beginner 101 explainers aimed at non-technical consumers
- `will AI replace developers` or generic fear-mongering debates
- `prompts every founder needs` or generic prompt-pack teasers
- `how I 10x my productivity` or vague hustle claims without a concrete technical mechanism

## Out-of-Niche Rejections

Reject any trending story outside the user's configured niche in `references/user_profile.md` (or the default AI, engineering, and B2B workflow niche), even if it went viral today:

- Mainstream tech celebrity drama, executive gossip, or social media feuds.
- Stock price moves, funding valuation rumors, or generic VC market commentary (unless the user's niche is explicitly fintech or investing).
- Consumer gadget launches, smartphone reviews, or gaming news (unless the user's niche explicitly covers them).
- General career advice, resume tips, or generic LinkedIn growth hacks.
- Broad philosophy or hype threads with zero practical engineering, operational, or domain application.
- Viral meme trends unrelated to the user's target audience and niche problems.

## Banned AI-Slop Vocabulary and Formatting

Never include any of these words, phrases, or formatting artifacts in `Post Topic:`, `Post Angle:`, or `Hook Ideas:`:

- Banned filler words: `delve`, `leverage`, `synergy`, `transformative`, `game changer`, `game-changer`, `unlock`, `elevate`, `empower`, `seamless`, `robust`, `cutting edge`, `cutting-edge`, `groundbreaking`, `landscape`, `tapestry`, `moreover`, `furthermore`, `whereas`, `crucial`.
- Banned openings and clichés: `it is worth noting`, `as someone who`, `in today's world`, `in today's fast-paced`, `I am excited to share`, `let's dive in`, `thoughts?`, `agree?`, `here's the truth`, `nobody is talking about this`.
- Banned formatting: Markdown bold (`**`), italics (`*`), headings (`#`), inline code backticks, Markdown links (`[label](url)`), dash bullets (`- `), em-dashes, en-dashes, double hyphens (`--`), spaced prose hyphens (` - `), or raw HTML entities (encoded ampersands, dashes, quotes, or non-breaking spaces).
- Capitalization violations: Capitalizing tracked tool or company names (`N8n`, `Claude`, `MCP`, `OpenClaw`, `Hermes`, `Python`, `GitHub`, `Docker`, `Reddit`, `LinkedIn`, `Terraform`, `Hacker News`) or lowercasing `AI` (`ai`, `Ai`).

## Custom and Safety Exclusions

1. Enforce every custom banned topic, competitor name, or buzzword saved in `references/user_profile.md`.
2. Never mention legacy freelance marketplaces (`upwork`, `fiverr`, `freelancer.com`, `toptal`, `peopleperhour`), bidding tactics, or proposal hacks unless the user's configured niche explicitly covers freelance marketplaces.
3. Never invent client results, personal benchmarks, or unverified claims.
4. Never suggest unsafe LinkedIn automation such as login-gated browser scraping, automated connection spam, or auto-DM bots.
5. Never fabricate thread timestamps, fake user quotes, or invented metrics.

## Weak-to-Strong Angle Rewrites

- Weak (Reject): `5 tips for better AI automation in 2026`
- Strong (Keep): `Why cutting an mcp server from [number from retrieved thread] tools to [number from retrieved thread] cuts claude routing errors by [number from retrieved thread]`

- Weak (Reject): `The future of work with AI agents`
- Strong (Keep): `Why self-hosted n8n queue mode stalls during webhook retry storms and how idempotency keys stop it`

- Weak (Reject): `Top 10 tools every automation builder needs`
- Strong (Keep): `When [number from retrieved thread] lines of python inside n8n beat an LLM agent node on cost and schema accuracy`
