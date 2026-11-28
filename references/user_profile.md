# User Niche Profile

This file stores your permanent `linkedin-niche-radar` preferences so you are only onboarded once. On first run, replace every `{{...}}` placeholder below with your answers.

## Profile Settings

- **Core Niche Keywords (3 to 6 terms)**: {{CORE_NICHE_KEYWORDS}}
- **Target LinkedIn Audience**: {{TARGET_AUDIENCE}}
- **Monitored Communities and Platforms (3 to 5 sources, or "use defaults")**: {{MONITORED_PLATFORMS}}
- **Custom Banned Topics, Competitors, or Buzzwords (or "none")**: {{CUSTOM_BANNED_TOPICS}}

## How This File Is Used

1. Before running a radar scan, the skill checks whether any `{{...}}` placeholder remains above.
2. If placeholders remain, the skill asks 4 quick onboarding questions once, saves your answers here, and then runs your radar.
3. On every future run, the skill reads your saved profile directly and passes your core niche keywords to `scripts/validate_ideas_output.py --niche-terms "<comma-separated keywords>"`.
4. Edit this file any time you pivot your niche, audience, or monitored communities.
