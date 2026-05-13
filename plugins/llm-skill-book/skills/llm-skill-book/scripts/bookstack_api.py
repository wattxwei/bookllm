#!/usr/bin/env python3
"""Small BookStack API helper for the S-wiki LLM Skill Book."""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any


def env(name: str, fallback: str | None = None) -> str | None:
    return os.environ.get(name) or (os.environ.get(fallback) if fallback else None)


def config() -> tuple[str, str, str]:
    base_url = env("BOOKSTACK_BASE_URL", "S_WIKI_BASE_URL")
    token_id = env("BOOKSTACK_API_TOKEN_ID", "S_WIKI_API_TOKEN_ID")
    token_secret = env("BOOKSTACK_API_TOKEN_SECRET", "S_WIKI_API_TOKEN_SECRET")

    missing = [
        name
        for name, value in [
            ("BOOKSTACK_BASE_URL or S_WIKI_BASE_URL", base_url),
            ("BOOKSTACK_API_TOKEN_ID or S_WIKI_API_TOKEN_ID", token_id),
            ("BOOKSTACK_API_TOKEN_SECRET or S_WIKI_API_TOKEN_SECRET", token_secret),
        ]
        if not value
    ]
    if missing:
        raise SystemExit("Missing environment variables: " + ", ".join(missing))

    return base_url.rstrip("/"), token_id, token_secret


def parse_kv(items: list[str]) -> dict[str, str]:
    parsed: dict[str, str] = {}
    for item in items:
        if "=" not in item:
            raise SystemExit(f"Expected key=value, got: {item}")
        key, value = item.split("=", 1)
        parsed[key] = value
    return parsed


def parse_tags(items: list[str]) -> list[dict[str, str]]:
    tags = []
    for item in items:
        if "=" not in item:
            raise SystemExit(f"Expected tag Name=Value, got: {item}")
        name, value = item.split("=", 1)
        tags.append({"name": name, "value": value})
    return tags


def read_text(path: str | None) -> str | None:
    if not path:
        return None
    if path == "-":
        return sys.stdin.read()
    return Path(path).read_text(encoding="utf-8")


def load_json_arg(value: str | None) -> Any:
    if value is None:
        return None
    if value == "-":
        return json.load(sys.stdin)
    path = Path(value)
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return json.loads(value)


def api_request(method: str, path: str, params: dict[str, str] | None = None, data: Any = None) -> Any:
    base_url, token_id, token_secret = config()
    clean_path = path if path.startswith("/") else f"/{path}"
    url = f"{base_url}{clean_path}"
    if params:
        url += "?" + urllib.parse.urlencode(params)

    body = None if data is None else json.dumps(data).encode("utf-8")
    request = urllib.request.Request(
        url,
        data=body,
        method=method.upper(),
        headers={
            "Authorization": f"Token {token_id}:{token_secret}",
            "Accept": "application/json",
            "Content-Type": "application/json",
        },
    )

    try:
        with urllib.request.urlopen(request) as response:
            content = response.read().decode("utf-8")
            if not content:
                return None
            try:
                return json.loads(content)
            except json.JSONDecodeError:
                return content
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise SystemExit(f"HTTP {exc.code} {exc.reason}\n{detail}") from exc


def print_json(value: Any) -> None:
    if value is None:
        return
    print(json.dumps(value, indent=2, ensure_ascii=False))


def command_request(args: argparse.Namespace) -> None:
    print_json(api_request(args.method, args.path, parse_kv(args.param), load_json_arg(args.json)))


def command_search(args: argparse.Namespace) -> None:
    print_json(api_request("GET", "/api/search", {"query": args.query, "page": str(args.page), "count": str(args.count)}))


def command_create_book(args: argparse.Namespace) -> None:
    payload: dict[str, Any] = {"name": args.name}
    if args.description:
        payload["description"] = args.description
    tags = parse_tags(args.tag)
    if tags:
        payload["tags"] = tags
    print_json(api_request("POST", "/api/books", data=payload))


