"""Làm sạch bộ dữ liệu Map_WFL1 (Lào) tải từ ArcGIS FeatureServer.

Đầu vào: raw/*.geojson, raw/T25.json, raw/adm1.geojson (ranh tỉnh geoBoundaries gbOpen).
Đầu ra:  out/data/*.geojson, out/data/*.csv, out/data/qa_report.json
"""
import csv, json, os, re, sys
from collections import Counter
from shapely import set_precision
from shapely.geometry import shape, mapping, MultiPolygon
from shapely.validation import make_valid
from pyproj import Geod

RAW, OUT = sys.argv[1], sys.argv[2]
DATA = os.path.join(OUT, "data")
os.makedirs(DATA, exist_ok=True)
geod = Geod(ellps="WGS84")

def load(name):
    with open(os.path.join(RAW, name), encoding="utf-8") as f:
        return json.load(f)

def dump(obj, name):
    with open(os.path.join(DATA, name), "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, separators=(",", ":"))

def write_csv(rows, name):
    if not rows:
        return
    keys = list(rows[0].keys())
    with open(os.path.join(DATA, name), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)

def rnd(coords, nd=6):
    if isinstance(coords, (int, float)):
        return round(coords, nd)
    return [rnd(c, nd) for c in coords]

def fix_geom(g):
    """Sửa hình học lỗi theo quy tắc chẵn-lẻ (vòng lồng bên trong là lỗ), chỉ giữ phần đa giác.

    Không dùng buffer(0): nó lấp mất lỗ và làm sai diện tích so với số khai trong nguồn.
    """
    g = set_precision(make_valid(g), 1e-6)
    polys = [x for x in getattr(g, "geoms", [g]) for x in getattr(x, "geoms", [x]) if x.geom_type == "Polygon"]
    g = polys[0] if len(polys) == 1 else MultiPolygon(polys)
    assert g.is_valid and not g.is_empty
    return g

def clean_str(v):
    if v is None:
        return ""
    v = str(v).strip()
    return re.sub(r"\s+", " ", v)

VN_PROV = {
    "Attapeu": "Attapư", "Bokeo": "Bò Kẹo", "Bolikhamsai": "Bolikhămxay",
    "Champasak": "Chămpasắc", "Houaphan": "Hủa Phăn", "Khammouane": "Khăm Muộn",
    "Luang Namtha": "Luông Nặm Thà", "Luang Prabang": "Luông Pha Bang",
    "Oudomxay": "U Đôm Xay", "Phongsaly": "Phông Xa Lỳ", "Salavan": "Salavan",
    "Savannakhet": "Savannakhẹt", "Vientiane": "Viêng Chăn (tỉnh)",
    "Vientiane Capital": "Thủ đô Viêng Chăn", "Xaignabouli": "Xay Nhạ Bu Ly",
    "Xaisomboun": "Xaysômbun", "Xekong": "Sê Kông", "Xiangkhouang": "Xiêng Khoảng",
}
# Tên tỉnh tiếng Lào (kể cả lỗi chính tả có trong dữ liệu) -> tên chuẩn tiếng Anh.
LAO_PROV = {
    "ອັດຕະປື": "Attapeu", "ອັດຕາປື": "Attapeu", "ບໍ່ແກ້ວ": "Bokeo",
    "ບໍລິຄໍາໄຊ": "Bolikhamsai", "ຈໍາປາສັກ": "Champasak", "ຫົວພັນ": "Houaphan",
    "ຄໍາມ່ວນ": "Khammouane", "ຄໍ່າມ່ວນ": "Khammouane", "ຫຼວງນໍ້າທາ": "Luang Namtha",
    "ຫຼວງພະບາງ": "Luang Prabang", "ອຸດົມໄຊ": "Oudomxay", "ຜົ້ງສາລີ": "Phongsaly",
    "ແຂວງຜົ້ງສາລີ": "Phongsaly", "ສາລະວັນ": "Salavan", "ສະຫວັນນະເຂດ": "Savannakhet",
    "ສະຫວັນນິເຂດ": "Savannakhet", "ສະຫວັນ": "Savannakhet", "ວຽງຈັນ": "Vientiane",
    "ວຽຈັນ": "Vientiane", "ນະຄອນຫຼວງວຽງຈັນ": "Vientiane Capital",
    "ນະຄອຫຼວງວຽງຈັນ": "Vientiane Capital", "ນະຄອນຫຼວງ": "Vientiane Capital",
    "ໄຊຍະບູລີ": "Xaignabouli", "ໄຊສົມບູນ": "Xaisomboun", "ເຊກອງ": "Xekong",
    "ຊຽງຂວາງ": "Xiangkhouang", "ຊຽງຂວວາງ": "Xiangkhouang",
}
# Từ khoáng sản tiếng Lào -> tiếng Việt. Chỉ ghi những từ chắc chắn; từ lạ giữ nguyên.
LAO_MIN = [
    ("ແຮ່ທາດຫາຍາກ", "Đất hiếm"), ("ແຮ່ຫາຍາກ", "Đất hiếm"), ("ທາດຫາຍາກ", "Đất hiếm"),
    ("ແຮ່ເກືອໂປຕາສ", "Muối kali"), ("ປູນດິນໜຽວລາເຕຣິດ", "Laterit (nguyên liệu xi măng)"),
    ("ແກ້ວຊັບຟາຍ", "Saphia"), ("ຫີນປາໂກດິດ", "Pagodit"), ("ຫີນກາບໂບຣ", "Gabro"),
    ("ຫີນມາໂບ", "Đá hoa"), ("ມາໂບ", "Đá hoa"), ("ຫີນປູນ", "Đá vôi"),
    ("ຖ່ານຫີນ", "Than đá"), ("ຖ່ານຫິນ", "Than đá"), ("ຖ່ານຫີ", "Than đá"),
    ("ອັງຕີມອນ", "Antimon"), ("ສັງກະສີ", "Kẽm"), ("ບົກຊິດ", "Bauxit"),
    ("ມັງການ", "Mangan"), ("ເຫຼັກ", "Sắt"),
    ("ເກືອໂປຕາສ", "Muối kali"), ("ໂປຕາສ", "Muối kali"), ("ກຣານິດ", "Granit"),
    ("ການິດ", "Granit"), ("ກາກແນັດ", "Granat"), ("ບາຣິດ", "Barit"), ("ບາລິດ", "Barit"),
    ("ປາໂກດິດ", "Pagodit"), ("ມາເຢຊິດ", "Magnesit"), ("ນີແກນ", "Niken"),
    ("ອັງຕີມ", "Antimon"), ("ແລະ", ""), ("ຕິດພັນ", "khoáng đi kèm"),
    ("ຊືນ", "Chì"), ("ຊຶນ", "Chì"), ("ເງິນ", "Bạc"), ("ກົ່ວ", "Thiếc"),
    ("ຄໍາ", "Vàng"), ("ຄຳ", "Vàng"), ("ທອງ", "Đồng"), ("ແຮ່", ""), ("ຫີນ", ""),
]
LAO_COUNTRY = {"ສປ ຈີນ": "China", "Rusia": "Russia", "Austraria": "Australia"}
LAO_STATUS = {"ສໍາຫຼວດ": "Exploration", "1852": "", "": ""}

def norm_text(s):
    return s.replace("ຳ", "ໍາ")  # hai cách gõ chữ "kham"

def minerals_vn(lao):
    s = norm_text(clean_str(lao))
    out = []
    for k, v in LAO_MIN:
        k = norm_text(k)
        if k in s:
            s = s.replace(k, " ")
            if v and v not in out:
                out.append(v)
    left = re.sub(r"[\s,+.()]+", " ", s).strip()
    if left:
        out.append(f"chưa dịch: {left}")
    return ", ".join(out)

def prov_from_text(t):
    t = clean_str(t)
    if not t:
        return "", ""
    parts = [p.strip() for p in t.split(",") if p.strip()]
    lookup = {norm_text(k): v for k, v in LAO_PROV.items()}
    hits = [lookup.get(norm_text(p)) for p in parts]
    if hits and hits[0]:
        return hits[0], ("nhiều tỉnh: " + t) if len(parts) > 1 else ""
    return "", f"cột Tỉnh ghi '{t}' (không phải tên tỉnh)"

qa = {}

# ---------- Ranh tỉnh ----------
adm = [(f["properties"]["shapeName"], shape(f["geometry"])) for f in load("adm1.geojson")["features"]]
assert len(adm) == 18, len(adm)

def prov_spatial(geom):
    best, best_a = "", 0.0
    for name, poly in adm:
        if poly.intersects(geom):
            a = poly.intersection(geom).area
            if a > best_a:
                best, best_a = name, a
    share = best_a / geom.area if geom.area else 0
    return best, share

# ---------- Lớp 11: giấy phép thăm dò 2024 ----------
L11 = load("L11_explo.geojson")
feats, rows, nogeom, fixed = [], [], [], []
mismatch = []
for f in L11["features"]:
    p = f["properties"]
    oid = p["OBJECTID"]
    raw_prov = clean_str(p.get("Province"))
    tp, tnote = prov_from_text(raw_prov)
    g = shape(f["geometry"]) if f.get("geometry") else None
    geo_out = f.get("geometry")
    if g and not g.is_valid:
        g = fix_geom(g)
        geo_out = json.loads(json.dumps(mapping(g)))
        fixed.append(oid)
    sp, share = prov_spatial(g) if g else ("", 0)
    area_geo = abs(geod.geometry_area_perimeter(g)[0]) / 1e6 if g else None
    a_raw = p.get("Area_ha") or 0
    # Area_ha thực chất là km²; riêng vài lô ghi theo ha -> phát hiện bằng so với diện tích hình học
    area_note = ""
    if area_geo and a_raw and abs(a_raw / area_geo - 1) > 0.1:
        if abs(a_raw / 100 / area_geo - 1) < 0.1:
            area_note = f"Area_ha={a_raw:g} ghi theo ha, đã đổi /100"
            a_km2 = a_raw / 100
        else:
            area_note = f"Area_ha={a_raw:g} lệch diện tích hình học"
            a_km2 = area_geo
    else:
        a_km2 = a_raw if a_raw else (area_geo or 0)
    prov = sp or tp or "Chưa rõ"
    notes = [n for n in (tnote, area_note) if n]
    if "ຄໍ່າ" in clean_str(p.get("minerals")) or "ຄທງ" in clean_str(p.get("minerals")):
        notes.append("có thể có vàng (viết sai/viết tắt), chưa tính vào Co_vang")
    if sp and tp and sp != tp:
        notes.append(f"cột Tỉnh ghi {tp}, ranh lô nằm ở {sp}")
        mismatch.append(oid)
    if g and share < 0.8:
        notes.append(f"lô vắt qua ranh tỉnh ({share:.0%} ở {sp})")
    if oid in fixed:
        notes.append("ranh nguồn bị lỗi hình học, đã sửa")
    if not g:
        notes.append("không có ranh lô")
        nogeom.append(oid)
    lao_min = clean_str(p.get("minerals"))
    has_gold = "ຄໍາ" in norm_text(lao_min)
    has_cu = "ທອງ" in lao_min
    country = clean_str(p.get("CompanyCountry"))
    country = LAO_COUNTRY.get(country, country)
    status = clean_str(p.get("Status"))
    status = LAO_STATUS.get(status, status)
    c = g.representative_point() if g else None
    props = {
        "OBJECTID": oid,
        "Ma_lo": clean_str(p.get("Code")),
        "Cong_ty": clean_str(p.get("CompanyName")),
        "Quoc_gia": country,
        "Trang_thai": status,
        "Tinh_goc_Lao": raw_prov,
        "Huyen_goc_Lao": clean_str(p.get("District")),
        "Tinh": prov,
        "Tinh_VN": VN_PROV.get(prov, prov),
        "Khoang_san_Lao": lao_min,
        "Khoang_san_VN": minerals_vn(lao_min),
        "Co_vang": has_gold,
        "Co_dong": has_cu,
        "Dien_tich_km2": round(a_km2, 3),
        "Dien_tich_hinh_hoc_km2": round(area_geo, 3) if area_geo else None,
        "Lat_tam": round(c.y, 5) if c else None,
        "Lon_tam": round(c.x, 5) if c else None,
        "Ghi_chu": "; ".join(notes),
    }
    rows.append(props)
    if g:
        feats.append({"type": "Feature", "properties": props,
                      "geometry": {"type": geo_out["type"], "coordinates": rnd(geo_out["coordinates"])}})

# Lô trùng ranh hoàn toàn: giữ cả hai bản ghi như nguồn, chỉ ghi chú và tính thêm tổng không trùng
seen, dup_groups = {}, []
for ft in feats:
    seen.setdefault(shape(ft["geometry"]).normalize().wkb, []).append(ft["properties"])
for ps in seen.values():
    if len(ps) > 1:
        dup_groups.append([q["OBJECTID"] for q in ps])
        for q in ps:
            other = ", ".join(str(o["OBJECTID"]) for o in ps if o is not q)
            q["Ghi_chu"] = "; ".join(n for n in (q["Ghi_chu"], f"trùng ranh hoàn toàn với OBJECTID {other}") if n)
dup_km2 = sum(q["Dien_tich_km2"] for ps in seen.values() for q in ps[1:])

dump({"type": "FeatureCollection", "features": feats}, "exploration_licences_2024.geojson")
write_csv(rows, "exploration_licences_2024.csv")
byp = Counter()
for r in rows:
    byp[r["Tinh"]] += 1
summary = []
for prov in sorted(byp):
    rs = [r for r in rows if r["Tinh"] == prov]
    summary.append({"Tinh": prov, "Tinh_VN": VN_PROV.get(prov, prov), "So_lo": len(rs),
                    "So_lo_co_vang": sum(r["Co_vang"] for r in rs),
                    "Dien_tich_km2": round(sum(r["Dien_tich_km2"] for r in rs), 1)})
write_csv(summary, "tong_hop_theo_tinh.csv")
qa["licences"] = {
    "n_records": len(rows), "n_with_geometry": len(feats), "no_geometry_OBJECTID": nogeom,
    "n_gold": sum(r["Co_vang"] for r in rows), "n_copper": sum(r["Co_dong"] for r in rows),
    "total_km2": round(sum(r["Dien_tich_km2"] for r in rows), 1),
    "total_geo_km2": round(sum(r["Dien_tich_hinh_hoc_km2"] or 0 for r in rows), 1),
    "total_km2_no_duplicate": round(sum(r["Dien_tich_km2"] for r in rows) - dup_km2, 1),
    "geometry_fixed_OBJECTID": fixed, "duplicate_geometry_OBJECTID": dup_groups,
    "n_provinces": len([k for k in byp if k != "Chưa rõ"]),
    "province_text_vs_spatial_mismatch_OBJECTID": mismatch,
    "area_unit_fixed": [r["OBJECTID"] for r in rows if "ghi theo ha" in r["Ghi_chu"]],
    "untranslated_minerals": sorted({r["Khoang_san_VN"] for r in rows if "chưa dịch" in r["Khoang_san_VN"]}),
}

# ---------- Lớp 0: điểm khoáng sản ----------
L0 = load("L0_minerals.geojson")
pts, gold = [], []
for f in L0["features"]:
    p = {k: clean_str(v) for k, v in f["properties"].items()}
    p["OBJECTID"] = int(p["OBJECTID"])
    feat = {"type": "Feature", "properties": p,
            "geometry": {"type": "Point", "coordinates": rnd(f["geometry"]["coordinates"], 5)}}
    pts.append(feat)
    if "gold" in p["Mineral"].lower():
        gold.append(feat)
dump({"type": "FeatureCollection", "features": pts}, "mineral_occurrences_772.geojson")
dump({"type": "FeatureCollection", "features": gold}, "gold_occurrences_193.geojson")
write_csv([f["properties"] for f in pts], "mineral_occurrences_772.csv")
write_csv([f["properties"] for f in gold], "gold_occurrences_193.csv")
qa["points"] = {"n_minerals": len(pts), "n_gold": len(gold),
                "n_gold_only": sum(1 for f in gold if f["properties"]["Mineral"].strip() == "Gold")}

# ---------- Đứt gãy ----------
faults = []
for i, src in ((9, "Bắc Lào 1:200k"), (10, "Nam Lào 1:500k")):
    for f in load(f"F{i}.geojson")["features"]:
        if f.get("geometry"):
            faults.append({"type": "Feature", "properties": {"Nguon": src},
                           "geometry": {"type": f["geometry"]["type"], "coordinates": rnd(f["geometry"]["coordinates"], 5)}})
dump({"type": "FeatureCollection", "features": faults}, "faults.geojson")
qa["faults"] = len(faults)

# ---------- Bảng 25: địa chất Bắc Lào 1:200k ----------
T25 = load("T25.json")
trows = [{k: clean_str(v) for k, v in f["attributes"].items()} for f in T25["features"]]
write_csv(trows, "geology_north_laos_200k_table.csv")
qa["geology_table"] = len(trows)

dump(qa, "qa_report.json")
print(json.dumps(qa, ensure_ascii=False, indent=1))
for s in summary:
    print(s)
