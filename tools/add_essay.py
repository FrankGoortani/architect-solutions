#!/usr/bin/env python3
"""Add an essay page from a Markdown file, and list it everywhere the site lists essays.

    python3 tools/add_essay.py essay.md --topic "AI Diligence" [--date 2026-12-10T14:52:48-05:00]
                                        [--slug my-essay] [--medium https://medium.com/...]

The file needs front matter with `title` and `subtitle`. Only those two fields are read: nothing else in the
front matter reaches the page, and neither does anything from a `## LinkedIn teaser` heading on.
Writes writing/<slug>.html, writing/index.html, sitemap.xml and llms.txt, then runs build_feeds.py.
Stdlib only. It stops on Markdown it does not know, instead of publishing it half-converted.
"""
import argparse
import datetime
import html
import json
import pathlib
import re
import sys

import build_feeds
from build_feeds import ROOT, SITE

TEMPLATE = ROOT / "writing" / "cost-per-request-is-not-a-unit-cost.html"  # shell: head, header and footer
ICON = '<svg class="icon" viewBox="0 0 24 24" aria-hidden="true"><path d="M5 19 19 5M6 5h13v13"/></svg>'
MARKER = re.compile(r"^(?:- |\d+\. )")


def attr(text):
    return html.escape(text, quote=True)


def curly(text):
    """Typographic quotes, as on the other essays."""
    text = re.sub(r'(^|[\s(\[*—])"', r"\1“", text).replace('"', "”")
    return re.sub(r"(^|[\s(\[*“])'", r"\1‘", text).replace("'", "’")


def link(url):
    if url.startswith(SITE + "/"):
        return "../" + url[len(SITE) + 1:]
    if not re.match(r"https?://", url):
        raise SystemExit(f"Unexpected link target: {url}")
    return url


def inline(text):
    urls = []

    def stash(m):
        urls.append(link(m.group(2)))
        return f"[{m.group(1)}](\x00{len(urls) - 1}\x00)"
    text = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", stash, text)
    text = html.escape(curly(text), quote=False)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"\*(.+?)\*", r"<em>\1</em>", text)
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)

    def anchor(m):
        url = urls[int(m.group(2))]
        rel = ' rel="author"' if url == "https://goortani.com/" else ""
        return f'<a href="{attr(url)}"{rel}>{m.group(1)}</a>'
    text = re.sub("\\[([^\\]]+)\\]\\(\x00(\\d+)\x00\\)", anchor, text)
    if re.search(r"\]\(|\*|`|\x00", text):
        raise SystemExit(f"Unconverted Markdown in: {text[:120]}")
    return text


