# geo-seo-claude

GEO-first, SEO-supported analysis tool for Claude Code. Optimizes websites for AI-powered search engines (ChatGPT, Claude, Perplexity, Gemini, Google AI Overviews) while maintaining traditional SEO foundations.

## Repository Purpose

A Claude Code skill bundle that lets users run GEO + SEO audits via `/geo` slash commands. One orchestrator skill routes commands to 14 specialized sub-skills; 5 parallel subagents execute concurrently during a full audit; 6 Python scripts provide deterministic scoring and data extraction; 6 JSON-LD templates provide Schema.org generation references.

## Structure

```
geo-seo-claude/
├── geo/                          # Main skill orchestrator
│   └── SKILL.md                  # Entry point — routes all /geo commands
├── skills/                       # 14 specialized sub-skills
│   ├── geo-audit/                # Full audit orchestration & composite scoring
│   ├── geo-citability/           # Passage-level AI citation readiness
│   ├── geo-crawlers/             # AI crawler access via robots.txt
│   ├── geo-llmstxt/              # llms.txt analysis & generation
│   ├── geo-brand-mentions/       # Brand presence on AI-cited platforms
│   ├── geo-platform-optimizer/   # Per-platform readiness (AIO, ChatGPT, Perplexity, Gemini, Copilot)
│   ├── geo-schema/               # JSON-LD detection, validation & generation
│   ├── geo-technical/            # Technical SEO with SSR emphasis
│   ├── geo-content/              # E-E-A-T content quality
│   ├── geo-report/               # Client-ready Markdown report
│   ├── geo-report-pdf/           # Professional PDF with charts (ReportLab)
│   ├── geo-prospect/             # CRM-lite prospect pipeline
│   ├── geo-proposal/             # Auto-generated client proposals
│   ├── geo-compare/              # Monthly delta reports
│   └── geo-update/               # Pull latest upstream updates
├── agents/                       # 5 parallel subagents (run during /geo audit)
│   ├── geo-ai-visibility.md      # Citability, crawlers, llms.txt, brand mentions
│   ├── geo-platform-analysis.md  # Platform-specific optimization
│   ├── geo-technical.md          # Technical SEO analysis
│   ├── geo-content.md            # Content & E-E-A-T analysis
│   └── geo-schema.md             # Schema markup analysis
├── scripts/                      # Python utility scripts
│   ├── fetch_page.py             # Page fetching, robots.txt, sitemap, content blocks
│   ├── citability_scorer.py      # Deterministic passage-level citability scoring
│   ├── brand_scanner.py          # Brand mention detection across platforms
│   ├── llmstxt_generator.py      # llms.txt validation & generation
│   ├── crm_dashboard.py          # Rich terminal CRM dashboard
│   └── webapp/                   # Flask web app (app.py + templates/)
├── schema/                       # JSON-LD generation reference templates
│   ├── organization.json
│   ├── local-business.json
│   ├── article-author.json
│   ├── product-ecommerce.json
│   ├── software-saas.json
│   └── website-searchaction.json
├── docs/                         # Extended documentation
│   ├── architecture.md
│   ├── commands-reference.md
│   ├── scoring-methodology.md
│   ├── skills-and-agents.md
│   ├── getting-started.md
│   └── faq.md
├── templates/                    # PDF report CSS & HTML templates
│   ├── geo-report-style.css
│   └── geo-report-template.html
├── examples/                     # Sample audit output files
├── tests/                        # Test files
├── white-label/                  # White-label brand config
├── requirements.txt              # Python dependencies
├── install.sh                    # macOS/Linux installer
├── install-win.sh                # Windows (Git Bash) installer
└── uninstall.sh                  # Uninstaller
```

## Commands

All commands are invoked inside Claude Code with the `/geo` prefix. The `geo/SKILL.md` orchestrator reads the first argument and delegates to the matching sub-skill.

| Command | Output File | Sub-skill |
|---------|-------------|-----------|
| `/geo audit <url>` | `GEO-AUDIT-REPORT.md` | geo-audit (dispatches 5 agents) |
| `/geo quick <url>` | Inline only | Orchestrator (lightweight pass) |
| `/geo citability <url>` | `GEO-CITABILITY-SCORE.md` | geo-citability |
| `/geo crawlers <url>` | `GEO-CRAWLER-ACCESS.md` | geo-crawlers |
| `/geo llmstxt <url>` | `GEO-LLMSTXT-*.md` or `llms.txt` | geo-llmstxt |
| `/geo brands <url>` | `GEO-BRAND-MENTIONS.md` | geo-brand-mentions |
| `/geo platforms <url>` | `GEO-PLATFORM-OPTIMIZATION.md` | geo-platform-optimizer |
| `/geo schema <url>` | `GEO-SCHEMA-REPORT.md` + JSON-LD | geo-schema |
| `/geo technical <url>` | `GEO-TECHNICAL-AUDIT.md` | geo-technical |
| `/geo content <url>` | `GEO-CONTENT-ANALYSIS.md` | geo-content |
| `/geo report <url>` | `GEO-CLIENT-REPORT.md` | geo-report |
| `/geo report-pdf <url>` | `GEO-REPORT-<brand>.pdf` | geo-report-pdf |
| `/geo prospect <cmd>` | Updates `~/.geo-prospects/` | geo-prospect |
| `/geo proposal <domain>` | `~/.geo-prospects/proposals/` | geo-proposal |
| `/geo compare <domain>` | `~/.geo-prospects/reports/` | geo-compare |
| `/geo update` | — | geo-update |

