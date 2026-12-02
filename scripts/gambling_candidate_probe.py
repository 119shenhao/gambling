"""Isolated candidate parser probe. Never imports or emits source post text."""
import argparse
import json
import re
import time
from urllib.parse import urljoin, urlsplit
from urllib.request import Request, urlopen
from urllib.robotparser import RobotFileParser

from bs4 import BeautifulSoup

DE = "www.forum-gluecksspielsucht.de"
JP = "gafa-official.org"
DE_BOARD = f"https://{DE}/forum/index.php/board,10.0.html"
JP_LIST = f"https://{JP}/story/"
UA = "GamblingCommunityCollector/2.0"
PRIVATE = re.compile(r"[\w.+-]+@[\w.-]+\.[a-z]{2,}|(?<!\d)(?:[+]?\d[ -]?){10,15}(?!\d)", re.I)

def require(ok, reason):
    if not ok:
        raise ValueError(reason)

def de_ref(url):
    u = urlsplit(url)
    require(u.scheme == "https" and u.netloc == DE, "wrong_origin")
    m = re.fullmatch(r"/forum/index\.php/topic,(\d+)\.(\d+)\.html", u.path)
    if not m and u.path == "/forum/index.php":
        m = re.fullmatch(r"topic=(\d+)\.(\d+)", u.query)
    require(m is not None, "invalid_topic")
    return tuple(map(int, m.groups()))

def jp_ref(url):
    u = urlsplit(url)
    m = re.fullmatch(r"/story/story-(\d+)/?", u.path)
    require(u.scheme == "https" and u.netloc == JP and not u.query and m, "invalid_story")
    return m[1]

def discover(url, html, ref):
    found = {}
    for a in BeautifulSoup(html, "html.parser").select("a[href]"):
        target = urljoin(url, a["href"])
        try:
            key = ref(target)
        except ValueError:
            continue
        if isinstance(key, tuple):
            if key[1] != 0:
                continue
            key = key[0]
        found.setdefault(key, target.split("#")[0])
    return found

def de_page(url, html):
    topic, offset = de_ref(url)
    doc = BeautifulSoup(html, "html.parser")
    canonical = doc.select_one("link[rel=canonical][href]")
    if canonical:
        require(de_ref(urljoin(url, canonical["href"]))[0] == topic, "canonical_mismatch")
    nodes = doc.select("div.post[id^=msg_], div.post div.inner[id^=msg_]")
    # A matching wrapper or quoted nested markup is not an extra reply.
    nodes = [node for node in nodes if not any(parent in nodes for parent in node.parents)]
    posts = []
    for node in nodes:
        inner = node.select_one("div.inner[id^=msg_]")
        if inner is not None and inner is not node:
            require(inner.get("id") == node.get("id"), "conflicting_post_identifier")
            node = inner
        match = re.fullmatch(r"msg_(\d+)", node.get("id", ""))
        require(match is not None, "invalid_post_identifier")
        body = node.get_text("\n", strip=True)
        if not body:
            # A textless reply cannot be inserted as text. Reject the whole
            # thread instead of silently reducing its reply count.
            body = " ".join(img.get("alt", "").strip() for img in node.select("img.smiley[alt]")).strip()
        require(body, "empty_post_body")
        require(not PRIVATE.search(body), "private_contact_in_post")
        posts.append((match[1], body))
    require(posts and len({p[0] for p in posts}) == len(posts), "missing_or_duplicate_posts")
    pages = {offset: url}
    for anchor in doc.select(".pagelinks a[href], .pagination a[href], .pages a[href]"):
        target = urljoin(url, anchor["href"])
        try:
            tid, pos = de_ref(target)
        except ValueError:
            continue
        if tid == topic:
            pages[pos] = target.split("#")[0]
    return posts, pages


def de_source_id(url):
    topic, offset = de_ref(url)
    require(offset == 0, "not_first_topic_page")
    return str(topic)


def de_title(html, first_id):
    doc = BeautifulSoup(html, "html.parser")
    title = doc.select_one("#subject_" + first_id) or doc.select_one("#top_subject")
    require(title is not None, "topic_title_missing")
    value = title.get_text(" ", strip=True)
    require(value and len(value) <= 200 and not PRIVATE.search(value), "topic_title_invalid")
    return value


