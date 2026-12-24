import unittest

import server


def review(prompt, glossary):
    source = "def read_price(record):\n    return record.price\n\ndef read_tax(record):\n    return record.tax\n"
    return server.analyze({"prompt": prompt, "glossary": glossary, "allow_external_ai": False, "ai_generated_files": ["v.py"],
                           "files": [{"path": "v.py", "content": source}]}, persist=False)


class GlossaryTests(unittest.TestCase):
    def test_vietnamese_phrase_maps_to_code_term(self):
        result = review("Trả về giá bán.", "giá bán = price")
        self.assertEqual(result["trace_links"][0]["line"], 2)
        self.assertEqual(result["trace_links"][0]["glossary_terms"], ["price"])
        self.assertEqual(result["glossary_entries"], 1)

    def test_phrase_must_match_whole_words(self):
        self.assertEqual(server.glossary_words("Trả về giá bán lẻ.", server.parse_glossary("giá = tax")), {"tax"})
        self.assertEqual(server.glossary_words("Trả về giáo án.", server.parse_glossary("giá = tax")), set())

    def test_without_glossary_links_are_unchanged(self):
        self.assertEqual(review("Return the price.", "")["trace_links"], review("Return the price.", None)["trace_links"])
        self.assertTrue(all(not link["glossary_terms"] for link in review("Return the price.", "")["trace_links"]))

    def test_rejects_invalid_glossary(self):
        with self.assertRaises(ValueError):
            server.parse_glossary(["price"])
        with self.assertRaises(ValueError):
            server.parse_glossary("a = b\n" * 3000)


if __name__ == "__main__":
    unittest.main()
