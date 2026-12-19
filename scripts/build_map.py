"""Ghép dữ liệu sạch vào template để ra index.html tự chứa (mở được không cần máy chủ)."""
import json, os, sys

OUT = sys.argv[1]
DATA = os.path.join(OUT, "data")
HERE = os.path.dirname(os.path.abspath(__file__))

def load(name):
    with open(os.path.join(DATA, name), encoding="utf-8") as f:
        return json.load(f)

PT_KEYS = ["Mineral", "Locality", "Type", "Districts", "Provinces", "Lithology", "Rocks", "Reference", "Latitude", "Longitude"]
LIC_KEYS = ["OBJECTID", "Ma_lo", "Cong_ty", "Quoc_gia", "Trang_thai", "Huyen_goc_Lao", "Tinh", "Tinh_VN",
            "Khoang_san_Lao", "Khoang_san_VN", "Co_vang", "Co_dong", "Dien_tich_km2", "Ghi_chu"]

def slim(fc, keys, nd):
    def r(c):
        return round(c, nd) if isinstance(c, (int, float)) else [r(x) for x in c]
    return {"type": "FeatureCollection", "features": [
        {"type": "Feature", "properties": {k: f["properties"].get(k) for k in keys},
         "geometry": {"type": f["geometry"]["type"], "coordinates": r(f["geometry"]["coordinates"])}}
        for f in fc["features"]]}

minerals = load("mineral_occurrences_772.geojson")
gold = load("gold_occurrences_193.geojson")
gold_ids = {f["properties"]["OBJECTID"] for f in gold["features"]}
others = {"type": "FeatureCollection", "features": [f for f in minerals["features"] if f["properties"]["OBJECTID"] not in gold_ids]}

import csv
with open(os.path.join(DATA, "tong_hop_theo_tinh.csv"), encoding="utf-8-sig") as f:
    VN_PROV = {r["Tinh"]: r["Tinh_VN"] for r in csv.DictReader(f)}
from shapely.geometry import shape, Point
_adm = [(f["properties"]["name"], shape(f["geometry"])) for f in load("lao_provinces_simplified.geojson")["features"]]
def prov_of(f):
    pt = Point(f["geometry"]["coordinates"])
    for name, poly in _adm:
        if poly.contains(pt):
            return name
    return ""
PT_KEYS.append("Tinh_ranh")
for f in minerals["features"] + gold["features"]:
    f["properties"]["Tinh_ranh"] = prov_of(f)