def de_parse(expected_id, url, first_html, fetch):
    require(de_source_id(url) == expected_id, "source_id_mismatch")
    queue = {0: url}
    visited = set()
    all_posts = {}
    title = None
    while queue and len(visited) < 60 and len(all_posts) < 501:
        pos = min(queue)
        page_url = queue.pop(pos)
        if pos in visited:
            continue
        require(pos == len(all_posts), "pagination_gap")
        raw = first_html if pos == 0 else fetch(page_url)
        posts, pages = de_page(page_url, raw)
        if pos == 0:
            title = de_title(raw, posts[0][0])
        for ident, body in posts:
            require(ident not in all_posts, "duplicate_post_across_pages")
            all_posts[ident] = body
        visited.add(pos)
        queue.update({p: u for p, u in pages.items() if p not in visited})
    require(not queue or len(all_posts) >= 501, "pagination_unfinished")
    require(len(all_posts) >= 2, "no_replies")
    total = len(all_posts) - 1
    # If only the first 500 replies are collected, verify the source total
    # against the actual last page. No guessed or fabricated total.
    if queue:
        tail = max(queue)
        for _ in range(5):
            tail_posts, tail_pages = de_page(queue[tail], fetch(queue[tail]))
            higher = {p: u for p, u in tail_pages.items() if p > tail}
            if not higher:
                total = tail + len(tail_posts) - 1
                require(total >= len(all_posts) - 1, "source_total_inconsistent")
                break
            queue.update(higher)
            tail = max(higher)
        else:
            raise ValueError("last_page_unverified")
    bodies = list(all_posts.values())
    comments = [{"body": value, "source_lang": "de"} for value in bodies[1:501]]
    require(len(comments) == min(total, 500), "source_reply_count_mismatch")
    return ({"title": title, "body": bodies[0], "source_lang": "de", "comments": comments},
            {"source_total": total, "captured": len(comments), "capped": total > 500, "pages": len(visited)})


def de_thread(url, fetch):
    draft, meta = de_parse(de_source_id(url), url, fetch(url), fetch)
    return {"topic": de_source_id(url), "pages": meta["pages"], "replies": len(draft["comments"]),
            "source_total": meta["source_total"], "cap_reached": meta["capped"]}


def jp_parse(expected_id, url, html):
    ident = jp_ref(url)
    require(ident == expected_id, "story_id_mismatch")
    doc = BeautifulSoup(html, "html.parser")
    canonical = doc.select_one("link[rel=canonical][href]")
    require(canonical and jp_ref(urljoin(url, canonical["href"])) == ident, "canonical_mismatch")
    titles = doc.select("h1")
    require(len(titles) == 1 and titles[0].get_text(strip=True), "ambiguous_title")
    sections = doc.select("article .entry-content, main .entry-content, article .post-content, main .post-content")
    require(len(sections) == 1, "ambiguous_or_missing_story_body")
    section = sections[0]
    require(not section.select("aside, nav, form, script, .related-posts"), "story_contains_nonbody_elements")
    body = section.get_text("\n", strip=True)
    title = titles[0].get_text(" ", strip=True)
    require(len(body) >= 100 and len(section.select("p")) >= 2, "incomplete_story")
    require(not PRIVATE.search(title + "\n" + body), "private_contact_in_story")
    return {"title": title, "body": body, "source_lang": "ja", "comments": []}


def jp_story(url, html):
    draft = jp_parse(jp_ref(url), url, html)
    return {"story": jp_ref(url), "characters": len(draft["body"]), "privacy_flag": False}


def live_fetch():
    robots = {}
    def get(url):
        u = urlsplit(url)
        require(u.scheme == "https" and u.netloc in {DE, JP}, "wrong_origin")
        origin = f"https://{u.netloc}"
        if origin not in robots:
            rp = RobotFileParser(origin + "/robots.txt")
            rp.read()
            robots[origin] = rp
        require(robots[origin].can_fetch(UA, url), "robots_disallows")
        time.sleep(1)
        with urlopen(Request(url, headers={"User-Agent": UA}), timeout=15) as resp:
            require(urlsplit(resp.geturl()).netloc == u.netloc, "redirected_origin")
            data = resp.read(4_000_001)
            require(len(data) <= 4_000_000, "oversize")
            return data
    return get

