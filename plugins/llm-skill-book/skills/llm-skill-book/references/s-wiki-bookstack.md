# S-wiki BookStack Reference

## Project

- Root: `/Users/yuanzoo/S-wiki`
- App: BookStack documentation platform, Laravel 12, PHP 8.2, Node 22+
- Development docs: `/Users/yuanzoo/S-wiki/dev/docs/development.md`
- API routes: `/Users/yuanzoo/S-wiki/routes/api.php`
- Content API controllers:
  - `app/Entities/Controllers/BookApiController.php`
  - `app/Entities/Controllers/ChapterApiController.php`
  - `app/Entities/Controllers/PageApiController.php`
  - `app/Search/SearchApiController.php`

## Local Development

The bundled Docker development setup exposes BookStack on `http://localhost:8080` by default. Only use the documented dev login (`admin@admin.com` / `password`) in a local development instance.

Common commands:

```bash
npm install
npm run build
composer test
composer lint
composer check-static
docker-compose up
docker-compose run app php artisan list
```

For tests, prefer targeted commands:

```bash
php vendor/bin/phpunit tests/SomeTest.php
php vendor/bin/phpunit --filter test_name
composer refresh-test-database
```

## API Auth

Authenticated API requests use:

```text
Authorization: Token <token_id>:<token_secret>
```

Read credentials from environment variables only:

- `BOOKSTACK_BASE_URL` or `S_WIKI_BASE_URL`
- `BOOKSTACK_API_TOKEN_ID` or `S_WIKI_API_TOKEN_ID`
- `BOOKSTACK_API_TOKEN_SECRET` or `S_WIKI_API_TOKEN_SECRET`

Never store credentials in skill files, repo files, logs, pages, or final answers.

## Useful API Endpoints

All paths are under `/api`.

- `GET /api/search?query=<query>&page=1&count=20`
- `GET /api/books`
- `POST /api/books`
- `GET /api/books/{id}`
- `PUT /api/books/{id}`
- `GET /api/chapters`
- `POST /api/chapters`
- `GET /api/chapters/{id}`
- `PUT /api/chapters/{id}`
- `GET /api/pages`
- `POST /api/pages`
- `GET /api/pages/{id}`
- `PUT /api/pages/{id}`
- `GET /api/pages/{id}/export/markdown`
- `GET /api/tags/names`
- `GET /api/tags/values-for-name`

BookStack also exposes `/api/docs` and `/api/docs.json` in a running instance.

## Payloads

Create a book:

```json
{
  "name": "LLM Skill Book",
  "description": "Persistent agent-maintained knowledge book.",
  "tags": [{"name": "System", "value": "LLM Skill Book"}]
}
```

Create a chapter:

```json
{
  "book_id": 1,
  "name": "Concepts",
  "description": "Compiled concept pages.",
  "tags": [{"name": "Layer", "value": "Wiki"}]
}
```

Create a page with Markdown:

```json
{
  "book_id": 1,
  "name": "Index",
  "markdown": "# Index\n\n",
  "tags": [{"name": "LLM", "value": "index"}]
}
```

Use `chapter_id` instead of `book_id` to place a page inside a chapter.

Update a page:

```json
{
  "name": "Index",
  "markdown": "# Index\n\nUpdated content."
}
```

## BookStack Content Notes

- Pages always return rendered `html`; Markdown pages may also return a `markdown` field.
- Use `markdown` for agent-authored wiki pages so diffs and provenance stay readable.
- Use standard Markdown links to BookStack URLs or page permalinks. BookStack extracts references from HTML anchors, not Obsidian `[[wikilinks]]`.
- Tags are arrays of `{ "name": "...", "value": "..." }`. Keep tag names stable and values controlled by the Schema page.
- API create/update supports `priority`; use it to keep `_Meta`, `Raw Sources`, `Entities`, `Concepts`, `Comparisons`, `Queries` in predictable order.

## Fallback Without API

If no running instance or API credentials are available:

1. Do not fabricate live page IDs.
2. Prepare Markdown content and a clear list of intended BookStack operations.
3. Ask for API credentials or a running local instance only when the task requires live writes.
