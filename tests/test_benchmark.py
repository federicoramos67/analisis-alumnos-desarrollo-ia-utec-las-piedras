import unittest
from src.benchmark import Observation, analyze, parse_text, quantile, validate, histogram


class BenchmarkTests(unittest.TestCase):
    def test_extract_and_discard_identifiers(self):
        text = "1 Persona Objetivo 12345678 91.18% Aprobado Turno matutino\n2 Persona Ejemplo 12345 / L123456 95% Aprobado Turno vespertino"
        rows = parse_text(text, "Persona Objetivo")
        self.assertEqual(rows, [Observation(91.18, "matutino", True), Observation(95, "vespertino")])
        self.assertNotIn("12345678", repr(rows))

    def test_quantile_interpolation(self):
        self.assertAlmostEqual(quantile([10, 20, 30, 40], .25), 17.5)

    def test_rank_ties_and_percentile(self):
        rows = [Observation(90, "matutino", True), Observation(90, "vespertino"),
                Observation(95, "vespertino"), Observation(80, "matutino")]
        result = analyze(rows, 4)
        self.assertEqual(result["benchmark"]["rank"], 2)
        self.assertEqual(result["benchmark"]["ties_including_target"], 2)
        self.assertEqual(result["benchmark"]["percentile_rank_le_pct"], 75)
        self.assertAlmostEqual(result["overall"]["pass_rate_pct"], 100)

    def test_histogram_covers_boundaries(self):
        bands = histogram([0, 70, 80, 90, 95, 100])
        self.assertEqual(sum(b["count"] for b in bands), 6)
        self.assertAlmostEqual(sum(b["share_pct"] for b in bands), 100)

    def test_missing_target_rejected(self):
        with self.assertRaises(ValueError):
            validate([Observation(90, "matutino"), Observation(90, "vespertino")])

    def test_wrong_count_rejected(self):
        with self.assertRaises(ValueError):
            validate([Observation(90, "matutino", True), Observation(90, "vespertino")], 81)

    def test_inconsistent_approval_rejected(self):
        with self.assertRaises(ValueError):
            parse_text("1 Persona Objetivo 12345678 60% Aprobado Turno matutino", "Persona Objetivo")

    def test_duplicate_rows_rejected(self):
        with self.assertRaises(ValueError):
            parse_text("1 Persona Objetivo 12345678 90% Aprobado Turno matutino\n1 Persona Ejemplo 23456789 80% Aprobado Turno vespertino", "Persona Objetivo")


if __name__ == "__main__":
    unittest.main()

