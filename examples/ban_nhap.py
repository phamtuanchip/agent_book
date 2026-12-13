"""Offline draft review with optimistic concurrency. No external delivery."""
import sqlite3


class KhoNhap:
    def __init__(self, path):
        self.db = sqlite3.connect(path)
        with self.db:
            self.db.execute("""CREATE TABLE IF NOT EXISTS nhap(
                phieu TEXT PRIMARY KEY, ban INTEGER NOT NULL,
                trang_thai TEXT NOT NULL, noi_dung TEXT NOT NULL)""")
            self.db.execute("""CREATE TABLE IF NOT EXISTS audit(
                id INTEGER PRIMARY KEY, phieu TEXT, ban INTEGER, su_kien TEXT)""")

    def tao(self, phieu, noi_dung):
        with self.db:
            cur = self.db.execute("INSERT OR IGNORE INTO nhap VALUES (?,1,'cho_duyet',?)",
                                  (phieu, noi_dung))
            if cur.rowcount:
                self.db.execute("INSERT INTO audit(phieu,ban,su_kien) VALUES (?,1,'tao')",
                                (phieu,))
                return "da_tao"
            return "da_ton_tai"

    def sua(self, phieu, ban, noi_dung):
        return self._doi(phieu, ban, "cho_duyet", noi_dung)

    def duyet(self, phieu, ban):
        return self._doi(phieu, ban, "da_duyet", None)

    def _doi(self, phieu, ban, trang_thai, noi_dung):
        with self.db:
            cur = self.db.execute("""UPDATE nhap SET ban=ban+1, trang_thai=?,
                noi_dung=COALESCE(?,noi_dung)
                WHERE phieu=? AND ban=? AND trang_thai='cho_duyet'""",
                (trang_thai, noi_dung, phieu, ban))
            if cur.rowcount == 0:
                return "tu_choi_phien_ban_hoac_trang_thai"
            self.db.execute("INSERT INTO audit(phieu,ban,su_kien) VALUES (?,?,?)",
                            (phieu, ban+1, trang_thai))
            return trang_thai


if __name__ == "__main__":
    kho = KhoNhap(":memory:")
    print(kho.tao("G07", "Nho xac nhan so kien."))
    print(kho.tao("G07", "Nho xac nhan so kien."))
    print(kho.sua("G07", 1, "Nho xac nhan don vi tren G07."))
    print(kho.duyet("G07", 1))
    print(kho.duyet("G07", 2))
    print("audit", kho.db.execute("SELECT count(*) FROM audit").fetchone()[0])