def table(rows, label):
    cells = [[c.strip() for c in r.strip().strip("|").split("|")] for r in rows]
    if len(rows) < 3 or not all(re.fullmatch(r":?-+:?", c) for c in cells[1]) or len({len(r) for r in cells}) > 1:
        raise SystemExit(f"Malformed table: {rows[0]}")
    head = "".join(f'<th scope="col">{inline(c)}</th>' for c in cells[0])
    body = "\n".join("            <tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in cells[2:])
    return (f'<div class="table-wrap" role="region" aria-label="Table: {attr(label)}" tabindex="0">\n'
            f"          <table>\n          <thead>\n            <tr>{head}</tr>\n          </thead>\n"
            f"          <tbody>\n{body}\n          </tbody>\n          </table>\n        </div>")


def convert(md):
    out, section = [], "essay"
    for block in re.split(r"\n\s*\n", md.strip()):
        lines = block.split("\n")
        first = lines[0]
        if re.match(r"#{2,3} ", first) and len(lines) == 1:
            level = len(first.split(" ")[0])
            section = curly(first[level + 1:])
            out.append(f"<h{level}>{inline(first[level + 1:])}</h{level}>")
        elif first.startswith("|"):
            out.append(table(lines, section))
        elif first.startswith("> "):
            if not all(line.startswith(">") for line in lines):
                raise SystemExit(f"Malformed quote: {first}")
            out.append(f"<blockquote><p>{inline(' '.join(line[1:].strip() for line in lines))}</p></blockquote>")
        elif MARKER.match(first):
            if not all(MARKER.match(line) for line in lines):
                raise SystemExit(f"Nested or wrapped lists are not supported: {first}")
            tag = "ul" if first.startswith("- ") else "ol"
            items = "\n".join(f"          <li>{inline(MARKER.sub('', line, count=1))}</li>" for line in lines)
            out.append(f"<{tag}>\n{items}\n        </{tag}>")
        elif re.match(r"#|```|!\[|---|<|\s", first):
            raise SystemExit(f"Unsupported Markdown: {first[:120]}")
        else:
            out.append(f"<p>{inline(' '.join(lines))}</p>")
    return "\n".join("        " + b for b in out)


def swap(pattern, new, text):
    text, n = re.subn(pattern, lambda m: new, text, count=1, flags=re.S)
    if n != 1:
        raise SystemExit(f"The template changed: no match for {pattern}")
    return text


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file", type=pathlib.Path)
    ap.add_argument("--topic", required=True, help="label on the writing page, e.g. AI Diligence")
    ap.add_argument("--date", help="first publication, ISO 8601 with offset (default: now)")
    ap.add_argument("--slug", help="default: from the title")
    ap.add_argument("--medium", help="URL of the published Medium copy, if there is one")
    a = ap.parse_args()

    now = datetime.datetime.now().astimezone().replace(microsecond=0)
    when = datetime.datetime.fromisoformat(a.date) if a.date else now
    if when.tzinfo is None:
        raise SystemExit("--date needs a time zone offset")
    _, front, body = a.file.read_text().split("---\n", 2)
    meta = {k: json.loads(re.search(rf"^{k}: (\".*\")$", front, re.M).group(1)) for k in ("title", "subtitle")}
    title, desc = curly(meta["title"]), curly(meta["subtitle"])
    slug = a.slug or re.sub(r"[^a-z0-9]+", "-", meta["title"].lower()).strip("-")
    url, page = f"{SITE}/writing/{slug}.html", ROOT / "writing" / f"{slug}.html"
    if page.exists():
        raise SystemExit(f"{page} already exists")

    body = body.split("## LinkedIn teaser")[0].strip()
    body = re.sub(r"^# .*\n+", "", body)  # the title and subtitle go in the page header
    body = body.removeprefix(f"*{meta['subtitle']}*").strip()
    prose = convert(body)

    day, long_day = when.date().isoformat(), f"{when:%B} {when.day}, {when.year}"
    ld = {"@context": "https://schema.org", "@type": "Article", "@id": f"{url}#article", "headline": title,
          "description": desc, "url": url, "mainEntityOfPage": url, "datePublished": when.isoformat(),
          "dateModified": now.isoformat(),
          "author": {"@type": "Person", "@id": "https://goortani.com/#person", "name": "Frank Goortani",
                     "url": "https://goortani.com/"},
          "publisher": {"@id": "https://goortani.com/#person"}, "isPartOf": {"@id": f"{SITE}/#website"},
          **({"sameAs": a.medium} if a.medium else {}),
          "image": f"{SITE}/assets/og/writing--{slug}.png", "inLanguage": "en"}
    also = f' · Also on <a href="{attr(a.medium)}">Medium</a>' if a.medium else ""

    p = TEMPLATE.read_text().replace("cost-per-request-is-not-a-unit-cost", slug)
    p = swap(r"<title>.*?</title>", f"<title>{html.escape(title, quote=False)}</title>", p)
    for name, value in (('name="description"', desc), ('property="og:title"', title),
                        ('property="og:description"', desc)):
        p = swap(rf'<meta {name} content="[^"]*">', f'<meta {name} content="{attr(value)}">', p)
    data = json.dumps(ld, indent=2, ensure_ascii=False).replace("</", "<\\/").replace("\n", "\n  ")
    p = swap(r'<script type="application/ld\+json">.*?</script>',
             f'<script type="application/ld+json">\n  {data}\n  </script>', p)
    p = swap(r"<h1>.*?</h1>", f"<h1>{html.escape(title, quote=False)}</h1>", p)
    p = swap(r'<p class="hero-subheadline">.*?</p>',
             f'<p class="hero-subheadline">{html.escape(desc, quote=False)}</p>', p)
    p = swap(r'<p class="hero-byline">.*?</p>',
             '<p class="hero-byline">By <a href="https://goortani.com/" rel="author">Frank Goortani</a> · '
             f'<time datetime="{day}">{long_day}</time>{also}</p>', p)
    p = swap(r'<div class="prose">.*?</div>\s*</section>\s*</main>',
             f'<div class="prose">\n{prose}\n\n        <p><a href="../writing/">Back to writing</a></p>\n'
             "      </div>\n    </section>\n  </main>", p)

    index = ROOT / "writing" / "index.html"
    entry = (f'      <article class="entry">\n        <span class="topic">{html.escape(a.topic)}</span>\n        <div>\n'
             f'          <h2><a href="../writing/{slug}.html" data-umami-event="article_open" '
             f'data-umami-event-article="{slug}">{html.escape(title, quote=False)}</a></h2>\n'
             f"          <p>{html.escape(desc, quote=False)}</p>\n        </div>\n"
             f'        <time datetime="{day}">{when:%b} {when.day}, {when.year}</time>\n        {ICON}\n      </article>\n')
    ix = index.read_text()
    spots = [m.start() for m in re.finditer(r' *<article class="entry">', ix)
             if (re.search(r'<time datetime="([\d-]+)"', ix[m.start():]) or [0, ""])[1] <= day]
    if not spots:
        raise SystemExit("No place found for the entry on the writing page")
    ix = ix[:spots[0]] + entry + ix[spots[0]:]

    today = now.date().isoformat()
    sm = (ROOT / "sitemap.xml").read_text()
    sm = swap(rf"(?<=<loc>{re.escape(SITE)}/writing/</loc>\n    <lastmod>)[\d-]+", today, sm)
    sm = swap(r"</urlset>", f"  <url>\n    <loc>{url}</loc>\n    <lastmod>{today}</lastmod>\n"
              "    <changefreq>monthly</changefreq>\n    <priority>0.7</priority>\n  </url>\n</urlset>", sm)
    ll = (ROOT / "llms.txt").read_text()
    listing = f"]({SITE}/writing/): "
    if ll.count(listing) != 1:
        raise SystemExit("llms.txt changed: no Writing line")
    end = ll.index("\n", ll.index(listing)) + 1
    ll = ll[:end] + f"- [{meta['title']}]({url}): {meta['subtitle']}\n" + ll[end:]

    page.write_text(p)
    index.write_text(ix)
    (ROOT / "sitemap.xml").write_text(sm)
    (ROOT / "llms.txt").write_text(ll)
    build_feeds.main()
    print(url)


if __name__ == "__main__":
    sys.exit(main())
