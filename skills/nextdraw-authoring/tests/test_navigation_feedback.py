"""Navegación por hechos observados, sin motor ni archivos de escena."""
import unittest

from test_nextdraw import ROOT, route, router


class NavigationFeedback(unittest.TestCase):
    def test_free_deck_preserves_destination_and_links_to_layout(self):
        caps = [*router.WASM, "wasm.deck", "wasm.deckPreview", "wasm.documentRevision"]
        for target, decision, links in [
            ("new", "plan-scene", ["deck", "precision", "runtime"]),
            ("file", "inspect-original", ["edit", "deck", "precision"]),
            ("live", "missing-live-operation", ["discover", "deck", "precision"]),
        ]:
            with self.subTest(target=target):
                result = route("deck", target=target, layout="free", available=caps)
                self.assertEqual(result["decision"], decision)
                self.assertEqual([link["id"] for link in result["_links"]], links)
        self.assertEqual(route("deck", available=caps)["decision"], "plan-deck")

    def test_pending_signal_selects_only_relevant_checks(self):
        for signal, decision, links in [
            ("edgeThroughNode", "inspect-edge", ["review"]),
            ("free-text", "verify-text", ["precision", "review"]),
            ("oversize-preview", "preview-frame", ["review"]),
        ]:
            with self.subTest(signal=signal):
                result = route("review", review=signal, stage="produced")
                self.assertTrue(result["advisory"])
                self.assertEqual(result["decision"], decision)
                self.assertEqual([link["id"] for link in result["_links"]], links)
                for link in result["_links"]:
                    self.assertTrue((ROOT / link["href"]).is_file())

    def test_failures_win_over_pending_checks_and_checks_prevent_finish(self):
        for stage, decision in [
            ("stale", "inspect-again"), ("blocked", "report-limit"),
            ("refused", "diagnose-refusal"), ("verified", "verify-text"),
        ]:
            self.assertEqual(route("deck", stage=stage, review="free-text")["decision"], decision)
        self.assertEqual(route("deck", stage="verified")["decision"], "finish")

    def test_rejects_unrecognised_signals_and_whole_reports(self):
        for value in (None, "other", False, ["free-text"], {"findings": []}):
            with self.subTest(value=value), self.assertRaises(ValueError):
                route("review", review=value)
