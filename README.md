# Tra cứu mã số vùng trồng, cơ sở đóng gói xuất khẩu Trung Quốc

Trang tĩnh (GitHub Pages) để tra cứu mã vùng trồng và mã cơ sở đóng gói của Việt Nam xuất khẩu sang Trung Quốc (nhóm thực vật).

- Tìm theo mã nội địa, mã GACC (QVNM...), tên hoặc địa chỉ. Cách viết khác nhau (khoảng trắng, Đ/D, số 0 ở đầu, đuôi -CHN) vẫn tìm được.
- Lọc theo kết luận, loại mã, tỉnh/TP (địa giới mới), sản phẩm, độ tin cậy, hạn chế sản phẩm.
- Kiểm tra nhiều mã cùng lúc (dán danh sách).
- Xem chi tiết từng mã: các mã GACC, ngày hiệu lực, trạng thái, hạn chế theo sản phẩm, có trong nguồn nào, điểm cần kiểm tra.
- Liên kết trực tiếp tới một mã: `?ma=VN-TGOR-0085`.

## Tra cứu phân bón (`phan-bon/`)

Trang riêng, độc lập, không cần mã PIN: `phan-bon/index.html`. Tra cứu khoảng 29.000 phân bón được công nhận lưu hành (mã số, tên, công ty, mã số doanh nghiệp, số quyết định, thành phần), lọc còn hiệu lực, cây ăn trái, có nhắc sầu riêng, bón lá, loại phân. Liên kết tới một sản phẩm: `phan-bon/#ma-12345`.