blob = {
    "vn": VN_PROV,
    "prov": load("lao_provinces_simplified.geojson"),
    "flt": slim(load("faults.geojson"), ["Nguon"], 4),
    "lic": slim(load("exploration_licences_2024.geojson"), LIC_KEYS, 5),
    "gold": slim(gold, PT_KEYS, 4),
    "min": slim(others, PT_KEYS, 4),
    "mine": load("stimson_mines_laos.geojson"),
}
s = json.dumps(blob, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
tpl = open(os.path.join(HERE, "template.html"), encoding="utf-8").read()
html = tpl.replace("__DATA__", s)
with open(os.path.join(OUT, "index.html"), "w", encoding="utf-8") as f:
    f.write(html)
print("index.html", len(html.encode()) // 1024, "KB;", len(others["features"]), "điểm khác,", len(gold["features"]), "điểm vàng,", len(blob["mine"]["features"]), "mỏ Stimson")


# ---------- Bản đồ tĩnh SVG (hiện khi trình xem không chạy JavaScript, ví dụ Zalo) ----------
import html as _h, math
from shapely.geometry import shape as _shape, mapping as _mapping

def build_static():
    prov = blob["prov"]["features"]
    geoms = [_shape(f["geometry"]) for f in prov]
    minx = min(g.bounds[0] for g in geoms); miny = min(g.bounds[1] for g in geoms)
    maxx = max(g.bounds[2] for g in geoms); maxy = max(g.bounds[3] for g in geoms)
    kx = math.cos(math.radians((miny + maxy) / 2))
    W = 900.0
    k = W / ((maxx - minx) * kx)
    H = (maxy - miny) * k
    P = lambda lon, lat: (round((lon - minx) * kx * k, 1), round((maxy - lat) * k, 1))

    def path(geom, tol):
        g = geom.simplify(tol, preserve_topology=True) if tol else geom
        out = []
        def ring(cs, close):
            pts = [P(x, y) for x, y in cs]
            if len(pts) < 2:
                return
            out.append("M" + " L".join(f"{x} {y}" for x, y in pts) + ("Z" if close else ""))
        def walk(m):
            t = m["type"]; c = m["coordinates"]
            if t == "Polygon":
                for r in c: ring(r, True)
            elif t == "MultiPolygon":
                for poly in c:
                    for r in poly: ring(r, True)
            elif t == "LineString":
                ring(c, False)
            elif t == "MultiLineString":
                for l in c: ring(l, False)
        walk(_mapping(g))
        return " ".join(out)

    parts = [f'<svg viewBox="0 0 {W:.0f} {H:.0f}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Bản đồ tĩnh các lô giấy phép thăm dò Lào">']
    parts.append('<g fill="#0f1d52" stroke="#3b4fd8" stroke-width="1">' + "".join(f'<path d="{path(g, 0.01)}"/>' for g in geoms) + "</g>")
    parts.append('<g fill="none" stroke="#e8452c" stroke-width="0.6" opacity="0.5">' +
                 "".join(f'<path d="{path(_shape(f["geometry"]), 0.004)}"/>' for f in blob["flt"]["features"]) + "</g>")
    cls = {"vang": ("#f7e463", "0.35", "1.4"), "dong": ("#e8452c", "0.25", "1"), "khac": ("#4fc1c6", "0.15", "0.8")}
    groups = {"khac": [], "dong": [], "vang": []}
    for f in blob["lic"]["features"]:
        p = f["properties"]
        key = "vang" if p["Co_vang"] else "dong" if p["Co_dong"] else "khac"
        groups[key].append(path(_shape(f["geometry"]), 0.002))
    for key in ("khac", "dong", "vang"):
        c, fo, sw = cls[key]
        parts.append(f'<g fill="{c}" fill-opacity="{fo}" stroke="{c}" stroke-width="{sw}">' + "".join(f'<path d="{d}"/>' for d in groups[key]) + "</g>")
    parts.append('<g fill="#ff3df2" stroke="#0b1433" stroke-width="0.6">' + "".join(
        '<rect x="{}" y="{}" width="5" height="5"/>'.format(*[v - 2.5 for v in P(*f["geometry"]["coordinates"])]) for f in blob["mine"]["features"]) + "</g>")
    parts.append('<g fill="#ff9f1c" stroke="#0b1433" stroke-width="0.8">' + "".join(
        '<circle cx="{}" cy="{}" r="3.2"/>'.format(*P(*f["geometry"]["coordinates"])) for f in blob["gold"]["features"]) + "</g>")
    lab = []
    for f, g in zip(prov, geoms):
        x, y = P(*g.representative_point().coords[0])
        dx, dy = {"Xaignabouli": (-10, -70), "Vientiane": (10, 8)}.get(f["properties"]["name"], (0, 0))
        x, y = x + dx, y + dy
        lab.append(f'<text x="{x}" y="{y}">{_h.escape(VN_PROV.get(f["properties"]["name"], f["properties"]["name"]))}</text>')
    parts.append('<g font-family="Red Hat Text,Arial,sans-serif" font-size="17" font-weight="700" fill="#eef1ff" stroke="#0b1433" stroke-width="4" paint-order="stroke" text-anchor="middle">' + "".join(lab) + "</g>")
    km = 100 * k / 111.32
    parts.append(f'<g transform="translate(20 {H - 24:.0f})" fill="#eef1ff" font-family="Arial" font-size="16"><rect width="{km:.1f}" height="4"/><text y="-6">100 km</text></g>')
    parts.append("</svg>")

    rows = sorted(summary_rows, key=lambda r: (-int(r["So_lo_co_vang"]), -float(r["Dien_tich_km2"])))
    tr = "".join(f'<tr><td>{_h.escape(r["Tinh_VN"])}</td><td>{r["So_lo"]}</td><td>{r["So_lo_co_vang"]}</td><td>{float(r["Dien_tich_km2"]):,.0f}</td></tr>'.replace(",", ".") for r in rows)
    tot = (sum(int(r["So_lo"]) for r in rows), sum(int(r["So_lo_co_vang"]) for r in rows), sum(float(r["Dien_tich_km2"]) for r in rows))
    tr += f'<tr class="t"><td>Tổng</td><td>{tot[0]}</td><td>{tot[1]}</td><td>{tot[2]:,.0f}</td></tr>'.replace(",", ".")
    return ('<div id="static"><p class="note">Đây là bản xem tĩnh vì ứng dụng này (Zalo, xem trước file) không chạy bản đồ tương tác. '
            'Mở file bằng Safari hoặc Chrome để phóng to, lọc theo tỉnh và bấm vào từng lô.</p>'
            + "".join(parts) +
            '<div class="lg"><span><i style="border-color:#f7e463;background:#f7e46355"></i>Lô có vàng</span>'
            '<span><i style="border-color:#e8452c;background:#e8452c40"></i>Lô có đồng</span>'
            '<span><i style="border-color:#4fc1c6;background:#4fc1c626"></i>Lô khoáng sản khác</span>'
            '<span><i style="border-color:#0b1433;background:#ff9f1c;border-radius:50%"></i>Điểm khoáng hoá vàng (UN 1990, tài liệu cũ)</span>'
            '<span><i style="border-color:#0b1433;background:#ff3df2"></i>Mỏ phát hiện từ ảnh vệ tinh (Stimson, cập nhật 12/2026)</span>'
            '<span><i style="border-color:#e8452c;height:2px;border-width:1px"></i>Đứt gãy</span></div>'
            '<table><thead><tr><th>Tỉnh</th><th>Số lô</th><th>Lô có vàng</th><th>km²</th></tr></thead><tbody>' + tr + '</tbody></table>'
            '<p style="color:var(--mute);font-size:13px">Lớp giấy phép chỉ có giấy phép THĂM DÒ năm 2024, không có mỏ đã cấp phép khai thác. '
            'Nguồn giấy phép: ArcGIS FeatureServer Map_WFL1 (sửa lần cuối 09/07/2025). Mỏ vệ tinh: Stimson Center/Planet Labs, cập nhật đến 07/12/2026. Làm sạch bởi CTL VN, 19/12/2026.</p></div>')

with open(os.path.join(DATA, "tong_hop_theo_tinh.csv"), encoding="utf-8-sig") as f:
    summary_rows = [r for r in csv.DictReader(f)]
static_html = build_static()
with open(os.path.join(OUT, "index.html"), encoding="utf-8") as f:
    page = f.read()
page = page.replace("__STATIC__", static_html)
with open(os.path.join(OUT, "index.html"), "w", encoding="utf-8") as f:
    f.write(page)
print("static block", len(static_html.encode()) // 1024, "KB")
