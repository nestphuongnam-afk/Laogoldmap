"""Đối chiếu mỏ vệ tinh Stimson với lô giấy phép thăm dò: trong lô / ngoài lô (≤1 km, >1 km).

Dùng: python scripts/overlay.py <thư mục repo>   (chạy sau stimson.py, trước build_map.py)
Khoảng cách tính trên hệ UTM 48N (EPSG:32648) để ra mét.
"""
import csv, json, os, sys, collections
from shapely.geometry import shape
from shapely.ops import transform
from shapely.strtree import STRtree
from pyproj import Transformer

OUT = sys.argv[1]; DATA = os.path.join(OUT, "data")
tf = Transformer.from_crs(4326, 32648, always_xy=True).transform
lic = json.load(open(os.path.join(DATA, "exploration_licences_2024.geojson"), encoding="utf-8"))["features"]
lic = [f for f in lic if f.get("geometry")]
polys = [transform(tf, shape(f["geometry"])) for f in lic]
assert all(p.is_valid for p in polys), "ranh lô lỗi hình học: chạy lại clean.py"
tree = STRtree(polys)
mp = os.path.join(DATA, "stimson_mines_laos.geojson")
mines = json.load(open(mp, encoding="utf-8"))
vn = {r["Tinh"]: r["Tinh_VN"] for r in csv.DictReader(open(os.path.join(DATA, "tong_hop_theo_tinh.csv"), encoding="utf-8-sig"))}

for f in mines["features"]:
    p = f["properties"]
    pt = transform(tf, shape(f["geometry"]))
    i = int(tree.nearest(pt)); d = polys[i].distance(pt)
    lp = lic[i]["properties"]
    p["Vi_tri_lo"] = "Trong lô" if d == 0 else ("Ngoài lô ≤1 km" if d <= 1000 else "Ngoài lô >1 km")
    p["Lo_gan_nhat_ID"] = lp["OBJECTID"]
    p["Lo_gan_nhat_cty"] = lp.get("Cong_ty") or ""
    p["Lo_gan_nhat_ks"] = lp.get("Khoang_san_VN") or ""
    p["Lo_gan_nhat_co_vang"] = bool(lp.get("Co_vang"))
    p["Cach_lo_km"] = round(d / 1000, 2)
json.dump(mines, open(mp, "w", encoding="utf-8"), ensure_ascii=False)
rows = [f["properties"] for f in mines["features"]]
with open(os.path.join(DATA, "stimson_mines_laos.csv"), "w", encoding="utf-8-sig", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

S = collections.defaultdict(collections.Counter)
for p in rows:
    for k in (p["Tinh_ranh"], "TỔNG"):
        c = S[k]; c["Tong"] += 1; c[p["Vi_tri_lo"]] += 1
        if p["Moi_2024_2026"]: c["Moi"] += 1; c["Moi_ngoai"] += p["Vi_tri_lo"] != "Trong lô"
        if p["Vi_tri_lo"] == "Trong lô" and p["Lo_gan_nhat_co_vang"]: c["Trong_lo_vang"] += 1
hdr = ["Tinh", "Tinh_VN", "Tong_mo", "Trong_lo", "Trong_lo_co_vang", "Ngoai_lo_le_1km", "Ngoai_lo_tren_1km", "Moi_2024_2026", "Moi_2024_2026_ngoai_lo", "Ty_le_ngoai_lo_pct"]
order = sorted([k for k in S if k != "TỔNG"], key=lambda k: -S[k]["Tong"]) + ["TỔNG"]
with open(os.path.join(DATA, "mo_ve_tinh_trong_ngoai_lo_theo_tinh.csv"), "w", encoding="utf-8-sig", newline="") as fh:
    w = csv.writer(fh); w.writerow(hdr)
    for k in order:
        c = S[k]; out = c["Ngoài lô ≤1 km"] + c["Ngoài lô >1 km"]
        w.writerow([k, vn.get(k, k), c["Tong"], c["Trong lô"], c["Trong_lo_vang"], c["Ngoài lô ≤1 km"], c["Ngoài lô >1 km"], c["Moi"], c["Moi_ngoai"], round(100 * out / c["Tong"], 1)])
print(open(os.path.join(DATA, "mo_ve_tinh_trong_ngoai_lo_theo_tinh.csv"), encoding="utf-8-sig").read())
