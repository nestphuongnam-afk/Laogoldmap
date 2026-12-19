"""Lọc phần Lào trong bộ dữ liệu mỏ không phép dọc sông của Stimson Center (ảnh vệ tinh Planet Labs).

Dùng: python scripts/stimson.py raw/stimson_mines_all.csv <thư mục repo>
Nguồn: https://www.stimson.org/2025/mining-in-mainland-southeast-asia-river-basins-dashboard/
"""
import csv, json, os, sys
from shapely.geometry import shape, Point

SRC, OUT = sys.argv[1], sys.argv[2]
DATA = os.path.join(OUT, "data")
METHOD_VN = {
    "Alluvial Mining": "Sa khoáng (đào lòng/bãi sông)",
    "Heap Leach": "Ngâm chiết đống (heap leach)",
    "In-situ Leaching": "Ngâm chiết tại chỗ (đất hiếm)",
}
adm = [(f["properties"]["name"], shape(f["geometry"]))
       for f in json.load(open(os.path.join(DATA, "lao_provinces_simplified.geojson"), encoding="utf-8"))["features"]]

rows = [r for r in csv.DictReader(open(SRC, encoding="utf-8")) if r["Country"].strip() == "Laos"]
feats, out = [], []
for i, r in enumerate(rows, 1):
    lat, lon = float(r["Latitude"]), float(r["Longitude"])
    pt = Point(lon, lat)
    tinh = next((n for n, g in adm if g.contains(pt)), "")
    if not tinh:  # điểm sát biên: lấy tỉnh gần nhất trong 2 km
        n, g = min(adm, key=lambda a: a[1].distance(pt))
        tinh = n if g.distance(pt) < 0.02 else ""
    yr = r["Year"].strip()
    p = {
        "ID": i,
        "Phuong_phap": r["Method"].strip(),
        "Phuong_phap_VN": METHOD_VN.get(r["Method"].strip(), r["Method"].strip()),
        "Kim_loai": r["Metal"].strip() or "Không ghi",
        "Nam_xuat_hien": yr,
        "Moi_2024_2026": yr in ("2024", "2025", "2026"),
        "Tinh_nguon": r["Province"].strip(),
        "Tinh_ranh": tinh,
        "Luu_vuc": r["Basin"].strip(),
        "Luu_vuc_phu": r["Sub-Basin"].strip(),
        "Nguon": r["Source"].strip(),
        "Cap_nhat": r["Last Updated"].strip()[:10],
        "Lat": round(lat, 5), "Lon": round(lon, 5),
    }
    out.append(p)
    feats.append({"type": "Feature", "properties": p, "geometry": {"type": "Point", "coordinates": [round(lon, 5), round(lat, 5)]}})

with open(os.path.join(DATA, "stimson_mines_laos.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
with open(os.path.join(DATA, "stimson_mines_laos.geojson"), "w", encoding="utf-8") as f:
    json.dump({"type": "FeatureCollection", "features": feats}, f, ensure_ascii=False)
miss = sum(1 for p in out if not p["Tinh_ranh"])
print(len(out), "điểm Lào;", sum(p["Moi_2024_2026"] for p in out), "điểm 2024-2026;", miss, "điểm không gán được tỉnh")
