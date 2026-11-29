from datetime import date
import unittest

from regles import *


class T(unittest.TestCase):
    def test_1(self):
        self.assertEqual(amende_facture_hors_plateforme(3, False, False), 15_000)
        self.assertEqual(amende_facture_hors_plateforme(1000, False, False), 1_500_000)
        self.assertEqual(amende_facture_hors_plateforme(300, False, False), 1_500_000)
        self.assertEqual(amende_facture_hors_plateforme(5, True, True), 0)
        self.assertEqual(amende_facture_hors_plateforme(5, True, False), 25_000)
        self.assertEqual(amende_facture_hors_plateforme(5, False, True), 25_000)

    def test_2(self):
        self.assertEqual(amende_ereporting(2, False, False), 100_000)
        self.assertEqual(amende_ereporting(30, False, False), 1_500_000)
        self.assertEqual(amende_ereporting(31, False, False), 1_500_000)
        self.assertEqual(amende_ereporting(4, True, True), 0)

    def test_3(self):
        f, e = date(2026, 3, 15), date(2026, 5, 2)
        self.assertEqual(periode_exigibilite_service(f, e, False), "2026-05")
        self.assertEqual(periode_exigibilite_service(f, e, True), "2026-03")
        self.assertIsNone(periode_exigibilite_service(f, None, False))
        self.assertEqual(periode_exigibilite_service(f, None, True), "2026-03")

    def test_4(self):
        self.assertEqual(date_limite_imputation(2024), date(2026, 12, 31))

    def test_5(self):
        self.assertTrue(cadeau_deductible(7300))
        self.assertFalse(cadeau_deductible(7301))

    def test_6_7(self):
        self.assertEqual(interet_retard(100_000, 10, False), 2_000)
        self.assertEqual(interet_retard(100_000, 10, True), 1_000)
        self.assertEqual(interet_retard(12_345, 1, False), 25)  # 24.69
        self.assertEqual(interet_retard_regularisation_controle(100_000, 10), 1_400)

    def test_8(self):
        self.assertEqual(amende_autoliquidation(200_000, 1), 10_000)
        self.assertEqual(amende_autoliquidation(200_000, 0.4), 4_000)
        self.assertEqual(amende_autoliquidation(200_000, 0), 0)

    def test_9(self):
        self.assertTrue(lic_exoneree(True, True))
        self.assertFalse(lic_exoneree(True, False))
        self.assertFalse(lic_exoneree(False, True))

    def test_10(self):
        self.assertEqual(amende_fec_non_conforme(0), 500_000)
        self.assertEqual(amende_fec_non_conforme(4_000_000), 500_000)
        self.assertEqual(amende_fec_non_conforme(10_000_000), 1_000_000)


if __name__ == "__main__":
    unittest.main()
