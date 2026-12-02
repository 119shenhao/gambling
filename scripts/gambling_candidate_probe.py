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
    posts = []
    for node in doc.select("div.post[id^=msg_], div.post div.inner[id^=msg_]"):
        m = re.fullmatch(r"msg_(\d+)", node.get("id", ""))
        require(m and node.get_text(strip=True), "invalid_post")
        posts.append((m[1], node.get_text("\n", strip=True)))
    require(posts and len({p[0] for p in posts}) == len(posts), "missing_or_duplicate_posts")
    pages = {offset: url}
    for a in doc.select(".pagelinks a[href], .pagination a[href], .pages a[href]"):
        target = urljoin(url, a["href"])
        try:
            tid, pos = de_ref(target)
        except ValueError:
            continue
        if tid == topic:
            pages[pos] = target.split("#")[0]
    return posts, pages

def de_thread(url, fetch):
    topic, offset = de_ref(url)
    require(offset == 0, "must_start_at_zero")
    queue = {0: url}
    visited = set()
    all_posts = {}
    while queue and len(visited) < 35 and len(all_posts) < 501:
        pos = min(queue)
        page_url = queue.pop(pos)
        if pos in visited:
            continue
        require(pos == len(all_posts), "pagination_gap")
        posts, pages = de_page(page_url, fetch(page_url))
        for ident, body in posts:
            require(ident not in all_posts, "duplicate_post_across_pages")
            all_posts[ident] = body
        visited.add(pos)
        queue.update({p: u for p, u in pages.items() if p not in visited})
    require(not queue or len(all_posts) >= 501, "pagination_unfinished")
    require(len(all_posts) >= 2, "no_replies")
    return {"topic": topic, "pages": len(visited), "replies": min(len(all_posts)-1, 500),
            "cap_reached": len(all_posts) >= 501,
            "privacy_flag": any(PRIVATE.search(v) for v in list(all_posts.values())[:501])}

def jp_story(url, html):
    ident = jp_ref(url)
    doc = BeautifulSoup(html, "html.parser")
    canonical = doc.select_one("link[rel=canonical][href]")
    require(canonical and jp_ref(urljoin(url, canonical["href"])) == ident, "canonical_mismatch")
    titles = doc.select("h1")
    require(len(titles) == 1 and titles[0].get_text(strip=True), "ambiguous_title")
    # Fail closed until actual raw markup confirms a unique article-body selector.
    sections = doc.select("article .entry-content, main .entry-content, article .post-content, main .post-content")
    require(len(sections) == 1, "ambiguous_or_missing_story_body")
    section = sections[0]
    require(not section.select("aside, nav, form, script, .related-posts"), "story_contains_nonbody_elements")
    body = section.get_text("\n", strip=True)
    require(len(body) >= 100 and len(section.select("p")) >= 2, "incomplete_story")
    return {"story": ident, "characters": len(body), "privacy_flag": bool(PRIVATE.search(body))}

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
    html1 = '<div class="post" id="msg_1">Example opening</div><div class="post" id="msg_2">Reply</div><div class="pagelinks"><a href="'+b+'">2</a></div>'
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
    fetch = live_fetch()
    failures = 0
    for site, listing, ref in [("de", DE_BOARD, de_ref),("jp",JP_LIST,jp_ref)]:
        try:
            items = discover(listing, fetch(listing), ref)
            print(json.dumps({"site":site,"discovered":len(items)}))
            require(len(items) >= 2, "insufficient_candidates")
            for url in list(items.values())[:2]:
                try:
                    data = de_thread(url,fetch) if site == "de" else jp_story(url,fetch(url))
                    print(json.dumps({"site":site,"event":"structural_probe","data":data}))
                except Exception as exc:
                    failures += 1
                    print(json.dumps({"site":site,"event":"probe_failed","reason":type(exc).__name__,"detail":str(exc)[:180]}))
        except Exception as exc:
            failures += 1
            print(json.dumps({"site":site,"event":"listing_failed","reason":type(exc).__name__,"detail":str(exc)[:180]}))

    if failures:
        raise SystemExit(1)

if __name__ == "__main__":
    main()
