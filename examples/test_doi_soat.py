import unittest
from doi_soat import XUAT, NHAN, chay, doi_soat, fixture


class DoiSoatTest(unittest.TestCase):
    def test_bang(self):
        self.assertEqual(list(doi_soat(XUAT, NHAN)), [
            ("G07", "+1"), ("G08", "+0"), ("G09", "can_xac_minh_don_vi")
        ])

    def test_khong_quyen(self):
        self.assertEqual(chay("G07", set(), fixture), ("tu_choi", []))

    def test_buoc_thua_truong(self):
        def sai(_):
            return {"tool": "doc_phieu", "phieu": "G07", "extra": 1}
        self.assertEqual(chay("G07", {"G07"}, sai), ("tu_choi", []))

    def test_dung(self):
        status, audit = chay("G07", {"G07"}, fixture)
        self.assertEqual((status, len(audit)), ("cho_duyet", 1))

    def test_lap(self):
        status, audit = chay("G07", {"G07"}, lambda _: fixture(()), 2)
        self.assertEqual((status, len(audit)), ("het_ngan_sach", 2))