- Nguồn: Cơ sở dữ liệu phân bón quốc gia, Cục Trồng trọt và BVTV (http://113.190.254.147/PhanBon/en/phanbonchungnhan), quét ngày 30/11/2026.
- Dữ liệu: `phan-bon/data/sp.json` (sản phẩm), `tc.json` (tổ chức đăng ký), `hd/NN.json` (hướng dẫn sử dụng, chia theo nghìn mã số, tải khi mở chi tiết).
- Tình trạng còn hay hết hiệu lực tính theo ngày xem trang.

## Tra cứu thuốc BVTV (`thuoc-bvtv/`)

Trang riêng, độc lập, không cần mã PIN: `thuoc-bvtv/index.html`. Tra cứu hơn 7.200 thuốc bảo vệ thực vật trong danh mục (tên thuốc, hoạt chất, công ty, số đăng ký, cây trồng, dịch hại), lọc còn/hết hiệu lực, dùng cho sầu riêng, độc cao (GHS 1–3), theo nhóm thuốc và theo cây trồng. Mở chi tiết để xem nhóm độc GHS/WHO, phạm vi sử dụng kèm **liều lượng và thời gian cách ly (PHI)**, đơn vị đăng ký và nhà sản xuất. Liên kết tới một thuốc: `thuoc-bvtv/#ma-3441` (số là mã ThuốcHLID).

- Nguồn: danh mục thuốc BVTV được phép sử dụng tại Việt Nam, lấy qua API ứng dụng Thuốc BVTV (máy chủ ecofarm, http://113.190.254.147/EcoFarm/), quét ngày 30/11/2026.
- Dữ liệu: `thuoc-bvtv/data/sp.json` (sản phẩm), `tc.json` (đơn vị đăng ký), `mf.json` (nhà sản xuất, tải khi mở chi tiết), `pv/NN.json` (phạm vi sử dụng + PHI, chia theo nghìn mã, tải khi mở chi tiết).
- "Thời gian cách ly (PHI)" là mốc gắn với MRL theo ứng dụng (số ngày), không phải dư lượng tối đa dạng mg/kg. Tình trạng còn/hết hiệu lực tính theo ngày xem trang.

## Tra cứu hợp tác xã (`htx/`)

Trang riêng, độc lập, không cần mã PIN: `htx/index.html`. Tra cứu 447 hợp tác xã, tổ hợp tác nông nghiệp ở Đắk Lắk, Lâm Đồng, Sơn La theo tên, cây trồng, xã, mã số thuế; lọc theo tỉnh, nhóm cây trồng, có vùng trồng mã xuất khẩu/nội địa, chứng nhận (VietGAP, 4C...), OCOP, có mã số thuế. Mở chi tiết để xem số vùng mã, diện tích, cơ sở đóng gói, chứng nhận, sản lượng và nguồn kèm liên kết. Liên kết tới một HTX: `htx/#<ten-khong-dau>`.

- Nguồn công khai: AgriMap Đắk Lắk, Liên minh HTX Đắk Lắk (kinh tế tập thể), Chi cục TT&BVTV Đắk Lắk (DS vùng trồng XK 2024), Cổng Nông sản Đà Lạt – Lâm Đồng, Cổng dữ liệu Sơn La. Tổng hợp ngày 01/12/2026.
- Chỉ đưa thông tin tổ chức. **Không** đưa tên, SĐT, email người đại diện (dữ liệu cá nhân theo NĐ 13/2023), địa chỉ chi tiết, phân loại nội bộ, ghi chú nội bộ, nguồn nội bộ. HTX chỉ có trong nguồn nội bộ thì bỏ.
- Cập nhật: `pip install openpyxl` rồi `python3 tools/xay_htx.py TongHop_Lead_HTX.xlsx HTX_TayNguyen_MienDong.xlsx 2026-12-01`, lệnh ghi lại `htx/data/htx.json`.

## Bản đồ nông nghiệp Đắk Lắk (`ban-do/`)

Trang riêng, độc lập, không cần mã PIN: `ban-do/index.html`. Bản đồ 3D cho 102 xã, phường: thời tiết 7 ngày, cân bằng nước, khí hậu, địa hình, đất, cây trồng, sâu bệnh, lịch và cảnh báo mùa vụ.

- Nguồn và giấy phép: thời tiết Open-Meteo (CC BY 4.0, gói miễn phí chỉ cho mục đích phi thương mại); đất SoilGrids, ISRIC (CC BY 4.0); khí hậu TerraClimate 1996–2025; địa hình AWS Terrain Tiles; ảnh nền Esri, Maxar, Earthstar, OpenStreetMap, CARTO; vệ tinh NASA GIBS (MODIS, IMERG); lớp phủ đất Impact Observatory, Microsoft, Esri (CC BY 4.0); gió Windy. Ranh giới xã từ sapnhap.bando.com.vn, chỉ để định hướng. Cây trồng, sâu bệnh, mùa vụ: nguồn và ngày ghi tại từng mục.
- Nội dung sâu bệnh **chưa được chuyên gia BVI duyệt**, có nhãn trên từng mục. Ngưỡng thích hợp cây trồng chỉ để tham khảo.
- Không có vùng trồng, lô đất hay thông tin của nông hộ.
- "Vị trí của tôi": lấy vị trí khi người xem cho phép, hiện chấm xanh kèm sai số và tự cập nhật; lần sau tự lấy vị trí, trừ khi đã bấm Tắt. Trang không lưu vị trí trên máy chủ; tọa độ chỉ gửi tới Open-Meteo để lấy thời tiết, ảnh nền quanh điểm đó tải từ nhà cung cấp bản đồ.
- Chỉ thời tiết và ảnh vệ tinh tự cập nhật khi mở trang. Dữ liệu cây trồng, sâu bệnh, mùa vụ, đất **không** tự cập nhật.
- Dựng lại: sửa trong dự án `farmbase-bando` (lưu trên máy, không nằm trong repo này), chạy `node tools/xuat-tinh/build.mjs`, rồi chép nội dung thư mục `ban-do-tinh/` vào `ban-do/`. Không sửa tay các file trong `ban-do/assets/`.

## Mã PIN

Vào trang cần nhập mã PIN. Dữ liệu trong repo đã được mã hoá theo mã PIN (AES-GCM, khoá sinh bằng PBKDF2), nên không đọc được nếu không có PIN. Mã PIN không được lưu trong repo. Muốn đổi PIN thì chạy lại lệnh cập nhật dữ liệu với PIN mới.

## Lịch sử thao tác và trang quản lý

- Người dùng phải đồng ý lưu cookie và đặt tên trước khi dùng. Tên và mã thiết bị lưu trong cookie 1 năm.
- Trang ghi lại: vào trang, tìm kiếm (từ khoá, bộ lọc, số kết quả), xem chi tiết mã, kiểm tra nhiều mã, chuyển tab. Nhật ký lưu ở Supabase (dự án bvi-kiem-tra, bảng `tracuu_nhat_ky`); cấu hình kết nối trong `config.js`.
- Quyền công khai chỉ được ghi thêm nhật ký, không đọc được (RLS). Quản lý xem nhật ký tại `quan-ly.html` bằng mật khẩu; mật khẩu chỉ lưu dạng băm trong database, không có trong repo.
- SQL tạo bảng và cách đổi mật khẩu quản lý: `supabase/nhat_ky.sql`.

## Nguồn và nguyên tắc

| Nguồn | Ý nghĩa |
|---|---|
| Chinaport (scintl.chinaport.gov.cn) | Danh sách đăng ký kiểm dịch của GACC. Có trên đây = đã được Trung Quốc duyệt, có mã GACC. |
| txng.mae.gov.vn | Danh mục mã số vùng trồng trong nước. |
| ppd.gov.vn | Danh sách của Cục Trồng trọt và BVTV: GACC phê duyệt, đã gửi GACC, chờ duyệt. |

Mã chỉ có ở nguồn Việt Nam, không có trên Chinaport, được ghi là "Mới có mã nội địa".

## Đồng bộ Chinaport hằng tuần

GitHub Actions (`.github/workflows/dong-bo-chinaport.yml`) chạy mỗi **thứ Hai 00h00 giờ Việt Nam**: tải toàn bộ danh sách Việt Nam trên [Chinaport](https://scintl.chinaport.gov.cn/aprwebserver/pages/apr/public/html/companyList.html) (nhóm thực vật), cập nhật mã GACC, trạng thái (hiệu lực, tạm dừng), ngày hiệu lực, sản phẩm bị tạm dừng; thêm mã GACC mới xuất hiện; ghi chú mã không còn trên Chinaport. Dữ liệu txng.mae, ppd.gov.vn đã có giữ nguyên. Script: `tools/dong_bo_chinaport.py`.

- Cần secret `MA_PIN` (mã PIN của trang) trong Settings > Secrets and variables > Actions. Mã PIN không ghi vào repo.
- Chạy ngay: tab Actions > "Đồng bộ Chinaport hằng tuần" > Run workflow.
- Script dừng, không ghi, nếu sai mã PIN, không tải đủ dữ liệu, hoặc Chinaport trả ít hơn 80% số mã đang có.

## Cập nhật dữ liệu

1. Tải lại dữ liệu và làm file Excel tổng hợp (sheet "Tổng hợp mã", "Chinaport - đã duyệt GACC", "Đối chiếu ppd", "Đối chiếu txng.mae").
2. Chạy:

   ```
   pip install cryptography
   MA_PIN='<mã PIN>' python3 tools/xay_du_lieu.py Tong_hop_ma_so_vung_trong_dong_goi_Chinaport_txng_ppd.xlsx 2026-11-06
   ```

   Lệnh ghi lại `data/ma_so.enc.json` (đã mã hoá theo mã PIN). Tham số thứ hai là ngày tải dữ liệu, hiện ở đầu trang.
3. Commit file `data/ma_so.enc.json`.

Trang này không phải trang chính thức của cơ quan nhà nước. Trước khi khai báo xuất khẩu, nên kiểm tra lại trên Chinaport.
