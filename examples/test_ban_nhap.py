from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from ban_nhap import KhoNhap


class BanNhapTest(unittest.TestCase):
    def test_hai_phien_va_khoi_phuc(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "nhap.db"
            mai, ha = KhoNhap(path), KhoNhap(path)
            try:
                self.assertEqual(mai.tao("G07", "a"), "da_tao")
                self.assertEqual(ha.tao("G07", "a"), "da_ton_tai")
                self.assertEqual(mai.sua("G07", 1, "b"), "cho_duyet")
                self.assertEqual(ha.duyet("G07", 1), "tu_choi_phien_ban_hoac_trang_thai")
                self.assertEqual(ha.duyet("G07", 2), "da_duyet")
                self.assertEqual(ha.duyet("G07", 3), "tu_choi_phien_ban_hoac_trang_thai")
            finally:
                mai.db.close()
                ha.db.close()
            kho = KhoNhap(path)
            try:
                self.assertEqual(kho.db.execute("SELECT ban FROM audit ORDER BY id").fetchall(),
                                 [(1,), (2,), (3,)])
            finally:
                kho.db.close()