> **Known gap:** `/geo page <url>` is listed in `geo/SKILL.md`'s quick reference but has no `skills/geo-page/` implementation. Do not add this command without a corresponding sub-skill file.

## Full Audit Flow

When `/geo audit <url>` runs:

1. **Discovery (sequential)** — fetch homepage, detect business type (SaaS / Local / E-commerce / Publisher / Agency / Other), crawl sitemap up to 50 pages.
2. **Parallel analysis** — dispatch 5 subagents simultaneously via the Claude Code agent system:
   - `geo-ai-visibility` → citability, crawlers, llms.txt, brand mentions
   - `geo-platform-analysis` → per-platform readiness
   - `geo-technical` → SSR, crawlability, security, Core Web Vitals
   - `geo-content` → E-E-A-T, readability, topical authority
   - `geo-schema` → JSON-LD detection, validation, sameAs audit
3. **Synthesis (sequential)** — aggregate sub-scores into composite GEO Score, produce action plan.

## GEO Score

Composite 0–100 score from six weighted categories:

```
GEO_Score = (Citability * 0.25) + (Brand * 0.20) + (EEAT * 0.20)
          + (Technical * 0.15) + (Schema * 0.10) + (Platform * 0.10)
```

| Range | Rating |
|-------|--------|
| 90–100 | Excellent |
| 75–89 | Good |
| 60–74 | Fair |
| 40–59 | Poor |
| 0–39 | Critical |

The citability scorer (`scripts/citability_scorer.py`) and llms.txt validator (`scripts/llmstxt_generator.py`) are fully **deterministic**. The other category scores are produced by LLM subagents following documented rubrics and may vary slightly between runs.

## Python Scripts

Scripts live at `~/.claude/skills/geo/scripts/` after install. Their shebangs are patched by `install.sh` to reference the isolated venv at `~/.claude/skills/geo/.venv/bin/python3`.

| Script | Purpose |
|--------|---------|
| `fetch_page.py` | Fetches a URL; returns structured JSON with HTML, meta tags, headings, word count, JSON-LD, redirect chain, security headers, SSR assessment, robots.txt status, llms.txt presence, sitemap pages, and content blocks. Has CLI modes: `page`, `robots`, `llms`, `sitemap`, `blocks`, `full`. |
| `citability_scorer.py` | Scores passages on five dimensions: Answer Block Quality (30%), Self-Containment (25%), Structural Readability (20%), Statistical Density (15%), Uniqueness (10%). Optimal passage length is 134–167 words. |
| `brand_scanner.py` | Checks YouTube, Reddit, Wikipedia/Wikidata, LinkedIn and supplementary platforms. Uses the Wikipedia API directly (`en.wikipedia.org/w/api.php`) to avoid false negatives from web search. |
| `llmstxt_generator.py` | Validates an `llms.txt` file (completeness 40%, accuracy 35%, usefulness 25%) or generates one from the site's sitemap. |
| `crm_dashboard.py` | Rich terminal dashboard for the prospect pipeline (`pip install rich` required). |
| `webapp/app.py` | Flask web app for browsing audit data; uses Jinja2 templates in `webapp/templates/`. |

**Usage example:**
```bash
~/.claude/skills/geo/.venv/bin/python3 ~/.claude/skills/geo/scripts/fetch_page.py https://example.com full
```

## Schema Templates

All templates are in `schema/` and follow Schema.org JSON-LD. Placeholders use `YOUR_FIELD_NAME` convention. The `geo-schema` sub-skill uses these as generation references.

| Template | Use Case |
|----------|----------|
| `organization.json` | Any business site — includes `sameAs` for Wikipedia, Wikidata, LinkedIn, YouTube, GitHub, Crunchbase |
| `local-business.json` | Physical locations — extends Organization with address, geo coordinates, hours, service area |
| `article-author.json` | Blog/publisher pages — Article + Person with `speakable` for AI assistant readability |
| `product-ecommerce.json` | E-commerce — Product with Offer, AggregateRating, Review |
| `software-saas.json` | SaaS pages — SoftwareApplication with tiered pricing, G2/Capterra/ProductHunt `sameAs` |
| `website-searchaction.json` | Every homepage — WebSite + SearchAction for sitelinks search box |

**GEO-critical schemas:** Organization (with `sameAs`), Article + Author (Person), `speakable`, BreadcrumbList, WebSite + SearchAction.

**Deprecated/restricted — do not generate:**
- `HowTo` — removed from Google rich results September 2023
- `FAQPage` — restricted to government/health sites since August 2023
- `SpecialAnnouncement` — deprecated

