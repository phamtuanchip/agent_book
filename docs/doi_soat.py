"""Doi soat hai bang tong hop. Chay bang Python 3.9 tro len."""
import csv
from io import StringIO

XUAT = "phieu,don_vi,so_luong\nG07,kien,3\nG08,kien,2\nG09,kien,1\n"
NHAN = "phieu,don_vi,so_luong\nG07,kien,2\nG08,kien,2\nG09,thung,1\n"
CHUNG_TU = {"G07": "Bien nhan ghi 2 kien. Chua co phieu bo sung."}


def doc_bang(text):
    bang = {}
    rows = csv.DictReader(StringIO(text))
    if rows.fieldnames != ["phieu", "don_vi", "so_luong"]:
        raise ValueError("sai_schema")
    for row in rows:
        key = row["phieu"]
        if not key or key in bang or None in row:
            raise ValueError("phieu_khong_hop_le")
        count = int(row["so_luong"])
        if count < 0 or not row["don_vi"]:
            raise ValueError("dong_khong_hop_le")
        bang[key] = (row["don_vi"], count)
    return bang


def doi_soat(xuat, nhan):
    a, b = doc_bang(xuat), doc_bang(nhan)
    for key in sorted(a.keys() | b.keys()):
        if key not in a or key not in b:
            yield key, "thieu_dong"
        elif a[key][0] != b[key][0]:
            yield key, "can_xac_minh_don_vi"
        else:
            yield key, format(a[key][1] - b[key][1], "+d")


def chay(phieu, duoc_doc, chon_buoc, gioi_han=3):
    """chon_buoc nhan ban sao lich su va tra ve de nghi dang dict."""
    audit = []
    for _ in range(gioi_han):
        buoc = chon_buoc(tuple(audit))
        if buoc == {"tool": "ket_thuc"}:
            return "cho_duyet", audit
        if buoc != {"tool": "doc_phieu", "phieu": phieu} or phieu not in duoc_doc:
            return "tu_choi", audit
        audit.append((phieu, CHUNG_TU.get(phieu, "thieu_chung_tu")))
    return "het_ngan_sach", audit


def fixture(lich_su):
    if lich_su:
        return {"tool": "ket_thuc"}
    return {"tool": "doc_phieu", "phieu": "G07"}


if __name__ == "__main__":
    for phieu, ket_qua in doi_soat(XUAT, NHAN):
        print(phieu, ket_qua)
    state, events = chay("G07", {"G07"}, fixture)
    print(state, *events[0], sep=" | ")