def command_create_chapter(args: argparse.Namespace) -> None:
    payload: dict[str, Any] = {"book_id": args.book_id, "name": args.name}
    if args.description:
        payload["description"] = args.description
    if args.priority is not None:
        payload["priority"] = args.priority
    tags = parse_tags(args.tag)
    if tags:
        payload["tags"] = tags
    print_json(api_request("POST", "/api/chapters", data=payload))


def page_payload(args: argparse.Namespace) -> dict[str, Any]:
    payload: dict[str, Any] = {}
    if getattr(args, "book_id", None) is not None:
        payload["book_id"] = args.book_id
    if getattr(args, "chapter_id", None) is not None:
        payload["chapter_id"] = args.chapter_id
    if getattr(args, "name", None):
        payload["name"] = args.name
    markdown = read_text(getattr(args, "markdown_file", None))
    html = read_text(getattr(args, "html_file", None))
    if markdown is not None:
        payload["markdown"] = markdown
    if html is not None:
        payload["html"] = html
    if getattr(args, "priority", None) is not None:
        payload["priority"] = args.priority
    tags = parse_tags(getattr(args, "tag", []))
    if tags:
        payload["tags"] = tags
    return payload


def command_create_page(args: argparse.Namespace) -> None:
    payload = page_payload(args)
    if "book_id" not in payload and "chapter_id" not in payload:
        raise SystemExit("create-page requires --book-id or --chapter-id")
    if "name" not in payload:
        raise SystemExit("create-page requires --name")
    if "markdown" not in payload and "html" not in payload:
        raise SystemExit("create-page requires --markdown-file or --html-file")
    print_json(api_request("POST", "/api/pages", data=payload))


def command_update_page(args: argparse.Namespace) -> None:
    payload = page_payload(args)
    if not payload:
        raise SystemExit("update-page has no fields to update")
    print_json(api_request("PUT", f"/api/pages/{args.page_id}", data=payload))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Call the BookStack API with S-wiki environment credentials.")
    sub = parser.add_subparsers(dest="command", required=True)

    req = sub.add_parser("request", help="Generic API request")
    req.add_argument("method")
    req.add_argument("path")
    req.add_argument("--param", action="append", default=[], help="Query parameter as key=value")
    req.add_argument("--json", help="JSON string, file path, or '-' for stdin")
    req.set_defaults(func=command_request)

    search = sub.add_parser("search", help="Search BookStack content")
    search.add_argument("query")
    search.add_argument("--page", type=int, default=1)
    search.add_argument("--count", type=int, default=20)
    search.set_defaults(func=command_search)

    book = sub.add_parser("create-book", help="Create a book")
    book.add_argument("--name", required=True)
    book.add_argument("--description")
    book.add_argument("--tag", action="append", default=[], help="Tag as Name=Value")
    book.set_defaults(func=command_create_book)

    chapter = sub.add_parser("create-chapter", help="Create a chapter")
    chapter.add_argument("--book-id", type=int, required=True)
    chapter.add_argument("--name", required=True)
    chapter.add_argument("--description")
    chapter.add_argument("--priority", type=int)
    chapter.add_argument("--tag", action="append", default=[], help="Tag as Name=Value")
    chapter.set_defaults(func=command_create_chapter)

    create_page = sub.add_parser("create-page", help="Create a page")
    create_page.add_argument("--book-id", type=int)
    create_page.add_argument("--chapter-id", type=int)
    create_page.add_argument("--name", required=True)
    create_page.add_argument("--markdown-file")
    create_page.add_argument("--html-file")
    create_page.add_argument("--priority", type=int)
    create_page.add_argument("--tag", action="append", default=[], help="Tag as Name=Value")
    create_page.set_defaults(func=command_create_page)

    update_page = sub.add_parser("update-page", help="Update a page")
    update_page.add_argument("page_id", type=int)
    update_page.add_argument("--book-id", type=int)
    update_page.add_argument("--chapter-id", type=int)
    update_page.add_argument("--name")
    update_page.add_argument("--markdown-file")
    update_page.add_argument("--html-file")
    update_page.add_argument("--priority", type=int)
    update_page.add_argument("--tag", action="append", default=[], help="Tag as Name=Value")
    update_page.set_defaults(func=command_update_page)

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