## Installation

```bash
# macOS / Linux
./install.sh

# Windows (Git Bash only — not PowerShell/CMD)
./install-win.sh
```

**What the installer does:**
1. Copies `geo/` → `~/.claude/skills/geo/`
2. Copies `skills/geo-*/` → `~/.claude/skills/geo-*/`
3. Copies `agents/*.md` → `~/.claude/agents/`
4. Copies `scripts/`, `schema/` into `~/.claude/skills/geo/`
5. Creates an isolated venv at `~/.claude/skills/geo/.venv/` and installs `requirements.txt`
6. Rewrites script shebangs and skill/agent markdown to use the venv path
7. Optionally installs Playwright Chromium for screenshots

**Python dependencies (`requirements.txt`):**
```
beautifulsoup4, requests, lxml, playwright, Pillow, urllib3, validators, flask, rich
```

**PDF generation** (`/geo report-pdf`) requires `pandoc` and Google Chrome (Mac) *or* `reportlab` via `pip install reportlab` depending on which code path is active.

**Uninstall:**
```bash
./uninstall.sh
# Runtime data is NOT removed — delete manually:
rm -rf ~/.geo-prospects
```

## Runtime Data Storage

The CRM skills persist data outside the install directory:

```
~/.geo-prospects/
├── prospects.json          # Pipeline records (lead/qualified/proposal/won/lost)
├── audits/                 # Quick-audit snapshots per domain
├── proposals/              # Generated proposals: <domain>-proposal-<date>.md
└── reports/                # Monthly delta reports: <domain>-monthly-YYYY-MM.md
```

This directory survives uninstall. The uninstaller only removes `~/.claude/skills/geo`, `~/.claude/skills/geo-*`, and `~/.claude/agents/geo-*.md`.

## Development Workflow

### Adding or Modifying a Sub-skill

1. Sub-skills are markdown files in `skills/<skill-name>/SKILL.md`. Each file has YAML frontmatter (`name`, `description`, `when_to_use` or routing hint, `allowed-tools`).
2. The orchestrator in `geo/SKILL.md` is the command router — if you add a new sub-skill, add the corresponding `/geo <command>` entry there.
3. Update `docs/commands-reference.md`, `docs/skills-and-agents.md`, and this file to reflect the change.
4. If the new sub-skill calls a Python script, add the script to `scripts/` and list it in `requirements.txt` if it introduces new dependencies.

### Modifying Python Scripts

- Scripts must run inside the venv at `~/.claude/skills/geo/.venv/`. Do not use system Python.
- The shebang on each script is patched by `install.sh` at install time. In the repo, keep shebangs as `#!/usr/bin/env python3`.
- Run scripts directly for smoke-testing: `python3 scripts/fetch_page.py https://example.com page`.
- `fetch_page.py` validates URL schemes before making any request — only `http` and `https` are accepted.

### Adding a Subagent

Subagent definitions go in `agents/`. They use the same frontmatter convention as sub-skills. Add the new agent file to `install.sh`'s agent copy step if the installer needs to deploy it automatically.

### White-label Configuration

`white-label/` contains `brand.example.json` and `brand_config.py`. Copy `brand.example.json` to `brand.json` and fill in agency details to produce branded reports. `brand_config.py` reads that file and injects values into report templates.

### Quality Gates for Skill Authoring

- Citability: optimal passage length 134–167 words; score each block for answer quality, self-containment, structure, statistics, uniqueness.
- AI crawler access: check 14 crawlers in robots.txt (GPTBot, OAI-SearchBot, ChatGPT-User, ClaudeBot, anthropic-ai, PerplexityBot, CCBot, Bytespider, cohere-ai, Google-Extended, GoogleOther, Applebot-Extended, FacebookBot, Amazonbot).
- Schema validation: always check for JS-injected schemas — AI crawlers do not execute JavaScript.
- SSR check: a client-side SPA with an empty HTML body renders nothing to AI crawlers regardless of content quality.

### Audit Limits

- Max 50 pages per audit crawl
- 30-second timeout per page fetch
- 1-second delay between requests, max 5 concurrent
- Skip pages with >80% content similarity (duplicate detection)
- Always respect `robots.txt`

## Git Commit Style

- Present tense, imperative mood: "Add skill" not "Added skill"
- First line ≤ 72 characters
- Reference issues/PRs after the first line

## Key Files for AI Assistants

| File | Why it matters |
|------|---------------|
| `geo/SKILL.md` | Command router — must stay in sync with the skills directory |
| `docs/commands-reference.md` | Canonical per-command documentation |
| `docs/scoring-methodology.md` | Authoritative description of all scoring rubrics and weights |
| `docs/skills-and-agents.md` | Full inventory of every sub-skill, agent, script, and schema template |
| `scripts/fetch_page.py` | Core data extraction used by multiple sub-skills and agents |
| `install.sh` | Defines exactly what gets installed where and the venv path |

When making changes that affect command behaviour, scoring weights, or installed file paths, update all four doc files and `geo/SKILL.md` together — they are cross-referenced and must stay consistent.
