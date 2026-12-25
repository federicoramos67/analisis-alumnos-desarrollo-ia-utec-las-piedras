import unittest
from analizar import analizar, estadisticas, porcentaje


class Pruebas(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = analizar()

    def test_reconciliacion_turnos(self):
        self.assertEqual(self.r["n"], 81)
        self.assertEqual(sum(self.r["estadisticas"][g]["n"] for g in ("matutino", "vespertino")), 81)

    def test_tasa_aprobacion(self):
        self.assertEqual(self.r["umbrales"][0]["porcentaje"], 100)

    def test_media_y_desviacion(self):
        g = self.r["estadisticas"]["general"]
        self.assertAlmostEqual(g["media"], 90.50148148148148)
        self.assertAlmostEqual(g["desviacion"], 6.779343919440297)

    def test_cuantiles_origen(self):
        g = self.r["estadisticas"]["general"]
        self.assertEqual(g["p50"], 92.93)
        self.assertEqual(g["p75"], 96.26)
        self.assertAlmostEqual(g["iqr"], 10.35)

    def test_umbrales(self):
        self.assertEqual([x["cantidad"] for x in self.r["umbrales"]], [81, 74, 49, 30, 11])
        self.assertEqual(self.r["debajo_80"], 7)
        self.assertEqual(self.r["debajo_90"], 32)

    def test_cercania_medias(self):
        self.assertLess(abs(self.r["comparacion"]["diferencia_media_mat_menos_ves"]), 0.03)

    def test_mediana_no_equivale_media(self):
        self.assertAlmostEqual(self.r["comparacion"]["diferencia_mediana_ves_menos_mat"], 2.115)

    def test_frecuencias_suman_100(self):
        for grupo in self.r["distribucion"].values():
            self.assertAlmostEqual(sum(r["porcentaje"] for r in grupo), 100)

    def test_momento_invalido(self):
        with self.assertRaises(ValueError):
            estadisticas(2, 5000, 1)

    def test_porcentaje(self):
        self.assertAlmostEqual(porcentaje(30, 81), 37.03703703703704)


if __name__ == "__main__":
    unittest.main()
