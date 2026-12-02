# yb_new — Dự án DOM

Bộ công cụ và asset cho một kênh kể chuyện dạng animation flat-vector:
phân tích hai video tham chiếu, rút ra hệ màu và ngôn ngữ hình ảnh, rồi dựng
sẵn asset + script để sản xuất hàng loạt.

---

## Có gì trong repo

### 0. Kế hoạch sản xuất

**[CHIEN-DICH-KENH-MOI.md](CHIEN-DICH-KENH-MOI.md)** — kế hoạch cho giai đoạn làm video
đăng kênh mới, bắt đầu 03/12/2026: chọn format, bài toán khối lượng suy ra từ nhịp cut
đo được, thư viện còn thiếu gì, lộ trình ba giai đoạn, và năm quyết định đang chờ.

### 1. Bản phân tích

**[PHAN-TICH-VISUAL-2-VIDEO.md](PHAN-TICH-VISUAL-2-VIDEO.md)** — phân tích visual chi tiết hai
video tham chiếu, đo bằng ffmpeg chứ không ước lượng bằng mắt:

- 803 cut được phát hiện tự động, dựng histogram độ dài shot
- Phase-correlation từng shot để đo pan/zoom
- Biểu đồ độ sáng và bão hoà theo từng 30 giây
- Palette trích bằng median-cut, kèm mã hex lấy mẫu tại toạ độ cụ thể

Kết luận chính: hai video đi hai hướng ngược nhau. Một bên 73% shot đứng yên
tuyệt đối, đầu tư toàn bộ vào thiết kế nhân vật. Bên kia chỉ 15% shot đứng yên,
nhân vật tối giản nhưng camera không bao giờ dừng và bảng màu đổi hẳn theo chương.

### 2. Bảng look-dev

**[look-dev.html](look-dev.html)** — trang duyệt art: nhân vật và bối cảnh của hai đoạn,
hệ màu, và bảng chia việc giữa phần làm bằng SVG và phần phải qua Blender.
Mở trực tiếp bằng trình duyệt.

### 3. Asset mẫu — [`asset-mau/`](asset-mau)

| File | Nội dung |
|---|---|
| `nv-lanh-chua.svg` | Nhân vật chính, 8 nhóm lớp đặt tên `L0_bong` → `L7_dau` để rig trong After Effects |
| `nv-cau-be.svg` | Nhân vật phụ, dùng lại khung của nhân vật chính |
| `nv-bien-the-*.svg` | Bốn biến thể màu sinh tự động từ file gốc |
| `bc-ngai-vang.svg` | Bối cảnh phòng ngai vàng, 10 lớp đánh số theo thứ tự parallax |
| `bc-mo-dau-lookdev.svg` | Khung look-dev target cho shot mở đầu |
| `kit-bieu-cam.svg` | 8 trạng thái mắt người, 4 trạng thái mắt mặt nạ, 8 khẩu hình miệng |
| `thu-vien-boi-canh.svg` | 24 module bối cảnh và props dùng lại được |

Toàn bộ asset theo cùng một quy ước: vector phẳng, **không outline**, mỗi mảng màu
có một gradient dọc nhẹ cộng inner-shadow ở mép dưới, nhân vật luôn kèm bóng đổ ellipse.

### 4. Script — [`asset-mau/`](asset-mau)

| File | Việc |
|---|---|
| `tao-thu-vien.py` | Sinh thư viện module. Thêm một mục vào dict `MODULES` rồi chạy lại. |
| `tao-bien-the.py` | Sinh nhân vật mới bằng cách thay 6 mã màu. Tên lớp giữ nguyên nên rig dùng lại được. |
| `blender_doan2_mo_dau.py` | Dựng nguyên scene 3D cho shot mở đầu: núi, lâu đài, sương thể tích, camera, compositor. |
| `ae_camera_auto.jsx` | Gán chuyển động camera hàng loạt trong After Effects, hai chế độ phẳng và parallax. |

---

## Hệ màu

| Vai trò | Mã |
|---|---|
| Xanh chủ đạo | `#378F4D` |
| Xanh bóng | `#1D542F` |
| Vàng kim | `#F7BC40` |
| Xám giáp | `#8B919D` |
| Tường phòng ngai vàng | `#15201E` |
| Trời đêm | `#101436` |
| Dải tím hoàng hôn | `#8B4A52` |
| Chân trời | `#F6C878` |

Ba màu đầu là bộ nhận diện, giữ nguyên ở mọi bối cảnh. Nền thì đổi hẳn theo chương —
đây là cơ chế chống chán quan trọng nhất ở định dạng video dài.

---

## Chạy script

Thư viện và biến thể chỉ cần Python:

```powershell
cd asset-mau
python tao-thu-vien.py
python tao-bien-the.py
```

Scene 3D cần Blender (đã thử trên **5.3**, script có xử lý cho cả nhánh 4.x):

```powershell
& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python asset-mau\blender_doan2_mo_dau.py
```

Thêm `-- --render` ở cuối để render luôn ra PNG sequence trong `render/`.

Script JSX chạy trong After Effects: `File > Scripts > Run Script File...`

---

## Những gì không nằm trong repo

Hai video tham chiếu (`*.mp4`) và các frame trích ra từ chúng không được đưa lên:
đó là nội dung của người khác, và riêng một file đã vượt giới hạn 100 MB của GitHub.
Thư mục `render/` cũng bị bỏ qua vì sinh lại được bằng script.
