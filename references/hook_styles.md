# Hook Styles and Diversity Rules

## Contents

- [Diversity Requirement](#diversity-requirement)
- [The 7 Allowed Hook Styles](#the-7-allowed-hook-styles)
- [Valid 3-Style Combinations](#valid-3-style-combinations)
- [Copy-Paste Hygiene for Hooks](#copy-paste-hygiene-for-hooks)

## Diversity Requirement

Every idea must provide exactly 3 hooks formatted with the Unicode bullet (`• `). The 3 hooks inside a single idea must use 3 DIFFERENT styles from the 7 styles below:

- Never repeat the same style twice inside one idea (for example, never write 2 stinging questions or 2 specific-number hooks under the same idea).
- Never print the style name as a label in the output (do not write `• Bold claim: ...`). Output the raw hook sentence directly after `• `.
- Keep each hook to 1 sharp sentence (ideally 8 to 20 words) that reads cleanly on a mobile LinkedIn feed.
- Enforce zero invented first-person claims or metrics: every number and anecdote must come strictly from the retrieved 48-hour thread or from explicit user-supplied notes and verified user profile facts.

## The 7 Allowed Hook Styles

### 1. Bold Claim

State a clear, defensible practitioner stance that challenges a common habit.

- Good: `Exposing every api endpoint to an AI agent through mcp is an architecture bug, not a feature.`
- Good: `Hybrid routing sends clean receipts locally and reserves claude for messy nested tables.`
- Bad: `AI automation is very important for modern businesses.` (Too vague, no stance.)

### 2. Specific Number

Anchor the hook in a concrete count, latency, dollar figure, error rate, or line count strictly from the retrieved 48-hour thread or explicit user-supplied notes and verified user profile facts. Never invent personal metrics.

- Good: `A reddit r/mcp thread today measured a sharp accuracy drop comparing 40 exposed tools against 6 scoped tools.`
- Good: `A reddit r/n8n thread showed builders spending $180 a month on LLM calls that 15 lines of python replace.`
- Bad: `5 tips to improve your AI workflows today.` (Generic listicle, banned.)
- Bad: `Cutting an mcp server from 38 tools down to 6 dropped our routing errors by half.` (Invented first-person metric not in the retrieved thread.)

### 3. Uncomfortable Truth

Name a failure mode or operational blind spot that builders, operators, or founders quietly ignore.

- Good: `Asking an LLM to grade its own invoice math is just paying twice for the same mistake.`
- Good: `Your unattended AI agent is only as reliable as its shortest oauth token lifespan.`
- Bad: `Here is an uncomfortable truth about AI.` (Meta-announcement filler.)

### 4. Punchy Statement

Deliver a short, direct 6 to 12 word declarative line with zero fluff.

- Good: `Stop shipping finance workflows with zero deterministic assertions.`
- Good: `Silent 401 errors kill more production automations than model hallucinations ever do.`
- Bad: `Consistency is key in automation.` (Banned cliché.)

### 5. Stinging Question

Ask a pointed, specific question that exposes a gap in the reader's current setup. Must end with `?`.

- Good: `Why do teams keep blaming the model when their mcp server exposes dozens of unused tools?`
- Good: `How many agent pipelines in production right now would survive a mid-run restart?`
- Bad: `What are your thoughts on AI agents?` (Generic engagement bait.)

### 6. One-Line Story

Open with a concrete, single-sentence incident or build moment strictly from the retrieved 48-hour thread (for example, `A builder on community.n8n.io yesterday watched...` or `A github issue yesterday traced...`) or from explicit user-supplied notes and verified user profile facts. Never invent personal debug stories.

- Good: `A builder on community.n8n.io yesterday watched a single retry storm stall a docker worker queue.`
- Good: `A github issue yesterday traced a missing handoff field breaking an openclaw and hermes chain mid-session.`
- Bad: `Yesterday I watched a single retry storm lock our docker worker.` (Invented first-person story not supplied by the user.)
- Bad: `I have always been passionate about building scalable AI systems.` (Not a concrete moment.)

### 7. Shared Frustration

Voice a recognizable operational headache that practitioners or leaders immediately nod at.

- Good: `Every automation builder knows the panic of opening n8n logs to find a wall of stalled executions.`
- Good: `Nothing drains an ops team faster than hunting a broken json key inside a wall of tangled nodes.`
- Bad: `Debugging workflows is hard sometimes.` (Too generic, lacks concrete detail.)

## Valid 3-Style Combinations

Rotate combinations across the 5 ideas so the full output feels varied and human:

- Idea 1: Bold Claim + Specific Number + Stinging Question
- Idea 2: Uncomfortable Truth + One-Line Story + Shared Frustration
- Idea 3: Uncomfortable Truth + Specific Number + Punchy Statement
- Idea 4: Bold Claim + One-Line Story + Stinging Question
- Idea 5: Uncomfortable Truth + Specific Number + Shared Frustration

## Copy-Paste Hygiene for Hooks

- Start each hook line with `• ` (Unicode `\u2022` plus one space).
- Keep tracked tool, platform, and company names lowercase (`n8n`, `claude`, `mcp`, `openclaw`, `hermes`, `python`, `github`, `docker`, `reddit`, `terraform`).
- Keep `AI` uppercase (`AI`, never `ai` or `Ai`).
- Never use Markdown bold, asterisks, backticks, prose dashes, or raw HTML entities inside hooks.
- Avoid placing digits inside a `Bold Claim` or `Uncomfortable Truth` hook when the same idea already has a `Specific Number` hook, or `scripts/validate_ideas_output.py` will classify both as `specific_number`.
