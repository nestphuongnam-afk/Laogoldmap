# lao-gold-map: giấy phép thăm dò và điểm vàng Lào

Bản đồ tương tác (Leaflet) và bộ dữ liệu đã làm sạch về **231 lô giấy phép thăm dò khoáng sản năm 2024** và **772 điểm khoáng sản** (193 điểm có vàng) của CHDCND Lào.

Người lập: Vũ Mạnh Tùng (CTL VN). Bộ dữ liệu tải lại ngày 19/12/2026 và khớp với bộ `Map_WFL1_Lao_2026-12-18` lưu trên Google Drive (772 / 193 / 231 / 230 bản ghi).

## Mở bản đồ

Tải `index.html` về rồi mở bằng trình duyệt. Dữ liệu đã nằm sẵn trong file nên không cần máy chủ. Máy cần có mạng để tải thư viện Leaflet và lớp nền (OSM, ảnh vệ tinh Esri, OpenTopoMap).

- Lọc theo 18 tỉnh, bật "Chỉ lô có vàng"
- Lô có vàng viền vàng, lô có đồng (không có vàng) viền đỏ, lô khác viền xanh
- Tìm theo tên công ty, khoáng sản (tiếng Việt), tỉnh hoặc địa danh. Tìm không cần gõ dấu.
- Bấm vào lô để xem chủ lô, khoáng sản (Lào và Việt), diện tích, ghi chú lỗi dữ liệu

## Nguồn

