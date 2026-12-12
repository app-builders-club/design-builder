import unittest

from reference_fallback import advance_page, select_references


def page(offset, total, ids, *, truncated=False):
    return {
        "offset": offset, "total_count": total, "limit": 12,
        "items": [{"id": identifier} for identifier in ids],
        "meta": {"truncated": truncated},
    }


class ExactListPaginationTests(unittest.TestCase):
    def test_truncated_response_advances_by_actual_length(self):
        first = advance_page(page(0, 3, ["a"], truncated=True), 0, [], 48)
        self.assertEqual(first["status"], "more")
        self.assertEqual(first["next_offset"], 1)
        second = advance_page(
            page(1, 3, ["b", "c"]), first["next_offset"], ["a"], 48,
            expected_total=first["total_count"],
        )
        self.assertEqual(second["status"], "complete")

    def test_empty_page_with_expected_remaining_is_incomplete(self):
        for payload in (page(1, 3, []), page(1, 0, []), page(1, 1, [], truncated=True)):
            with self.subTest(payload=payload):
                result = advance_page(payload, 1, ["a"], 48, expected_total=3)
                self.assertEqual(result["status"], "incomplete")
                self.assertIsNone(result["next_offset"])

    def test_empty_scan_and_no_progress_are_distinct(self):
        empty = advance_page(page(0, 0, []), 0, [], 48)
        duplicate = advance_page(page(1, 3, ["a"]), 1, ["a"], 48)
        self.assertEqual(empty["status"], "complete")
        self.assertEqual(duplicate["status"], "incomplete")

    def test_invalid_transport_payload_cannot_look_like_empty_catalog(self):
        for payload in (None, [], {"isError": True}, {"items": [{"id": 42}]}):
            with self.subTest(payload=payload):
                result = advance_page(payload, 0, [], 48)
                self.assertEqual(result["status"], "incomplete")
                self.assertIsNone(result["next_offset"])

    def test_scan_cap_returns_collected_items_and_incomplete_status(self):
        result = advance_page(page(1, 3, ["b"]), 1, ["a"], 2)
        self.assertEqual(result["items"], [{"id": "b"}])
        self.assertEqual(result["status"], "incomplete")
        self.assertIsNone(result["next_offset"])


class LegacyRankingTests(unittest.TestCase):
    def test_ranks_dark_pricing_hard_matches_by_relevance_and_structure(self):
        # Exact list already applied page_type=pricing and the hard dark appearance.
        cards = {
            "id": "a-dark-cards", "appearance": "dark", "industry": "software",
            "good_for_product_types": ["b2b_saas"],
            "section_order": ["hero", "pricing_cards", "comparison_table"],
            "screenshot_path": "images/pricing/cards.png",
            "url_guess": "https://guess.invalid/pricing",
        }
        clone = {**cards, "id": "b-dark-cards", "style_family": "brutalist"}
        other = {
            **cards, "id": "z-dark-fintech-estimator", "industry": "fintech",
            "section_order": ["calculator", "recommended_plan"],
            "screenshot_path": "https://preview.invalid/pricing.png",
        }
        selected = select_references(
            [cards, clone, other], {"industry": "fintech", "good_for_product_type": "b2b_saas"}, 3,
        )
        self.assertEqual([item["id"] for item in selected], [other["id"], cards["id"]])
        self.assertEqual(selected[0]["media"]["preview_status"], "unverified")
        self.assertEqual(selected[1]["media"], {
            "source_url": None, "source_url_guess": cards["url_guess"],
            "preview_url": None, "preview_status": "server_local",
        })

    def test_unknown_structures_and_unusable_paths_do_not_fill_the_list(self):
        results = select_references([
            {"id": "a", "screenshot_path": "https://user@preview.invalid/asset.png"},
            {"id": "b", "screenshot_path": "file:///tmp/private.png"},
            {"id": "c", "error_code": "NOT_FOUND"},
        ], {}, 3)
        self.assertEqual([result["id"] for result in results], ["a"])
        self.assertFalse(results[0]["structure_known"])
        self.assertEqual(results[0]["media"]["preview_status"], "missing")
        self.assertIsNone(results[0]["media"]["preview_url"])

    def test_decoration_does_not_split_structures_but_string_interactions_do(self):
        common = {"section_order": ["pricing"]}
        records = [
            {**common, "id": "a", "sections": [{"layout": "red branded cards"}]},
            {**common, "id": "b", "sections": [{"layout": "blue fancy cards"}]},
            {**common, "id": "c", "sections": [{"layout": "purple cards"}]},
            {**common, "id": "x", "sections": [{"layout": "cards"}],
             "interaction_cues": ["Toggle monthly and annual billing"]},
            {**common, "id": "z", "sections": [{"layout": "calculator"}]},
        ]
        self.assertEqual(
            [item["id"] for item in select_references(records, {}, 3)],
            ["a", "x", "z"],
        )


if __name__ == "__main__":
    unittest.main()
