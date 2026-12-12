import unittest

from flowos_swarm.library import Library


DOC = """
The Discovery Gate is a discipline: no objective enters delivery without empathy first.

The Weekly Sync replaces five daily standups with one weekly meeting of thirty to sixty minutes.

A Retrospective has one non-negotiable output: a single action owned by someone.
"""


class LibraryTest(unittest.TestCase):
    def setUp(self):
        self.lib = Library()
        self.lib.add_document("book", DOC)

    def test_search_ranks_relevant_chunk_first(self):
        hits = self.lib.search("Discovery Gate validation", k=1)
        self.assertEqual(len(hits), 1)
        self.assertIn("Discovery Gate", hits[0].text)

    def test_grounded_answer_cites_source(self):
        answer = self.lib.grounded_answer("Agent", "weekly sync standup")
        self.assertIn("book#", answer)
        self.assertIn("Weekly Sync", answer)

    def test_no_grounding_returns_message(self):
        answer = self.lib.grounded_answer("Agent", "quantum entanglement")
        self.assertIn("No grounding found", answer)


if __name__ == "__main__":
    unittest.main()
