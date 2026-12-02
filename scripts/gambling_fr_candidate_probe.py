"""Read-only Joueurs Info Service candidate probe; no post content in logs."""
import json
import re
import time
from urllib.parse import unquote, urlsplit, urljoin
from urllib.request import Request, urlopen
from urllib.robotparser import RobotFileParser
from bs4 import BeautifulSoup, Tag
from gambling_collect import validate
from gambling_link_cleanup import clean_collected_draft

HOST = "www.joueurs-info-service.fr"
ROOT = "https://" + HOST
BOARD = ROOT + "/Forums/Forums-pour-les-joueurs"
UA = "GamblingCommunityCollector/2.0"
DATE = re.compile(r"\b\d{2}/\d{2}/\d{4}\s+à\s+\d{1,2}h\d{2}\b")
COUNT = re.compile(r"^\s*(\d+)\s+réponses?\s*$", re.I)
PRIVATE = re.compile(r"[\w.+-]+@[\w.-]+\.[a-z]{2,}|(?<!\d)(?:[+]?\d[ -]?){10,15}(?!\d)", re.I)

def require(ok, reason):
    if not ok:
        raise ValueError(reason)

def ref(url):
    u = urlsplit(url)
    m = re.fullmatch(r"/Forums/(Forums-pour-les-joueurs)/([A-Za-z0-9_-]+)(?:/\(offset\)/(\d+))?/?", unquote(u.path))
    require(u.scheme == "https" and u.netloc == HOST and not u.query and m, "invalid_topic_url")
    return m[2], int(m[3] or 0)

def discover(html):
    result = {}
    for a in BeautifulSoup(html, "html.parser").select("a[href]"):
        try:
            url = urljoin(BOARD, a["href"]).split("#")[0]
            key, off = ref(url)
            if off == 0:
                result.setdefault(key, url)
        except ValueError:
            continue
    return result

def marker_nodes(doc):
    # Locate the smallest block that contains a visible French posting date.
    result = []
    for node in doc.find_all(["p","div","span","header","h3","h4","li","time","strong"]):
        if not DATE.search(node.get_text(" ", strip=True)):
            continue
        if any(DATE.search(c.get_text(" ", strip=True)) for c in node.find_all(["p","div","span","header","h3","h4","li","time","strong"], recursive=False)):
            continue
        result.append(node)
    return result

def shape(node):
    return [{"tag": x.name, "class": list(x.get("class", []))[:6],
             "children": [c.name for c in x.children if isinstance(c, Tag)][:12],
             "chars": len(x.get_text(" ", strip=True))}
            for x in [node, *list(node.parents)[:4]] if x.name != "[document]"]

def extract_body(marker, markers):
    # Find a bounded entry whose single date header is followed by body
    # blocks, without including another entry or the forum controls.
    choices = []
    for box in marker.parents:
        if box.name in ("body", "html", "[document]"):
            break
        contained = [x for x in markers if box in x.parents]
        if len(contained) != 1:
            break
        if box.select_one("h1, h2, form, nav, .pagination"):
            break
        # Exclude header ancestors and nested duplicate body blocks.
        candidates = []
        for node in box.find_all(["p","div","blockquote"]):
            if node is marker or node in marker.parents or marker in node.parents:
                continue
            if DATE.search(node.get_text(" ", strip=True)):
                continue
            if node.find_parent(["nav","form","aside"]):
                continue
            if node.name == "div" and node.find(["p","div","blockquote"]):
                continue
            if any(p in candidates for p in node.parents):
                continue
            value = node.get_text("\n", strip=True)
            if value:
                candidates.append(node)
        if candidates:
            body = "\n\n".join(n.get_text("\n", strip=True) for n in candidates)
            if body.strip():
                choices.append(body)
    require(choices, "body_container_unverified")
    body = max(choices, key=len)
    require(not re.search(r"Fil précédent|Fil suivant|Répondre au fil|Vous n.êtes pas encore inscrit", body, re.I), "navigation_in_body")
    return body

