# LLM Skill Book Schema

## Book Layout

Use one BookStack book as the wiki. Default title: `LLM Skill Book`.

Chapters:

- `_Meta`: operational pages
- `Raw Sources`: immutable source captures
- `Entities`: people, orgs, products, repos, models, tools
- `Concepts`: ideas, techniques, topics, patterns
- `Comparisons`: side-by-side analyses
- `Queries`: filed answers worth preserving

Required `_Meta` pages:

- `Schema`: domain, conventions, tag taxonomy, thresholds, update policy
- `Index`: catalog of all non-raw wiki pages with one-line summaries
- `Log`: append-only chronological action log

## Page Header Block

BookStack has tags, but each agent-owned page should also begin with a compact machine-readable block:

```markdown
---
title: Page Title
created: YYYY-MM-DD
updated: YYYY-MM-DD
type: entity | concept | comparison | query | summary | raw-source | meta
tags: [allowed-tag, another-tag]
sources: [Raw Sources/Source Page Name]
confidence: high | medium | low
contested: false
---
```

Use this block in Markdown page bodies even though BookStack does not treat it as filesystem frontmatter.

Raw source pages use:

```markdown
---
source_url: https://example.com/source
ingested: YYYY-MM-DD
sha256: body-only-hex-digest
type: raw-source
---
```

Compute `sha256` over the raw body after the closing `---`.

## Tags

Mirror the Schema page taxonomy into BookStack tags:

- Tag name `LLM`: values `schema`, `index`, `log`, `raw-source`, `entity`, `concept`, `comparison`, `query`
- Tag name `Domain`: values defined in Schema
- Tag name `Confidence`: values `high`, `medium`, `low`
- Tag name `Status`: values `current`, `contested`, `archived`, `needs-review`
- Optional domain tag names are allowed only after adding them to `Schema`.

Every non-raw page needs at least `LLM`, `Domain`, and `Confidence` tags.

## Cross-References

Use ordinary Markdown links, preferably stable BookStack URLs:

```markdown
[Transformers](/books/llm-skill-book/page/transformers)
[OpenAI](/books/llm-skill-book/page/openai)
```

When the URL is not known yet, use a clear title placeholder and fix it after creation:

```markdown
[OpenAI](TODO:page-link-openai)
```

Every new or updated non-meta page should link to at least two related pages when such pages exist. Add backlink updates when useful, but avoid touching many pages without confirmation.

## Orientation

At the start of each wiki operation:

1. Read `Schema`.
2. Read `Index`.
3. Read the last 20 to 30 entries of `Log`.
4. Search BookStack for the topic before creating pages.

For large books, rely on `/api/search` plus chapter listings, not only the Index page.

## Ingest Policy

1. Capture source in `Raw Sources` before synthesis.
2. Re-ingest by source URL/path: if the body hash is unchanged, skip raw capture and log no-op.
3. If a source changed, create a new versioned raw source page and note drift in `Log`.
4. Create a new entity/concept page only when it is central to one source or appears in two or more sources.
5. Add to existing pages for already-covered topics.
6. For pages synthesizing three or more sources, add provenance markers at claim paragraphs:

```markdown
...claim text. ^[Raw Sources/source-page-name]
```

7. Use `confidence: medium` or `low` for single-source, opinion-heavy, or fast-moving claims.

## Index Format

`Index` should be easy to scan:

```markdown
# Index

> Last updated: YYYY-MM-DD | Total pages: N

## Entities
- [Page Name](/books/llm-skill-book/page/page-slug): one-line summary.

## Concepts

## Comparisons

## Queries
```

Sort alphabetically within each section. Raw source pages do not need to appear in Index unless the user wants a full source catalog.

## Log Format

Append-only:

```markdown
## [YYYY-MM-DD] ingest | Source title
- Created: Page A, Raw Source B
- Updated: Index, Log
- Notes: skipped duplicates, contested claims, verification limits
```

Actions: `create`, `ingest`, `update`, `query`, `lint`, `archive`, `delete`.

## Lint Checks

Report by severity:

1. Broken BookStack links or `TODO:page-link-*` placeholders.
2. Pages missing from `Index`.
3. Required header fields missing or malformed.
4. Tags not defined in `Schema`.
5. Raw source hash drift.
6. Pages with `contested: true`, `Status=contested`, or `confidence: low`.
7. Orphan pages with no inbound links.
8. Pages older than 90 days relative to relevant newer raw sources.
9. Pages over roughly 200 lines.
10. `Log` over 500 entries.

Append `## [YYYY-MM-DD] lint | N issues found` after a lint pass.
