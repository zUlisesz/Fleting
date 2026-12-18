"""Lógica pura: datos, materiales, búsqueda y detalle (sin ventana)."""

from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from data import load_dataset
from materials import (
    INVALID_SYMBOLS, analyze_combination, build_detail, classify_valences,
    matching_symbols, normalize_symbol,
)


class MaterialsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dataset = load_dataset()

    def test_dataset_covers_the_118_elements_and_every_table_symbol(self):
        symbols = {s for row in self.dataset.table for s in row if s}
        self.assertEqual(len(self.dataset.elements), 118)
        self.assertEqual(symbols, set(self.dataset.elements))

    def test_every_category_has_a_gradient(self):
        categories = {e.category for e in self.dataset.elements.values()}
        self.assertLessEqual(categories, set(self.dataset.gradients))

    def test_normalize_symbol(self):
        self.assertEqual(normalize_symbol("  sI "), "Si")
        self.assertEqual(normalize_symbol(None), "")

    def test_classification_rules(self):
        cases = {
            (4, 4): "Intrínseco", (4, 5): "Tipo N", (5, 4): "Tipo N", (3, 4): "Tipo P",
            (1, 2): "Conductor", (6, 1): "Aislante", (5, 5): "Mixtas",
        }
        for (a, b), expected in cases.items():
            with self.subTest(a=a, b=b):
                self.assertIn(expected, classify_valences(a, b))

    def test_analysis_of_known_dopants(self):
        self.assertIn("Tipo N", analyze_combination(self.dataset.elements, "si", "P").message)
        self.assertIn("Tipo P", analyze_combination(self.dataset.elements, "Si", "b").message)
        self.assertIn("Intrínseco", analyze_combination(self.dataset.elements, "Si", "Ge").message)

    def test_analysis_rejects_unknown_symbols(self):
        result = analyze_combination(self.dataset.elements, "Si", "Zz")
        self.assertFalse(result.ok)
        self.assertEqual(result.message, INVALID_SYMBOLS)

    def test_search_matches_symbol_or_name_and_empty_means_no_filter(self):
        elements = self.dataset.elements
        self.assertIsNone(matching_symbols(elements, "  "))
        self.assertIn("Fe", matching_symbols(elements, "hierro"))
        self.assertIn("Na", matching_symbols(elements, "na"))

    def test_detail_formats_properties_and_keeps_integer_masses(self):
        detail = build_detail(self.dataset.elements["Tc"])
        self.assertEqual(detail.title, "Tc — Tecnecio")
        self.assertIn("Masa: 98 u", detail.info)
        self.assertIn("Configuración Electrónica:", detail.chemistry)


if __name__ == "__main__":
    unittest.main()
