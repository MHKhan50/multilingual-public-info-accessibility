import unittest
from accessibility import simplify_english, draft_phrasebook_translation, preservation_check

class AccessibilityTests(unittest.TestCase):
    def test_simplifier_keeps_sentence_content(self):
        self.assertEqual(simplify_english("First sentence. Second sentence!"),
                         "First sentence.\nSecond sentence!")

    def test_phrasebook_marks_unknown_sentence(self):
        result = draft_phrasebook_translation("Keep your family together. Unknown notice.", "ur")
        self.assertTrue(result["review_required"])
        self.assertEqual(len(result["unsupported_sentences"]), 1)

    def test_preservation_flags_missing_number(self):
        result = preservation_check("Call 112. Visit https://example.org", "Call emergency services.")
        self.assertTrue(result["review_required"])
        self.assertIn("112", result["missing_items"]["numbers"])

if __name__ == "__main__":
    unittest.main()
