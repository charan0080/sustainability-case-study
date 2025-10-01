import unittest
from app import calculate_score, get_rating, generate_suggestions

class TestSustainability(unittest.TestCase):

    def test_calculate_score_default_weights(self):
        score = calculate_score(10, 80, 5)
        self.assertIsInstance(score, float)
        self.assertTrue(0 <= score <= 100)

    def test_calculate_score_custom_weights(self):
        weights = {"gwp":0.5, "circularity":0.3, "cost":0.2}
        score = calculate_score(10, 80, 5, weights)
        self.assertIsInstance(score, float)

    def test_get_rating(self):
        self.assertEqual(get_rating(85), "A")
        self.assertEqual(get_rating(70), "B")
        self.assertEqual(get_rating(55), "C")
        self.assertEqual(get_rating(40), "D")

    def test_generate_suggestions(self):
        data = {"transport":"air","materials":["Plastic"],"packaging":"Non-recyclable"}
        suggestions = generate_suggestions(data)
        self.assertIn("Avoid air transport", suggestions)
        self.assertIn("Reduce or replace plastic usage", suggestions)
        self.assertIn("Use recyclable/biodegradable packaging", suggestions)

if __name__ == "__main__":
    unittest.main()
