"""Offline parser/coordinator contract tests; no external websites or D1 writes."""
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import gambling_collect as collect
from gambling_forums import discover, parse_topic, source_id


def fixture():
    return """<!doctype html><html><head>
    <link rel="canonical" href="https://community.gamcare.org.uk/forum/recovery-diaries/trying-to-stop/">
    </head><body>
    <h1>Trying to stop gambling</h1><div class="wpf-topic-stat">3 Posts</div>
    <article class="wpforo-post" id="wpf-post-101"><div class="wpforo-post-content">
    <p>I lost money gambling, need help quitting.</p></div></article>
    <article class="wpforo-post" id="wpf-post-102"><div class="wpforo-post-content">
    <p>I hope you find support.</p></div></article>
    <article class="wpforo-post" id="wpf-post-103"><div class="wpforo-post-content">
    <p>Consider speaking to a counsellor.</p></div></article>
    </body></html>"""


class ParserTests(unittest.TestCase):
    def setUp(self):
        self.site = "gamcare"
        self.url = "https://community.gamcare.org.uk/forum/recovery-diaries/trying-to-stop/"

    def test_gamcare_discovers_every_board_when_one_board_fills_the_cap(self):
        base = "https://community.gamcare.org.uk/forum/"
        listings = [base + name + "/" for name in (
            "family-friends", "overcoming-problem-gambling", "recovery-diaries")]
        relative_links = (
            '<a href="/forum/family-friends/family-one/">Family one</a>'
            '<a href="/forum/family-friends/family-two/">Family two</a>'
            '<a href="/forum/family-friends/family-three/">Family three</a>'
            '<a href="/forum/overcoming-problem-gambling/debt/">Debt</a>'
            '<a href="/forum/recovery-diaries/diary/">Diary</a>'
        )
        with patch.object(collect, "fetch_source", return_value=relative_links) as request, \
                patch.object(collect.time, "sleep"):
            discovered = collect.discover_source({"id": self.site, "listings": listings}, {}, cap=3)
        self.assertEqual(request.call_count, 3)
        self.assertEqual(list(discovered), ["family-one", "debt", "diary"])

    def test_gamcare_quota_is_two_successful_imports_per_board(self):
        boards = ("family-friends", "overcoming-problem-gambling",
                  "new-members-intros-forum", "recovery-diaries")
        listings = [f"https://community.gamcare.org.uk/forum/{board}/" for board in boards]
        candidates = {f"{board}-{n}": f"{listing}{board}-{n}/"
                      for n in range(4) for board, listing in zip(boards, listings)}

        def sample(_site, _source, identifier, _url, _export):
            if identifier == "family-friends-0":
                raise collect.RejectedCandidate("incomplete")
            if identifier == "recovery-diaries-0":
                return 0, 0, 1
            return 1, 3, 0

        with patch.object(collect, "collect_one", side_effect=sample) as attempt, \
                patch.object(collect, "emit") as emit:
            counts, target = collect.collect_candidates(
                "gamcare", {}, candidates, 2, None, listings)
        self.assertEqual((target, counts["new_topics"], counts["new_comments"]), (8, 8, 24))
        self.assertEqual((counts["rejected"], counts["duplicates"], attempt.call_count), (1, 1, 10))
        self.assertEqual(
            {call.kwargs["board"]: call.kwargs["new_topics"] for call in emit.call_args_list},
            dict.fromkeys(boards, 2),
        )

        with patch.object(collect, "collect_one", return_value=(1, 1, 0)) as attempt:
            counts, target = collect.collect_candidates("gamcare", {}, candidates, 2, None)
        self.assertEqual((target, counts["new_topics"], attempt.call_count), (2, 2, 2))

    def test_gamcare_checks_older_pages_only_for_boards_below_quota(self):
        root = "https://community.gamcare.org.uk/forum/"
        family = root + "family-friends/"
        introductions = root + "new-members-intros-forum/"
        existing = {"family-one": family + "family-one/", "family-two": family + "family-two/"}
        older_page = (
            '<a href="/forum/new-members-intros-forum/already-collected/">Collected</a>'
            '<a href="/forum/new-members-intros-forum/intro-one/">First intro</a>'
            '<a href="/forum/new-members-intros-forum/intro-two/">Second intro</a>'
            '<a href="/forum/family-friends/not-this-board/">Wrong board</a>'
        )
        with patch.object(collect, "fetch_source", return_value=older_page) as fetch, \
                patch.object(collect, "collect_one", return_value=(1, 1, 0)) as attempt:
            counts, target = collect.collect_candidates(
                "gamcare", {}, existing, 2, None, (family, introductions), {"already-collected"})
        fetch.assert_called_once_with(introductions + "paged/2/")
        self.assertEqual((target, counts["new_topics"]), (4, 4))
        self.assertEqual([call.args[2] for call in attempt.call_args_list],
                         ["family-one", "family-two", "intro-one", "intro-two"])

    def test_fr_listing_follows_real_links_until_two_successes(self):
        base = "https://www.joueurs-info-service.fr/Forums/Forums-pour-les-joueurs"
        source = {"id": "joueursinfoservice", "listings": [base], "max_listing_pages": 10}
        def listing(url):
            page = collect.listing_page_number(source["id"], base, url)
            return (f'<a href="{base}/topic-{page}">Topic</a>'
                    f'<a href="{base}/%28offset%29/{page*10}">Next</a>'
                    '<a href="https://example.com/story/page/2/">Wrong host</a>')
        def outcome(site, src, identifier, url, export):
            if identifier == "topic-2":
                raise collect.RejectedCandidate("incomplete")
            return (1, 2, 0)
        with patch.object(collect, "fetch_source", side_effect=listing) as fetch, \
                patch.object(collect, "collect_one", side_effect=outcome) as attempt, \
                patch.object(collect.time, "sleep"):
            counts, target = collect.collect_candidates(
                source["id"], source, {}, 2, None,
                additional_candidates=collect.bounded_listing_candidates(source, {"topic-1"}))
        self.assertEqual((target, counts["new_topics"], counts["rejected"]), (2, 2, 1))
        self.assertEqual(fetch.call_count, 4)
        self.assertEqual([c.args[2] for c in attempt.call_args_list], ["topic-2", "topic-3", "topic-4"])

    def test_listing_limit_and_no_guessed_japanese_pages(self):
        base = "https://gafa-official.org/story/"
        source = {"id": "gafa", "listings": [base], "max_listing_pages": 10}
        def listing(url):
            n = collect.listing_page_number("gafa", base, url)
            return f'<a href="{base}page/{n+1}/">Next</a>'
        with patch.object(collect, "fetch_source", side_effect=listing) as fetch, \
                patch.object(collect.time, "sleep"):
            self.assertEqual(list(collect.bounded_listing_candidates(source, {})), [])
        self.assertEqual(fetch.call_count, 10)
        with patch.object(collect, "fetch_source", return_value='<a href="/story/story-5882/">Story</a>') as fetch:
            self.assertEqual(list(collect.bounded_listing_candidates(source, {"5882": "completed"})), [])
        fetch.assert_called_once_with(base)
        with self.assertRaisesRegex(ValueError, "invalid_max_listing_pages"):
            list(collect.bounded_listing_candidates({**source, "max_listing_pages": 11}, {}))

    def test_older_page_rotation_is_bounded_and_replayable(self):
        pages = [collect.older_pages_for_request("request-" + str(i)) for i in range(20)]
        self.assertTrue(all(p[:2] == (2, 3) and 4 <= p[2] <= 15 for p in pages))
        self.assertGreater(len(set(pages)), 1)
        self.assertEqual(pages[0], collect.older_pages_for_request("request-0"))

    def test_report_preserves_known_rejection_and_shortfall(self):
        from gambling_publish_collection_status import public_event
        item = public_event({"event": "candidate_rejected", "site": "gamcare",
            "reason": "forum_total_posts_unavailable", "private": "not retained"})
        self.assertEqual(item["reason"], "forum_total_posts_unavailable")
        self.assertNotIn("private", item)
        self.assertEqual(public_event({"event": "run_summary", "shortfall": 4})["shortfall"], 4)

    def test_psychforums_discovery_retries_one_timeout(self):
        listing = "https://www.psychforums.com/gambling-addiction-forum-f204/"
        source = {"id": "psychforums", "listings": [listing]}
        candidate = {"224726": "https://www.psychforums.com/sample/topic224726.html"}
        with patch.object(collect, "http", side_effect=[
                ValueError("network_error_or_timeout"), b"listing"]) as request, \
                patch.object(collect, "discover", return_value=candidate), \
                patch.object(collect.time, "sleep"):
            self.assertEqual(collect.discover_source(source, {}), candidate)
        self.assertEqual(request.call_count, 2)

    def test_psychforums_failed_listing_is_not_an_empty_success(self):
        listing = "https://www.psychforums.com/gambling-addiction-forum-f204/"
        source = {"id": "psychforums", "listings": [listing]}
        for reason, attempts in [("network_error_or_timeout", 2), ("http_403", 1)]:
            with self.subTest(reason=reason), \
                    patch.object(collect, "http", side_effect=ValueError(reason)) as request, \
                    patch.object(collect.time, "sleep"):
                with self.assertRaisesRegex(ValueError, reason):
                    collect.discover_source(source, {})
                self.assertEqual(request.call_count, attempts)

    def test_standalone_story_keeps_only_original_text_and_does_not_create_replies(self):
        url = "https://www.agr.org.au/stories/sample"
        article = (
            f'<link rel="canonical" href="{url}"><main><h1>Sample story</h1>'
            '<div data-testid="richTextElement">'
            '<p>I had a gambling problem for several years and the debts kept growing.</p>'
            '<p>My relatives found out when they received letters about the missed payments.</p>'
            '<p>The financial problems and the damaged trust continued long after that.</p>'
            '<p>My family and I had to make some very difficult decisions about our home.</p>'
            '</div></main>'
        )
        draft = parse_topic("agr", source_id("agr", url), url, article)
        self.assertEqual(draft["body"], "\n\n".join([
            "I had a gambling problem for several years and the debts kept growing.",
            "My relatives found out when they received letters about the missed payments.",
            "The financial problems and the damaged trust continued long after that.",
            "My family and I had to make some very difficult decisions about our home.",
        ]))
        self.assertNotIn(url, draft["body"])
        self.assertNotIn("Source:", draft["body"])
        self.assertEqual(collect.validate(draft, allow_no_replies=True), 0)
        with self.assertRaisesRegex(ValueError, "reply_count_invalid"):
            collect.validate(draft)

    def test_links_removed_from_titles_bodies_and_nested_replies(self):
        draft = {
            "title": "My recovery https://example.org/story",
            "body": "Read [my story](https://example.org/a_(b)).\n\n"
                    "See https://example.org/path?q=1&b=2, then continue.\n"
                    "保留中文https://example.org/path。谢谢。\n"
                    "Source: https://example.org/story",
            "source_lang": "en",
            "comments": [{"body": "Try www.example.org/help today.",
                          "source_lang": "en",
                          "replies": [{"body": "Read example.com/help for support.",
                                       "source_lang": "en",
                                       "replies": [{"body": "Thanks <https://example.org/a>!"}]}]}]
        }
        # A URL immediately following non-ASCII prose must also be cleaned.
        collect.clean_collected_draft(draft)
        self.assertEqual(draft["title"], "My recovery")
        self.assertEqual(draft["body"], "Read my story.\n\nSee, then continue.\n保留中文。谢谢。")
        self.assertEqual(draft["comments"][0]["body"], "Try today.")
        self.assertEqual(draft["comments"][0]["replies"][0]["body"], "Read for support.")
        self.assertEqual(draft["comments"][0]["replies"][0]["replies"][0]["body"], "Thanks!")
        self.assertEqual(collect.validate(draft), 3)
        self.assertEqual([r["parent_index"] for r in collect.staged_replies(draft)], [None, 0, 1])
        copy = __import__("copy").deepcopy(draft)
        self.assertEqual(collect.clean_collected_draft(draft), copy)

    def test_link_only_reply_rejects_without_flattening_or_fabricating(self):
        draft = {"title": "A story", "body": "I stopped gambling.", "source_lang": "en",
                 "comments": [{"body": "https://example.org", "replies": [{"body": "Thanks"}]}]}
        with self.assertRaisesRegex(ValueError, "empty_reply_after_link_cleanup"):
            collect.clean_collected_draft(draft)

    def test_link_cleanup_preserves_readable_anchor_and_ordinary_text(self):
        from gambling_link_cleanup import remove_links
        self.assertEqual(remove_links('<a href="https://example.org">help page</a>'), "help page")
        self.assertEqual(remove_links("Ordinary text.\n\nKeep  two spaces."), "Ordinary text.\n\nKeep  two spaces.")
        self.assertEqual(remove_links("Contact mailto:help@example.org or ftp://example.org/a."), "Contact or.")
        self.assertEqual(remove_links("See https://example.org/a_(b)."), "See.")
        self.assertEqual(remove_links("Readhttps://example.org/a now."), "Read now.")
        self.assertEqual(remove_links("Source: https://example.org/"), "")
        self.assertEqual(remove_links("Examples: [help](/relative/path)."), "Examples: help.")

    def test_stable_original_slug(self):
        self.assertEqual(source_id(self.site, self.url), "trying-to-stop")
        with self.assertRaises(ValueError):
            source_id(self.site, "https://evil.example/forum/recovery-diaries/trying-to-stop/")
        with self.assertRaises(ValueError):
            source_id(self.site, self.url + "?page=2")
        with self.assertRaisesRegex(ValueError, "not_topic_url"):
            source_id(self.site, "https://community.gamcare.org.uk/forum/new-members-intros-forum/paged/2/")

    def test_realistic_discovery_filters_duplicates(self):
        page = ('<a class="wpforo-topic-title" href="#">not selected</a>'
                '<div class="wpforo-topic-title"><a href="/forum/recovery-diaries/trying-to-stop/">'
                'Trying to stop</a></div>'
                '<div class="wpforo-topic-title"><a href="/forum/recovery-diaries/trying-to-stop/">'
                'Duplicated</a></div>')
        self.assertEqual(discover(self.site,
                         "https://community.gamcare.org.uk/forum/recovery-diaries/",
                         page), {"trying-to-stop": self.url})
        self.assertFalse(discover(self.site,
                         "https://community.gamcare.org.uk/forum/recovery-diaries/",
                         page, excluded={"trying-to-stop"}))

    def test_topic_text_replies_and_count(self):
        data = parse_topic(self.site, "trying-to-stop", self.url, fixture())
        self.assertEqual(data["source_lang"], "en")
        self.assertEqual(len(data["comments"]), 2)
        self.assertEqual(collect.validate(data), 2)
        self.assertNotIn("replies", data["comments"][1])

    def test_no_truncating_missing_replies(self):
        with self.assertRaisesRegex(ValueError, "public_reply_count_mismatch"):
            parse_topic(self.site, "trying-to-stop", self.url,
                        fixture().replace("3 Posts", "4 Posts"))

    def test_no_invented_parent_relationship(self):
        self.assertEqual(len(parse_topic(self.site, "trying-to-stop", self.url,
                    fixture().replace("I hope", "@first_user I hope"))["comments"]), 2)

    def test_no_unparsed_pagination(self):
        page = fixture().replace("</body>", '<a class="next page-numbers" href="x">Next</a></body>')
        with self.assertRaisesRegex(ValueError, "multipage_thread"):
            parse_topic(self.site, "trying-to-stop", self.url, page)

    def test_reject_private_identifiers(self):
        page = fixture().replace("I hope you find support.", "My email is test@example.com")
        with self.assertRaisesRegex(ValueError, "personal_identifier"):
            parse_topic(self.site, "trying-to-stop", self.url, page)

    def test_permission_gate_is_explicit(self):
        source = {"approved": True, "parser_verified": True, "reuse_allowed": True}
        self.assertFalse(collect.available(source))
        source["permission_evidence"] = "signed-agreement-123"
        self.assertTrue(collect.available(source))
        source["approved"] = False
        self.assertFalse(collect.available(source))

    def test_exclusions_page_all(self):
        replies = iter([
            {"site": "gamcare", "items": [{"source_id": "a", "status": "completed"}], "next_cursor": "a"},
            {"site": "gamcare", "items": [{"source_id": "b", "status": "claimed"}], "next_cursor": None},
        ])
        with patch.object(collect, "api", side_effect=lambda *args: next(replies)) as mock:
            self.assertEqual(collect.excluded_ids("gamcare"), {"a": "completed", "b": "claimed"})
            self.assertEqual(mock.call_count, 2)

    def test_readback_verifies_flat_replies_without_order_assumption(self):
        draft = parse_topic(self.site, "trying-to-stop", self.url, fixture())
        details = {"topic": {"title": draft["title"], "body": draft["body"], "source_lang": "en"},
                   "comments": [
                       {"id": "comment-" + str(i), "body": x["body"], "source_lang": "en", "parent_comment_id": None}
                       for i, x in enumerate(reversed(draft["comments"]))
                   ], "next": None}
        with patch.object(collect, "api", return_value=details):
            self.assertTrue(collect.readback("aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee", draft, 2))


    def test_pending_review_rows_are_verified_in_dev_database_and_counted(self):
        draft={"title":"Gambling recovery","body":"Recovery in progress",
               "source_lang":"en","comments":[
                   {"body":"Public encouragement","source_lang":"en"},
                   {"body":"Shared three source links","source_lang":"en"},
                   {"body":"Another public reply","source_lang":"en"}]}
        topic_id="aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee"
        detail={"topic":{"title":draft["title"],"body":draft["body"],"source_lang":"en"},
                "comments":[
                    {"id":"a","body":"Public encouragement","source_lang":"en","parent_comment_id":None},
                    {"id":"c","body":"Another public reply","source_lang":"und","parent_comment_id":None}
                ],"next":None}
        proof={"site":"moneysavingexpert","source_id":"6200242","topic_id":topic_id,
               "status":"completed","duplicate":False,"total":3,
               "status_counts":{"published":2,"pending_review":1}}
        def fake_api(path):
            return proof if path.startswith("/api/collect/verification?") else detail
        with patch.object(collect,"api",side_effect=fake_api) as mock:
            self.assertTrue(collect.readback(topic_id,draft,3,"moneysavingexpert","6200242"))
            self.assertEqual(mock.call_count,2)

    def test_missing_replies_not_excused_without_db_pending_review_proof(self):
        draft={"title":"Gambling recovery","body":"Recovery in progress",
               "source_lang":"en","comments":[
                   {"body":"Published A","source_lang":"en"},
                   {"body":"Missing B","source_lang":"en"}]}
        topic_id="aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee"
        detail={"topic":{"title":draft["title"],"body":draft["body"],"source_lang":"en"},
                "comments":[
                    {"id":"a","body":"Published A","source_lang":"en","parent_comment_id":None}
                ],"next":None}
        for counts in ({"published":1},{"published":1,"blocked":1},
                       {"published":1,"pending_review":1}):
            proof={"site":"moneysavingexpert","source_id":"6200242","topic_id":topic_id,
                   "status":"completed","duplicate":False,
                   "total":2 if sum(counts.values())==2 else 1,
                   "status_counts":counts}
            # The last test case verifies that a pending-review record alone
            # is NOT sufficient when its source receipt does not match.
            if "pending_review" in counts:
                proof["status"]="claimed"
            with patch.object(collect,"api",side_effect=lambda path: (
                proof if path.startswith("/api/collect/verification?") else detail)):
                with self.assertRaisesRegex(ValueError,"readback_moderation_count_unverified"):
                    collect.readback(topic_id,draft,2,"moneysavingexpert","6200242")

    def test_atomic_claim_complete_with_mock_preview_and_readback(self):
        lease = "a" * 64
        calls = []
        def fake_api(path, body=None):
            calls.append((path, body))
            if path.endswith("/claim"):
                return {"results": [{"result": "granted", "lease_token": lease}]}
            if path.endswith("/complete"):
                self.assertEqual(body["source_id"], "trying-to-stop")
                self.assertEqual(body["lease_token"], lease)
                self.assertEqual(len(body["topic"]["comments"]), 2)
                return {"status": "completed", "topic_id":
                        "aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee",
                        "imported": {"topics": 1, "comments": 2}}
            raise AssertionError("unexpected API path " + path)
        with patch.object(collect, "api", side_effect=fake_api), \
                patch.object(collect, "http", return_value=fixture().encode()), \
                patch.object(collect, "readback", return_value=True) as verify:
            self.assertEqual(collect.collect_one(
                self.site, {}, "trying-to-stop", self.url, None), (1, 2, 0))
            verify.assert_called_once()
        self.assertEqual([p for p, _ in calls], [
            "/api/collect/claim", "/api/collect/complete"])

    def test_unverified_parsing_does_not_claim_or_write(self):
        calls = []
        def fake_api(path, body=None):
            calls.append(path)
            if path.endswith("/claim"):
                return {"results": [{"result": "granted",
                                     "lease_token": "b" * 64}]}
            if path.endswith("/release"):
                return {"status": "released"}
            raise AssertionError("unexpected API path: " + path)
        with patch.object(collect, "api", side_effect=fake_api), \
                patch.object(collect, "http", return_value=b"<html>incomplete</html>"):
            with self.assertRaisesRegex(ValueError, "forum_total_posts_unavailable"):
                collect.collect_one(self.site, {}, "trying-to-stop", self.url, None)
        self.assertEqual(calls, [])


    def test_readback_fetches_all_comment_pages(self):
        draft = {"title": "Gambling recovery update",
                 "body": "I am trying to quit online gambling.",
                 "source_lang": "en",
                 "comments": [{"body": "Response " + str(i), "source_lang": "en"}
                              for i in range(21)]}
        saved = {k: draft[k] for k in ("title", "body", "source_lang")}
        rows = [{"id": "cid-" + str(i), "body": "Response " + str(i),
                 "source_lang": "en", "parent_comment_id": None}
                for i in range(21)]
        pages = iter([
            {"topic": saved, "comments": rows[:20], "next": 200},
            {"topic": saved, "comments": rows[20:], "next": None},
        ])
        with patch.object(collect, "api", side_effect=lambda *_: next(pages)) as mock:
            self.assertTrue(collect.readback(
                "aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee", draft, 21))
            self.assertEqual(mock.call_count, 2)
            self.assertTrue(mock.call_args_list[1].args[0].endswith("?before=200"))


    def test_readback_allows_server_detected_language_not_import_hint(self):
        draft = {"title": "Online gambling recovery", "body": "I am starting to quit",
                 "source_lang": "en", "comments": [
                     {"body": "Wish you well", "source_lang": "en"},
                     {"body": "Keep going", "source_lang": "en"}]}
        result = {"topic": {"title": draft["title"], "body": draft["body"],
                            "source_lang": "und"},
                  "comments": [
                      {"id": "c1", "body": "Wish you well", "source_lang": "und",
                       "parent_comment_id": None},
                      {"id": "c2", "body": "Keep going", "source_lang": "en",
                       "parent_comment_id": None}],
                  "next": None}
        with patch.object(collect, "api", return_value=result):
            self.assertTrue(collect.readback(
                "aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee", draft, 2))

    def test_incomplete_source_raises_rejected_candidate_without_claim(self):
        calls = []
        def fake_api(path, body=None):
            calls.append(path)
            if path.endswith("/claim"):
                return {"results": [{"result": "granted",
                                     "lease_token": "x" * 64}]}
            if path.endswith("/release"):
                return {"status": "released"}
            raise AssertionError("unexpected API path " + path)
        with patch.object(collect, "api", side_effect=fake_api), \
                patch.object(collect, "http", return_value=b"<html></html>"):
            with self.assertRaises(collect.RejectedCandidate):
                collect.collect_one(self.site, {}, "trying-to-stop", self.url, None)
        self.assertEqual(calls, [])


    def test_audit_completed_uses_exact_published_full_body_readback(self):
        topic = parse_topic(self.site, "trying-to-stop", self.url, fixture())
        topic_id = "aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee"
        feed = {"topics": [{"id": topic_id, "title": topic["title"]}], "next": None}
        detail = {"topic": {"title": topic["title"], "body": topic["body"],
                            "source_lang": "en"},
                  "comments": [
                      {"id": "a", "body": topic["comments"][0]["body"],
                       "source_lang": "en", "parent_comment_id": None},
                      {"id": "b", "body": topic["comments"][1]["body"],
                       "source_lang": "und", "parent_comment_id": None}],
                  "next": None}
        def mock_api(url):
            if url.startswith("/api/topics?"):
                return feed
            if url == "/api/topics/" + topic_id:
                return detail
            raise AssertionError(url)
        with patch.object(collect, "api", side_effect=mock_api):
            self.assertEqual(collect.lookup_published_topic_id(topic), topic_id)
            collect.audit_completed(self.site, "trying-to-stop", self.url, topic, 2)

    def test_audit_missing_source_cannot_claim_as_verified(self):
        topic = parse_topic(self.site, "trying-to-stop", self.url, fixture())
        with patch.object(collect, "api", return_value={"topics": [], "next": None}):
            with self.assertRaisesRegex(ValueError, "completed_topic_not_visible"):
                collect.audit_completed(self.site, "trying-to-stop", self.url, topic, 2)


    def test_multi_page_gamcare_keeps_all_replies(self):
        from gambling_forums import parse_topic_pages
        def generate(page, total=26, pages=2):
            start = 0 if page == 1 else 20
            stop = min(20 * page, total)
            entries = []
            for index in range(start, stop):
                body = ("I lost money gambling and want to quit." if index == 0
                        else "Reply no. " + str(index))
                entries.append(
                    '<article class="wpforo-post" id="post-' + str(index) +
                    '"><div class="wpforo-post-content"><p>' + body +
                    '</p></div></article>')
            return ('<html><body><h1>Gambling recovery diary</h1>'
                    '<div class="wpf-topic-stat">' + str(total) + ' Posts</div>'
                    '<div>Page ' + str(page) + ' / ' + str(pages) + '</div>' +
                    ''.join(entries) + '</body></html>')
        first = generate(1)
        urls = []
        def fetch(url):
            urls.append(url)
            return generate(2)
        draft, meta = parse_topic_pages(
            self.site, "trying-to-stop", self.url, first, fetch)
        self.assertEqual(meta, {"source_total": 25, "captured": 25,
                                "capped": False, "pages": 2})
        self.assertEqual(len(draft["comments"]), 25)
        self.assertEqual(len(urls), 1)
        self.assertTrue(urls[0].endswith("/paged/2/"))

    def test_501_reply_thread_keeps_exactly_first_500(self):
        from gambling_forums import parse_topic_pages
        total = 502  # One original topic plus 501 actual replies.
        pages = 26
        def page(number):
            start = (number - 1) * 20
            stop = min(number * 20, total)
            entries = []
            for idx in range(start, stop):
                message = "Gambling support and recovery." if idx == 0 else (
                    "Original reply " + str(idx) + ".")
                entries.append('<article class="wpforo-post" id="post-' +
                               str(idx) + '"><div class="wpforo-post-content"><p>' +
                               message + '</p></div></article>')
            return ('<html><body><h1>My gambling recovery journey</h1>'
                    '<div class="wpf-topic-stat">502 Posts</div>'
                    '<div>Page ' + str(number) + ' / 26</div>' +
                    ''.join(entries) + '</body></html>')
        fetched = []
        def fetch(url):
            n = int(url.rstrip("/").rsplit("/", 1)[-1])
            fetched.append(n)
            return page(n)
        draft, meta = parse_topic_pages(
            self.site, "trying-to-stop", self.url, page(1), fetch)
        self.assertEqual(meta["source_total"], 501)
        self.assertEqual(meta["captured"], 500)
        self.assertTrue(meta["capped"])
        self.assertEqual(len(draft["comments"]), 500)
        self.assertEqual(draft["comments"][0]["body"], "Original reply 1.")
        self.assertEqual(draft["comments"][-1]["body"], "Original reply 500.")
        self.assertNotIn("Original reply 501.",
                         [c["body"] for c in draft["comments"]])
        self.assertEqual(fetched[-1], 26)
        self.assertEqual(collect.validate(draft), 500)

    def test_gamcare_missing_page_is_rejected_not_partial(self):
        from gambling_forums import parse_topic_pages
        initial = ('<html><h1>Gambling quit attempt</h1>'
                   '<div class="wpf-topic-stat">30 Posts</div>'
                   '<div>Page 1 / 2</div>'
                   '<article class="wpforo-post" id="p1">'
                   '<div class="wpforo-post-content">I want to quit gambling.</div>'
                   '</article></html>')
        with self.assertRaisesRegex(ValueError, "pagination_number_mismatch"):
            parse_topic_pages(self.site, "trying-to-stop", self.url, initial,
                              lambda url: initial)


    def test_preview_staging_schema_caps_500_and_keeps_source_total(self):
        import sqlite3
        database = sqlite3.connect(":memory:")
        database.execute("PRAGMA foreign_keys=ON")
        script = (Path(__file__).resolve().parents[1] /
                  "migrations/preview-only/0002_collector_long.sql").read_text(
                      encoding="utf-8")
        database.executescript(script)
        database.execute(
            "INSERT INTO collector_long_stages "
            "(site,source_id,topic_id,lease_hash,title,body,source_lang,"
            "source_lang_mode,topic_status,content_hash,source_total,"
            "target_count,capped) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
            ("gamcare", "example", "test-topic", "hash", "test", "body", "en",
             "auto", "published", "f"*64, 501, 500, 1))
        row = database.execute(
            "SELECT source_total,target_count,capped FROM collector_long_stages"
        ).fetchone()
        self.assertEqual(row, (501, 500, 1))
        with self.assertRaises(sqlite3.IntegrityError):
            database.execute(
                "INSERT INTO collector_long_replies "
                "(site,source_id,ordinal,id,body,source_lang,"
                "source_lang_mode,reply_status) VALUES(?,?,?,?,?,?,?,?)",
                ("gamcare", "example", 500, "reply-501", "text", "en",
                 "auto", "published"))
        for index in range(500):
            database.execute(
                "INSERT INTO collector_long_replies "
                "(site,source_id,ordinal,id,body,source_lang,"
                "source_lang_mode,reply_status) VALUES(?,?,?,?,?,?,?,?)",
                ("gamcare", "example", index, "reply-" + str(index), "text",
                 "en", "auto", "published"))
        self.assertEqual(database.execute(
            "SELECT COUNT(*) FROM collector_long_replies").fetchone()[0], 500)
        database.close()


if __name__ == "__main__":
    unittest.main()