def self_test():
    a = f"https://{DE}/forum/index.php?topic=12.0"
    b = f"https://{DE}/forum/index.php/topic,12.2.html"
    html1 = '<h5 id="subject_1">Example recovery topic</h5><div class="post" id="msg_1">Example opening</div><div class="post" id="msg_2">Reply</div><div class="pagelinks"><a href="'+b+'">2</a></div>'
    html2 = '<div class="post"><div class="inner" id="msg_3">Another reply</div></div>'
    result = de_thread(a, {a: html1,b: html2}.__getitem__)
    require(result["replies"] == 2 and result["pages"] == 2, "fixture_failed")
    try:
        de_thread(a, {a:html1,b:html1}.__getitem__)
    except ValueError:
        pass
    else:
        raise ValueError("duplicate_fixture_failed")
    url = f"https://{JP}/story/story-12/"
    html = '<link rel="canonical" href="'+url+'"><main><h1>Example</h1><article><div class="entry-content"><p>'+("A"*70)+'</p><p>'+("B"*70)+'</p></div></article></main>'
    require(jp_story(url,html)["characters"] == 141, "story_fixture_failed")
    print(json.dumps({"event":"offline_fixture_pass","cases":3}))

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--live", action="store_true")
    args = parser.parse_args()
    self_test()
    if not args.live:
        return
    # Exercise the exact production collector adapter and validation path,
    # but never call any DEV write API from this workflow.
    from gambling_forums import discover as collector_discover, parse_topic, parse_topic_pages, source_id
    from gambling_collect import validate
    from gambling_link_cleanup import clean_collected_draft
    fetch = live_fetch()
    failures = 0
    for site, listing in [("gluecksspielsucht", DE_BOARD), ("gafa", JP_LIST)]:
        try:
            items = collector_discover(site, listing, fetch(listing))
            print(json.dumps({"site": site, "discovered": len(items)}), flush=True)
            require(len(items) >= 2, "insufficient_candidates")
            if site == "gluecksspielsucht":
                candidates = list(dict.fromkeys([
                    f"https://{DE}/forum/index.php?topic=1969.0",
                    f"https://{DE}/forum/index.php?topic=6899.0",
                    *list(items.values())[:4],
                ]))
            else:
                candidates = list(items.values())[:4]
            accepted = set()
            multipage = False
            for url in candidates:
                ident = source_id(site, url)
                if ident in accepted:
                    continue
                try:
                    raw = fetch(url)
                    if site == "gluecksspielsucht":
                        draft, meta = parse_topic_pages(site, ident, url, raw, fetch)
                    else:
                        draft = parse_topic(site, ident, url, raw)
                        meta = {"pages": 1, "source_total": 0, "capped": False}
                    clean_collected_draft(draft)
                    replies = validate(draft, allow_no_replies=site == "gafa")
                    accepted.add(ident)
                    multipage = multipage or meta["pages"] > 1
                    print(json.dumps({"site": site, "event": "structural_probe", "id": ident,
                        "title_chars": len(draft["title"]), "body_chars": len(draft["body"]),
                        "replies": replies, **meta}), flush=True)
                except (ValueError, OSError) as exc:
                    print(json.dumps({"site": site, "event": "candidate_rejected", "id": ident,
                        "reason": type(exc).__name__, "detail": str(exc)[:100]}), flush=True)
            passed = len(accepted) >= 2 and (site != "gluecksspielsucht" or multipage)
            print(json.dumps({"site": site, "event": "source_probe_summary",
                "accepted": len(accepted), "multipage": multipage, "passed": passed}), flush=True)
            if not passed:
                failures += 1
        except Exception as exc:
            failures += 1
            print(json.dumps({"site": site, "event": "listing_failed",
                "reason": type(exc).__name__, "detail": str(exc)[:100]}), flush=True)
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
