#!/usr/bin/env python3
"""Render the roadmap: items.json + 👍 counts from the GitHub API -> _site/index.html.

Layout, section order, card and drawer format are copied from PostHog's public roadmap
(copied_from: PostHog https://posthog.com/roadmap). Votes are 👍 reactions on each item's issue
in utopia-models/roadmap, read here at build time (the Pages workflow runs this hourly) and
refreshed in the browser with one unauthenticated call.

  python3 build.py            # writes _site/
  GITHUB_TOKEN=... build.py   # same, authenticated (the workflow passes its token)
"""
import html, json, os, shutil, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "_site"
data = json.loads((ROOT / "items.json").read_text())
REPO = data["repo"]


def votes():
    """{issue_number: 👍 count} for every issue, one paged API read. Offline -> {} (counts show as 0)."""
    got, page = {}, 1
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "roadmap-build"}
    if os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    try:
        while True:
            url = f"https://api.github.com/repos/{REPO}/issues?state=all&per_page=100&page={page}"
            rows = json.load(urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=20))
            for r in rows:
                got[r["number"]] = r.get("reactions", {}).get("+1", 0)
            if len(rows) < 100:
                return got
            page += 1
    except Exception as e:  # build still ships; the browser refresh fills counts in
        print("votes: API read failed:", e)
        return got