| Lớp | Nguồn | Số bản ghi |
|---|---|---|
| Lớp 0 `Minerals` | [ArcGIS FeatureServer Map_WFL1](https://services-ap1.arcgis.com/K3kluSzpDtDI8Bf6/arcgis/rest/services/Map_WFL1/FeatureServer) | 772 điểm |
| Lớp 11 `a_Exploration_2024` | như trên | 231 lô (2 lô không có ranh) |
| Lớp 9, 10 đứt gãy Bắc Lào 1:200k, Nam Lào 1:500k | như trên | 743 + 199 đường |
| Bảng 25 địa chất Bắc Lào 1:200k | như trên | 230 bản ghi |
| Mỏ phát hiện từ ảnh vệ tinh (dọc sông) | [Stimson Center, dashboard Mining in Mainland SEA River Basins](https://www.stimson.org/2025/mining-in-mainland-southeast-asia-river-basins-dashboard/), ảnh Planet Labs; tải 19/12/2026, bản ghi mới nhất cập nhật 07/12/2026. Ghi nguồn "Stimson Center" khi dùng lại | 591 điểm ở Lào (230 điểm xuất hiện 2024–2026) |
| Ranh tỉnh | [geoBoundaries gbOpen LAO ADM1](https://www.geoboundaries.org) (CC BY 4.0), đã đơn giản hoá | 18 tỉnh |

Bản tải gốc nằm trong `raw/`.

### Về độ mới của dữ liệu giấy phép (kiểm tra 19/12/2026)

- Lớp giấy phép `a_Exploration_2024` do LALCO (tài khoản công ty, **không phải cơ quan nhà nước**) đăng trên ArcGIS Online. Theo metadata của dịch vụ, lớp này **sửa lần cuối ngày 09/07/2025**.
- Mình đã soát cả 14 dịch vụ cùng tổ chức ArcGIS này: các bản 2025 (`Lalco_all_project_on…2025`, `Geological_structural_mineral_Laos_Data_Map20250711`, `Anthracite_Coal_data_Map_update20250804`) là dữ liệu dự án riêng hoặc địa chất 1:1M, **không có lớp giấy phép toàn quốc mới hơn**.
- Tìm thêm trên ArcGIS Online, Open Development Mekong và cổng của Bộ Công Thương Lào (MOIC, nay quản lý khoáng sản): **không tìm thấy danh sách hoặc bản đồ giấy phép thăm dò công khai nào mới hơn**. Trang dịch vụ khoáng sản của MOIC chưa công bố dữ liệu.
- Vì vậy bản đồ bổ sung lớp **mỏ phát hiện từ ảnh vệ tinh** của Stimson để thấy hoạt động khai thác thực tế đến cuối 2026. Đây **không phải** dữ liệu giấy phép.

## Thư mục

```
index.html                      bản đồ tự chứa (sinh bởi scripts/build_map.py)
data/
  exploration_licences_2024.geojson / .csv   lô giấy phép đã làm sạch
  gold_occurrences_193.geojson / .csv        điểm vàng
  mineral_occurrences_772.geojson / .csv     toàn bộ điểm khoáng sản
  faults.geojson                             đứt gãy
  geology_north_laos_200k_table.csv          bảng địa chất 1:200k
  tong_hop_theo_tinh.csv                     số lô, lô có vàng, km² theo tỉnh
  lao_provinces_simplified.geojson           ranh tỉnh dùng cho bản đồ
  stimson_mines_laos.geojson / .csv          591 mỏ phát hiện từ ảnh vệ tinh (Stimson), có cột trong/ngoài lô
  mo_ve_tinh_trong_ngoai_lo_theo_tinh.csv    thống kê mỏ trong/ngoài lô theo tỉnh
  qa_report.json                             kết quả kiểm tra tự động
raw/                            dữ liệu tải nguyên gốc
scripts/                        clean.py, stimson.py, overlay.py, build_map.py, template.html, area_check.py
```

CSV lưu UTF-8 có BOM, mở thẳng bằng Excel vẫn đọc được chữ Lào.

## Đã làm sạch những gì

1. **Diện tích.** Trường `Area_ha` của nguồn thực ra là **km²**, không phải ha. Đã so với diện tích tính từ ranh lô (WGS84, công thức trắc địa): tỷ lệ trung vị 1,0004. Riêng **OBJECTID 229 và 231** ghi theo ha (19.204 và 7.748), đã chia 100. Cột mới `Dien_tich_km2`. Tổng 231 lô: **16.475 km²**. Tổng tính từ ranh của 229 lô có hình học: 16.465 km².
2. **Tỉnh.** Cột tỉnh gốc có 46 cách viết (sai chính tả, ghi tên huyện, ghi nhiều tỉnh). Cột `Tinh` lấy theo **tỉnh chứa phần lớn diện tích lô** (chồng ranh geoBoundaries). Lô không có ranh thì lấy theo chữ. Bảy lô có cột tỉnh gốc mâu thuẫn với vị trí ranh (OBJECTID 37, 38, 84, 110, 153, 177, 181), đã ghi trong `Ghi_chu`.
3. **Khoáng sản.** `Khoang_san_VN` dịch từ chữ Lào theo từ điển trong `clean.py`. Lưu ý: ຄໍາ = **vàng**, ທອງ = **đồng**. Từ chưa chắc nghĩa được giữ nguyên với nhãn "chưa dịch", ví dụ ກວັກ, ຫີນກາວ.
4. **Cờ `Co_vang`.** Bật khi chữ khoáng sản có ຄໍາ (58 lô). Một số lô viết sai hoặc viết tắt (ຄໍ່າ, ຄທງ) **chưa** được tính, `Ghi_chu` có ghi "có thể có vàng".
5. Quốc gia và trạng thái ghi bằng chữ Lào đã đổi sang tiếng Anh (ສປ ຈີນ → China, ສໍາຫຼວດ → Exploration). Đã sửa chính tả Rusia → Russia, Austraria → Australia.
6. **Hình học lô (sửa 21/12/2026).** Bốn lô có ranh nguồn bị lỗi (OBJECTID 33, 144, 205, 225: vòng lồng nhau hoặc tự chạm) đã sửa theo quy tắc chẵn-lẻ, vòng lồng bên trong là lỗ. Diện tích sau khi sửa khớp số khai trong nguồn (lệch dưới 0,2%). Không dùng `buffer(0)` vì cách đó lấp mất lỗ.
7. **Lô trùng.** OBJECTID 51 và 166 (Phongsaly, cùng công ty, trạng thái Applying) có ranh trùng hoàn toàn, 50,04 km² mỗi lô. Giữ cả hai bản ghi như nguồn và ghi trong `Ghi_chu`. Nếu chỉ tính một lần, tổng diện tích là **16.425 km²** thay vì 16.475 km².

## Giới hạn cần biết

- Lớp 11 chỉ có giấy phép **thăm dò**. Mỏ đã cấp phép **khai thác** không có trong lớp này.
- Mã giấy phép, ngày cấp, ngày hết hạn, trụ sở công ty gần như trống (230–231/231 lô). Trạng thái trống ở 165 lô.
- Lô Dokkhounkham ghi 94,72 km² trong nguồn, khác con số 72,17 km² CTL VN đang dùng.
- Điểm khoáng sản lớp 0 chủ yếu lấy từ tài liệu cũ (UN 1990, Page & Workman 1968). Toạ độ làm tròn đến khoảng 0,01–0,02° (≈1–2 km), không dùng để định vị thực địa.
- Mỏ Stimson: nhận diện bằng ảnh vệ tinh, **chưa kiểm tra thực địa**, chỉ gồm mỏ dọc sông, không cho biết mỏ có phép hay không. Cột kim loại trống với mỏ sa khoáng và ngâm chiết đống (Stimson chỉ nói chung là vàng, bạc, thiếc, đồng...). Cột `Tinh_ranh` gán theo ranh tỉnh; 24/591 điểm sát ranh khác với tỉnh Stimson ghi (`Tinh_nguon`).
- Ranh tỉnh geoBoundaries là bản đơn giản hoá. Lô nằm sát ranh tỉnh có thể bị gán sang tỉnh bên cạnh.

## Mỏ vệ tinh so với lô giấy phép

`scripts/overlay.py` xét từng mỏ Stimson: nằm trong lô thăm dò, ngoài lô trong vòng 1 km, hay ngoài lô xa hơn 1 km (tính khoảng cách trên UTM 48N). Đã kiểm tra lại bằng phép xét điểm trong đa giác trên toạ độ địa lý: cùng ra 134 mỏ trong lô. Kết quả theo tỉnh nằm trong `data/mo_ve_tinh_trong_ngoai_lo_theo_tinh.csv`.

| Tỉnh | Tổng mỏ | Trong lô | Trong lô có vàng | Ngoài lô ≤1 km | Ngoài lô >1 km | Mới 2024–26 | Mới, ngoài lô | % ngoài lô |
|---|---|---|---|---|---|---|---|---|
| Attapư | 190 | 36 | 34 | 36 | 118 | 20 | 20 | 81,1 |
| Viêng Chăn (tỉnh) | 105 | 12 | 2 | 22 | 71 | 63 | 61 | 88,6 |
| Sê Kông | 104 | 32 | 30 | 15 | 57 | 21 | 14 | 69,2 |
| Xiêng Khoảng | 58 | 10 | 1 | 22 | 26 | 43 | 33 | 82,8 |
| Xaysômbun | 45 | 28 | 28 | 10 | 7 | 35 | 14 | 37,8 |
| Bolikhămxay | 22 | 3 | 3 | 8 | 11 | 9 | 9 | 86,4 |
| Savannakhẹt | 17 | 0 | 0 | 0 | 17 | 10 | 10 | 100,0 |
| Khăm Muộn | 16 | 0 | 0 | 1 | 15 | 0 | 0 | 100,0 |
| Hủa Phăn | 13 | 3 | 1 | 10 | 0 | 8 | 6 | 76,9 |
| Luông Pha Bang | 9 | 1 | 0 | 0 | 8 | 9 | 8 | 88,9 |
| Thủ đô Viêng Chăn | 8 | 6 | 0 | 2 | 0 | 8 | 2 | 25,0 |
| Bò Kẹo | 3 | 3 | 0 | 0 | 0 | 3 | 0 | 0,0 |
| U Đôm Xay | 1 | 0 | 0 | 0 | 1 | 1 | 1 | 100,0 |
| **TỔNG** | 591 | 134 | 99 | 126 | 331 | 230 | 178 | 77,3 |

Cách đọc: "ngoài lô" chỉ có nghĩa là ngoài **229 lô thăm dò** trong lớp này. Lớp giấy phép không có mỏ đã cấp phép khai thác và có thể thiếu giấy phép do tỉnh cấp, nên **không được** coi mỏ ngoài lô là mỏ không phép.

## Chạy lại

```bash
pip install shapely pyproj
python3 scripts/clean.py raw .        # sinh data/
python3 scripts/stimson.py raw/stimson_mines_all.csv .   # lọc mỏ Stimson phần Lào
python3 scripts/overlay.py .          # đối chiếu mỏ với lô
python3 scripts/build_map.py .        # sinh index.html
```
