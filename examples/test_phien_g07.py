import unittest

from ban_nhap import KhoNhap
from phien_g07 import run


class PhienTest(unittest.TestCase):
    def setUp(self):
        self.kho = KhoNhap(":memory:")
        self.addCleanup(self.kho.db.close)

    def test_output(self):
        self.assertEqual(run(self.kho, {"G07"}), ["G07 +1", "cho_duyet",
            "da_tao", "cho_duyet", "tu_choi_phien_ban_hoac_trang_thai",
            "da_duyet", "1 tao", "2 cho_duyet", "3 da_duyet"])

    def test_denied(self):
        self.assertEqual(run(self.kho, set()), ["G07 +1", "tu_choi"])
        self.assertEqual(self.kho.db.execute("SELECT count(*) FROM nhap").fetchone(), (0,))