GLYPHS = {
    # LemonIcon-style 24px glyphs (PostHog's icon set shape), currentColor.
    "bulb": '<path d="M12 2.5a6.5 6.5 0 0 0-3.9 11.7c.6.5.9 1 .9 1.6v.7h6v-.7c0-.6.3-1.1.9-1.6A6.5 6.5 0 0 0 12 2.5Zm-5 6.5a5 5 0 1 1 8 4c-.8.6-1.4 1.5-1.5 2.5h-3c-.1-1-.7-1.9-1.5-2.5A5 5 0 0 1 7 9Zm2 9.5a.75.75 0 0 0 0 1.5h6a.75.75 0 0 0 0-1.5H9Zm1 2.25a.75.75 0 0 0 0 1.5h4a.75.75 0 0 0 0-1.5h-4Z"/>',
    "flask": '<path fill-rule="evenodd" d="M7 6.75A.75.75 0 0 1 7.75 6h8.5a.75.75 0 0 1 0 1.5H16v3.23c.28.34.58.67.89 1.01.32.36.66.74 1 1.13.71.86 1.43 1.84 1.82 2.95.18.5.29 1.04.29 1.6A4.58 4.58 0 0 1 15.42 22H8.58A4.58 4.58 0 0 1 4 17.42c0-.56.11-1.1.29-1.6.4-1.11 1.11-2.09 1.83-2.95.33-.39.67-.77.99-1.13.3-.34.58-.65.84-.96V7.5h-.2A.75.75 0 0 1 7 6.75Zm2.5.75v3.76l-.16.21c-.31.38-.66.78-1.01 1.17-.33.36-.65.72-.96 1.1-.35.41-.66.82-.93 1.23.9-.14 2.12-.29 3.09-.26 1.14.03 2 .3 2.77.55.78.24 1.47.46 2.39.48.8.02 1.84-.1 2.72-.23l.59-.1c-.31-.56-.73-1.12-1.19-1.67-.31-.38-.64-.74-.96-1.1-.35-.39-.7-.79-1.01-1.17l-.16-.21V7.5h-5Z"/><path d="M11 4a1 1 0 1 1-2 0 1 1 0 0 1 2 0Zm4-1.5a1.5 1.5 0 1 1-3 0 1.5 1.5 0 0 1 3 0Z"/>',
    "rocket": '<path fill-rule="evenodd" d="M20.6 3.4a.75.75 0 0 0-.8-.17C15.9 4.7 12.9 7.3 10.8 10.4l-3.3-.6a.75.75 0 0 0-.67.21l-3 3a.75.75 0 0 0 .4 1.27l3.47.69 3.36 3.36.69 3.47a.75.75 0 0 0 1.27.4l3-3a.75.75 0 0 0 .21-.67l-.6-3.3c3.1-2.1 5.7-5.1 7.17-9a.75.75 0 0 0-.17-.8ZM9.6 15.1l-.7-.7c1.7-4.4 5-7.9 9.9-9.9-2 4.9-5.5 8.2-9.9 9.9l.7.7Zm-3.5 4.3a.75.75 0 0 0-1.06-1.06l-2 2a.75.75 0 1 0 1.06 1.06l2-2Zm-1.5-3a.75.75 0 0 0-1.06-1.06l-1 1a.75.75 0 0 0 1.06 1.06l1-1Zm3 3a.75.75 0 0 0-1.06-1.06l-1 1a.75.75 0 1 0 1.06 1.06l1-1Z"/>',
    "live": '<path d="M12 9.5a2.5 2.5 0 1 0 0 5 2.5 2.5 0 0 0 0-5Z"/><path fill-rule="evenodd" d="M6.34 6.34a.75.75 0 0 1 0 1.06 6.5 6.5 0 0 0 0 9.2.75.75 0 1 1-1.06 1.06 8 8 0 0 1 0-11.32.75.75 0 0 1 1.06 0Zm11.32 0a.75.75 0 0 1 1.06 0 8 8 0 0 1 0 11.32.75.75 0 1 1-1.06-1.06 6.5 6.5 0 0 0 0-9.2.75.75 0 0 1 0-1.06ZM8.82 8.82a.75.75 0 0 1 0 1.06 3 3 0 0 0 0 4.24.75.75 0 1 1-1.06 1.06 4.5 4.5 0 0 1 0-6.36.75.75 0 0 1 1.06 0Zm6.36 0a.75.75 0 0 1 1.06 0 4.5 4.5 0 0 1 0 6.36.75.75 0 1 1-1.06-1.06 3 3 0 0 0 0-4.24.75.75 0 0 1 0-1.06Z"/>',
    "chip": '<path fill-rule="evenodd" d="M9 2.75a.75.75 0 0 0-1.5 0V4.5h-.75A2.25 2.25 0 0 0 4.5 6.75v.75H2.75a.75.75 0 0 0 0 1.5H4.5v2.25H2.75a.75.75 0 0 0 0 1.5H4.5V15H2.75a.75.75 0 0 0 0 1.5H4.5v.75a2.25 2.25 0 0 0 2.25 2.25h.75v1.75a.75.75 0 0 0 1.5 0V19.5h2.25v1.75a.75.75 0 0 0 1.5 0V19.5H15v1.75a.75.75 0 0 0 1.5 0V19.5h.75a2.25 2.25 0 0 0 2.25-2.25v-.75h1.75a.75.75 0 0 0 0-1.5H19.5v-2.25h1.75a.75.75 0 0 0 0-1.5H19.5V9h1.75a.75.75 0 0 0 0-1.5H19.5v-.75a2.25 2.25 0 0 0-2.25-2.25h-.75V2.75a.75.75 0 0 0-1.5 0V4.5h-2.25V2.75a.75.75 0 0 0-1.5 0V4.5H9V2.75ZM6 6.75A.75.75 0 0 1 6.75 6h10.5a.75.75 0 0 1 .75.75v10.5a.75.75 0 0 1-.75.75H6.75a.75.75 0 0 1-.75-.75V6.75Zm3 2.25a.75.75 0 0 0 0 1.5h6V9H9Zm0 0h6v6H9V9Z"/>',
    "code": '<path fill-rule="evenodd" d="M14.2 4.27a.75.75 0 0 1 .53.92l-4 14.5a.75.75 0 1 1-1.45-.4l4-14.5a.75.75 0 0 1 .92-.52ZM7.53 7.47a.75.75 0 0 1 0 1.06L4.06 12l3.47 3.47a.75.75 0 1 1-1.06 1.06l-4-4a.75.75 0 0 1 0-1.06l4-4a.75.75 0 0 1 1.06 0Zm8.94 0a.75.75 0 0 1 1.06 0l4 4a.75.75 0 0 1 0 1.06l-4 4a.75.75 0 1 1-1.06-1.06L19.94 12l-3.47-3.47a.75.75 0 0 1 0-1.06Z"/>',
    "arrow": '<path fill-rule="evenodd" d="m18.77 12.83-4.97 4.97a.75.75 0 1 0 1.06 1.06l5.54-5.54a1.75 1.75 0 0 0 0-2.48l-5.54-5.54a.75.75 0 0 0-1.06 1.06l4.97 4.97H3.83a.75.75 0 0 0 0 1.5h14.94Z"/>',
    "out": '<path fill-rule="evenodd" d="M8.25 6a.75.75 0 0 1 .75-.75h9a.75.75 0 0 1 .75.75v9a.75.75 0 0 1-1.5 0V7.81l-10.72 10.72a.75.75 0 1 1-1.06-1.06L16.19 6.75H9A.75.75 0 0 1 8.25 6Z"/>',
    "link": '<path d="M9 7.5h-.75a4.5 4.5 0 0 0 0 9H9a.75.75 0 0 0 0-1.5h-.75a3 3 0 1 1 0-6H9a.75.75 0 0 0 0-1.5Zm6 0a.75.75 0 0 0 0 1.5h.75a3 3 0 1 1 0 6H15a.75.75 0 0 0 0 1.5h.75a4.5 4.5 0 0 0 0-9H15Zm-6 3.75a.75.75 0 0 0 0 1.5h6a.75.75 0 0 0 0-1.5H9Z"/>',
    "close": '<path d="M6.53 5.47a.75.75 0 0 0-1.06 1.06L10.94 12l-5.47 5.47a.75.75 0 1 0 1.06 1.06L12 13.06l5.47 5.47a.75.75 0 1 0 1.06-1.06L13.06 12l5.47-5.47a.75.75 0 0 0-1.06-1.06L12 10.94 6.53 5.47Z"/>',
    "chevron": '<path fill-rule="evenodd" d="M6.47 9.47a.75.75 0 0 1 1.06 0L12 13.94l4.47-4.47a.75.75 0 1 1 1.06 1.06l-5 5a.75.75 0 0 1-1.06 0l-5-5a.75.75 0 0 1 0-1.06Z"/>',
}


