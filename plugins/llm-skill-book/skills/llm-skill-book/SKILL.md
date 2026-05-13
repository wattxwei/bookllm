---
name: llm-skill-book
description: Use when creating, maintaining, ingesting sources into, querying, linting, or auditing the S-wiki BookStack-backed LLM Skill Book knowledge base, especially for Karpathy-style persistent wiki/book workflows inside the /Users/yuanzoo/S-wiki project.
---

# LLM Skill Book

## Overview

Maintain a persistent, compounding knowledge book inside the S-wiki BookStack app. Adapt Karpathy's LLM wiki pattern to BookStack books, chapters, pages, tags, API endpoints, and the local `/Users/yuanzoo/S-wiki` development project.

Read `references/s-wiki-bookstack.md` before touching the app or API. Read `references/wiki-book-schema.md` before creating, updating, querying, or linting knowledge content.

## First Move

1. Orient in S-wiki: confirm the project root, API availability, target book, current index page, schema page, and recent log page.
2. If the task touches live content, use API credentials from environment only. Never invent, print, or persist secrets.
3. Search before creating. In BookStack, duplicate pages are easy to create and expensive to reconcile.
4. Keep raw sources immutable: create new raw-source pages for new ingests or changed source versions; do not rewrite old raw pages.
5. Update navigation and log in the same operation as content changes.

## Operations

### Active Agent Loop

Use this loop when the user asks the project to behave as an active knowledge agent:

1. Orient from `Schema`, `Index`, `Log`, and BookStack search.
2. Choose the smallest operation that advances the knowledge book: initialize, ingest, query, lint, or update.
3. Write through BookStack API only when credentials and target pages are confirmed.
4. Verify by reading back changed pages or rerunning the relevant search.
5. Report changed page names/IDs and any unresolved risks.

If the user asks to watch sources, check periodically, or continue later, create a Codex automation instead of inventing an in-skill scheduler.

### Initialize

Use this when the LLM Skill Book does not exist yet.

1. Create or locate a BookStack book named `LLM Skill Book` unless the user names another book.
2. Create chapters: `_Meta`, `Raw Sources`, `Entities`, `Concepts`, `Comparisons`, `Queries`.
3. In `_Meta`, create pages: `Schema`, `Index`, `Log`.
4. Customize `Schema` for the user's domain and allowed tags before adding domain pages.
5. Add a creation entry to `Log`.

### Ingest

1. Capture the raw source into `Raw Sources` with source URL/path, ingest date, body sha256, and original text/markdown.
2. Discuss takeaways with the user unless running unattended.
3. Search the target book and all relevant chapters for existing entities/concepts.
4. Create or update only pages that meet the schema thresholds.
5. Use BookStack links or stable page URLs for cross-references; do not use Obsidian-only `[[wikilinks]]`.
6. Update `Index` and append `Log` with all changed page IDs/names.

Ask before mass-updating more than 10 existing pages.

### Query

1. Read `Index`, then search BookStack for task keywords.
2. Read the relevant pages and synthesize from compiled knowledge, citing page names and URLs/IDs.
3. File the answer under `Queries` or `Comparisons` only when it is substantial and costly to reconstruct.
4. Append a `query` entry to `Log`.

### Lint

Check broken links, orphan pages, missing index entries, malformed frontmatter/schema blocks, tag drift, low-confidence pages, source hash drift, stale pages, oversized pages, and log size. Report findings by severity and append a lint entry to `Log`.

## Tools

Use `scripts/bookstack_api.py` for repeatable API calls:

```bash
python3 plugins/llm-skill-book/skills/llm-skill-book/scripts/bookstack_api.py search "LLM Skill Book"
python3 plugins/llm-skill-book/skills/llm-skill-book/scripts/bookstack_api.py request GET /api/books
python3 plugins/llm-skill-book/skills/llm-skill-book/scripts/bookstack_api.py create-page --book-id 1 --name "Index" --markdown-file index.md
```

The script reads `BOOKSTACK_BASE_URL` or `S_WIKI_BASE_URL`, plus token variables documented in `references/s-wiki-bookstack.md`.

## S-wiki Guardrails

- Prefer minimal, reviewable content edits; avoid unrelated app code changes.
- If app code changes are needed, follow BookStack conventions from the local repo and run targeted tests.
- Use Markdown payloads for agent-authored knowledge pages unless a page requires HTML-specific BookStack features.
- Preserve BookStack's simple user experience: the knowledge book should be readable in the web UI, not only by agents.