def parse_page(url, raw):
    key, offset = ref(url)
    doc = BeautifulSoup(raw, "html.parser")
    headings = [x for x in doc.find_all(["h2","h3","h4"]) if COUNT.fullmatch(x.get_text(" ",strip=True))]
    require(len(headings) == 1, "reply_count_heading_missing_or_ambiguous")
    count = int(COUNT.fullmatch(headings[0].get_text(" ",strip=True))[1])
    h1 = [x for x in doc.select("h1") if x.get_text(strip=True)]
    require(len(h1) == 1, "title_missing_or_ambiguous")
    title = h1[0].get_text(" ",strip=True)
    order = list(doc.descendants)
    start, boundary = order.index(h1[0]), order.index(headings[0])
    markers = [m for m in marker_nodes(doc) if order.index(m) > start]
    main = [m for m in markers if order.index(m) < boundary]
    replies = [m for m in markers if order.index(m) > boundary]
    print(json.dumps({"event":"page_structure","source_id":key,"offset":offset,"declared":count,
        "main_markers":len(main),"reply_markers":len(replies),"main_shape":shape(main[0]) if main else [],
        "reply_shape":shape(replies[0]) if replies else []}), flush=True)
    require(len(main)==1, "main_marker_missing_or_ambiguous")
    body = extract_body(main[0], markers) if offset == 0 else None
    values = [extract_body(m, markers) for m in replies]
    pages = {}
    for a in doc.select("a[href]"):
        try:
            u = urljoin(url, a["href"]).split("#")[0]
            other, off = ref(u)
            if other == key and off > offset:
                pages[off] = u
        except ValueError:
            continue
    return title, body, values, count, pages

def parse_thread(url, fetch):
    key, offset = ref(url)
    require(offset == 0, "must_start_at_zero")
    title, body, replies, total, pages = parse_page(url, fetch(url))
    seen = {0}
    while len(replies) < min(total,500):
        require(len(replies) in pages, "pagination_gap")
        off = len(replies)
        require(off not in seen, "pagination_loop")
        t, _, batch, count, new_pages = parse_page(pages[off], fetch(pages[off]))
        require(t == title and count == total and batch, "source_changed_or_empty_page")
        seen.add(off)
        replies.extend(batch)
        pages.update(new_pages)
    require(len(replies) <= total and (len(replies) == total or len(replies) >= 500), "reply_count_mismatch")
    require(not PRIVATE.search("\n".join([title,body,*replies[:500]])), "private_contact_in_thread")
    draft = {"title":title,"body":body,"source_lang":"fr","comments":[{"body":r,"source_lang":"fr"} for r in replies[:500]]}
    clean_collected_draft(draft)
    n = validate(draft)
    require(n == min(total,500), "reply_count_changed")
    return {"source_id":key,"pages":len(seen),"source_total":total,"captured":n,"title_chars":len(draft["title"]),"body_chars":len(draft["body"])}

def main():
    robots=RobotFileParser(ROOT+"/robots.txt")
    robots.read()
    def fetch(url):
        require(urlsplit(url).netloc == HOST and urlsplit(url).scheme == "https", "wrong_origin")
        require(robots.can_fetch(UA,url), "robots_disallows")
        time.sleep(1)
        with urlopen(Request(url,headers={"User-Agent":UA}),timeout=20) as res:
            require(urlsplit(res.geturl()).netloc==HOST,"redirected_origin")
            raw=res.read(4_000_001)
            require(len(raw)<=4_000_000,"response_too_large")
            return raw
    items=discover(fetch(BOARD))
    print(json.dumps({"event":"listing_checked","candidates":len(items)}),flush=True)
    require(len(items)>=2,"insufficient_candidates")
    samples=[BOARD+"/"+x for x in ("Addiction-Jeux-d-argent","Addiction-au-jeux-en-ligne","Endettee-deprimee-besoin-de-parler")]
    accepted=[]
    for url in samples:
        try:
            r=parse_thread(url,fetch)
            accepted.append(r)
            print(json.dumps({"event":"candidate_parsed",**r}),flush=True)
        except Exception as exc:
            print(json.dumps({"event":"candidate_rejected","source_id":ref(url)[0],"reason":type(exc).__name__,"detail":str(exc)[:100]}),flush=True)
    passed=len(accepted)>=2 and any(x["pages"]>1 for x in accepted)
    print(json.dumps({"event":"source_probe_summary","site":"joueursinfoservice","accepted":len(accepted),"passed":passed}),flush=True)
    # Raw HTML structure is not yet independently audited. No import path.
    if not passed:
        raise SystemExit(1)

if __name__=="__main__":
    main()