def svg(name, cls="icon"):
    return f'<svg class="{cls}" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">{GLYPHS[name]}</svg>'


def esc(s):
    return html.escape(s, quote=True)


def product_icon(product, cls):
    icon = data["products"][product]["icon"]
    if icon.startswith("glyph:"):
        return f'<span class="{cls} glyph">{svg(icon[6:])}</span>'
    return f'<img class="{cls}" src="{icon}" alt="" width="36" height="36">'


def issue_url(it):
    return f"https://github.com/{REPO}/issues/{it['issue']}"


def build():
    counts = votes()
    stages = {s["id"]: s for s in data["stages"]}
    items = data["items"]
    for it in items:
        it["votes"] = counts.get(it["issue"], 0)
    products = list(data["products"])

    cols = []
    for s in data["stages"]:
        rows = [it for it in items if it["stage"] == s["id"]]
        rows.sort(key=lambda it: -it["votes"]) if s["id"] != "shipped" else None
        lis = []
        for it in rows:
            tags = "".join(f'<span class="tag tag-new">{esc(t)}</span>' for t in it["tags"])
            lis.append(
                f'<li><button type="button" class="card" data-item="{it["id"]}" data-product="{esc(it["product"])}" '
                f'data-search="{esc((it["title"] + " " + it["product"] + " " + it["about"]).lower())}" aria-haspopup="dialog">'
                f'<span class="card-text"><span class="card-title">{esc(it["title"])}</span>'
                f'<span class="card-meta"><span class="card-team">{esc(it["product"])}</span>{tags}'
                f'<span class="tag tag-votes" data-votes="{it["issue"]}"{"" if it["votes"] else " hidden"}>👍 <b>{it["votes"]}</b></span></span></span>'
                f'{product_icon(it["product"], "card-icon")}</button></li>')
        if s["id"] == "consideration":
            lis.append(
                f'<li><a class="card card-dashed" href="https://github.com/{REPO}/issues/new?template=idea.md">'
                f'<span class="card-text"><span class="card-title">Your idea here.</span>'
                f'<span class="card-sub">What do you think we should build?</span></span>{svg("arrow", "icon dashed-arrow")}</a></li>')
        if s["id"] == "shipped":
            lis.append(
                f'<li><a class="card card-dashed" href="https://github.com/{REPO}/issues?q=is%3Aissue+label%3Ashipped">'
                f'<span class="card-text"><span class="card-title">What\'s just shipped?</span>'
                f'<span class="card-sub">Check the changelog</span></span>{svg("arrow", "icon dashed-arrow")}</a></li>')
        cols.append(
            f'<section class="col" data-stage="{s["id"]}" aria-labelledby="col-{s["id"]}">'
            f'<header class="col-head"><div class="col-row"><span class="col-icon c-{s["color"]}">{svg(s["icon"])}</span>'
            f'<h2 id="col-{s["id"]}">{esc(s["name"])}</h2><span class="col-count c-{s["color"]}" data-count>{len(rows)}</span></div>'
            f'<p>{esc(s["blurb"])}</p></header><ul>{"".join(lis)}</ul></section>')

    drawers = []
    for it in items:
        s = stages[it["stage"]]
        tags = "".join(f'<span class="pill pill-new">{esc(t)}</span>' for t in it["tags"])
        about = "".join(f"<p>{esc(p)}</p>" for p in it["about"].split("\n\n"))
        link = (f'<div><a class="btn-3d btn-sm" href="{esc(it["link"]["url"])}" target="_blank" rel="noopener noreferrer">'
                f'<span>{esc(it["link"]["label"])}{svg("out", "icon i14")}</span></a></div>') if it.get("link") else ""
        shipped = (f'<div><h3>Shipped</h3><p class="muted">{esc(it["shipped"])}</p></div>') if it.get("shipped") else ""
        purl = data["products"][it["product"]]["url"]
        pill_inner = f'{product_icon(it["product"], "pill-icon")}{esc(it["product"])}'
        pill = (f'<a class="team-pill" href="{purl}" target="_blank" rel="noopener noreferrer">{pill_inner}</a>' if purl
                else f'<span class="team-pill">{pill_inner}</span>')
        drawers.append(
            f'<template id="t-{it["id"]}"><header class="dr-head"><div class="dr-pills">'
            f'<span class="pill c-{s["color"]}">{svg(s["icon"], "icon i12")}{esc(s["name"])}</span>{tags}</div>'
            f'<h2 class="dr-title">{esc(it["title"])} <button type="button" class="copy" data-copy="{it["id"]}" aria-label="Copy link">{svg("link", "icon i16")}</button></h2></header>'
            f'<div class="dr-body"><div><h3>About this feature</h3>{about}</div>{link}{shipped}'
            f'<div><h3>Built by</h3>{pill}</div></div>'
            f'<footer class="dr-foot"><a class="btn-3d btn-full" href="{issue_url(it)}" target="_blank" rel="noopener noreferrer" data-vote="{it["issue"]}">'
            f'<span>Vote on GitHub · 👍 <b class="vote-n" data-votes-n="{it["issue"]}">{it["votes"]}</b></span></a>'
            f'<p class="dr-note">Votes are 👍 reactions on <a href="{issue_url(it)}" target="_blank" rel="noopener noreferrer">issue #{it["issue"]}</a>. '
            f'Subscribe there and we\'ll let you know the moment it ships.</p></footer></template>')

    options = "".join(f'<option value="{esc(p)}">{esc(p)}</option>' for p in products)
    page = (ROOT / "index.template.html").read_text()
    page = (page.replace("{{COLUMNS}}", "".join(cols)).replace("{{DRAWERS}}", "".join(drawers))
                .replace("{{OPTIONS}}", options).replace("{{TOTAL}}", str(len(items)))
                .replace("{{REPO}}", REPO).replace("{{CHEVRON}}", svg("chevron", "icon i20 sel-chev"))
                .replace("{{CLOSE}}", svg("close", "icon i16")))
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    (OUT / "index.html").write_text(page)
    shutil.copytree(ROOT / "assets", OUT / "assets")
    shutil.copy(ROOT / "CNAME", OUT / "CNAME")
    (OUT / ".nojekyll").write_text("")
    print(f"wrote {OUT/'index.html'}: {len(items)} items, {sum(it['votes'] for it in items)} votes")


if __name__ == "__main__":
    build()
