"""Reconcile a synthetic CSV, review its draft and read the audit."""
from ban_nhap import KhoNhap
from doi_soat import XUAT, NHAN, chay, doi_soat, fixture


def run(kho, quyen):
    delta = dict(doi_soat(XUAT, NHAN))["G07"]
    status, evidence = chay("G07", quyen, fixture)
    lines = [f"G07 {delta}", status]
    if status != "cho_duyet":
        return lines
    phieu, note = evidence[-1]
    lines.append(kho.tao(phieu, f"{delta}: {note}"))
    lines.append(kho.sua(phieu, 1, f"{delta}: {note} Nho xac nhan don vi."))
    lines.append(kho.duyet(phieu, 1))
    lines.append(kho.duyet(phieu, 2))
    for version, event in kho.db.execute(
        "SELECT ban,su_kien FROM audit WHERE phieu=? ORDER BY id", (phieu,)
    ):
        lines.append(f"{version} {event}")
    return lines


if __name__ == "__main__":
    kho = KhoNhap(":memory:")
    try:
        print(*run(kho, {"G07"}), sep="\n")
    finally:
        kho.db.close()
