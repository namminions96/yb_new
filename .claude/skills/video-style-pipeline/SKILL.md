---
name: video-style-pipeline
description: >
  Đo ngôn ngữ hình ảnh của một video tham chiếu bằng số liệu thật (nhịp cut, tỉ lệ
  shot tĩnh, pan/zoom từng shot, bảng màu, biểu đồ ánh sáng, vignette, tỉ lệ frame
  đứng im) rồi dựng asset animation flat-vector từ đó: SVG tách lớp để rig trong
  After Effects, scene Blender cho shot chuyển động cao, và script tự động hoá.
  Dùng skill này bất cứ khi nào người dùng nhắc tới phân tích video tham chiếu,
  bắt chước phong cách một kênh YouTube, đo nhịp dựng, dựng nhân vật hoặc bối cảnh
  animation 2D phẳng, rig nhân vật trong After Effects, hay dựng cảnh 3D bằng
  script Blender — kể cả khi họ chỉ nói "xem video này họ làm thế nào", "làm giống
  kênh kia", hay "dựng thử nhân vật cho tôi xem". Also triggers on: reference video
  analysis, shot pace / cut rhythm measurement, camera movement measurement,
  colour script extraction, flat-vector animation assets, SVG character rigs,
  Blender scene scripting, After Effects JSX automation.
---

# Video style pipeline

Đi từ "video tham chiếu" tới "asset sản xuất được", qua ba chặng: **đo → dựng → tự động hoá**.

Nguyên tắc xuyên suốt: không kết luận gì về phong cách mà không đo được. "Cắt nhanh",
"màu ấm", "camera động" là cảm nhận, không ai kiểm chứng được và không dịch được
thành quyết định sản xuất. "Shot trung vị 1,83 giây, 86% shot nằm trong 1–3 giây,
chỉ 15% shot đứng yên" thì dịch được ngay: một video 20 phút cần khoảng 600 shot,
và phải tự động hoá chuyển động camera vì không ai keyframe tay 600 lần.

---

## Chặng 1 — Đo video tham chiếu

Chạy script, đừng đo tay:

```bash
python scripts/phan_tich_video.py "video.mp4" --out phan-tich/
```

Sinh ra `bao-cao.md` (số liệu đã diễn giải), `so-lieu.json` (thô), `cuts.txt`,
contact sheet và frame full-res. Với video dưới 8 phút thì thêm `--motion-fps 8`
để đo chuyển động camera chính xác hơn.

Sau khi có số liệu, **luôn đọc contact sheet bằng mắt**. Số đo cho bạn nhịp và
bảng màu; chỉ nhìn mới biết được bố cục, cách đặt nhân vật trong khung, và chỗ nào
có text. Đọc frame full-res ở vài mốc để thấy chất liệu nét vẽ và cách tô bóng.

Cách biến từng con số thành quyết định sản xuất nằm ở **`references/doc-so-lieu.md`**.
Đọc file đó trước khi viết bất kỳ kết luận nào về phong cách.

Khi so sánh nhiều video, đo riêng từng cái rồi đặt cạnh nhau trong một bảng. Chỗ
hai video khác nhau nhiều nhất thường chính là chỗ nói lên chiến lược sản xuất của
mỗi bên.

---

## Chặng 2 — Dựng asset

Phong cách flat-vector dựng bằng SVG sinh trực tiếp, không cần Illustrator.
Quy ước hình hoạ, cách đặt tên lớp để rig được trong After Effects, và ba mẫu
sinh asset hàng loạt (thư viện module, kit biểu cảm, biến thể màu) nằm ở
**`references/asset-svg.md`**.

Thứ tự làm có ảnh hưởng lớn tới chi phí về sau:

1. **Chốt hệ màu trước**, 6–8 mã hex với vai trò rõ ràng. Mọi asset sau đó tham
   chiếu vào bộ này. Đổi màu sau khi đã dựng 40 asset là việc rất đắt.
2. **Dựng một nhân vật gốc thật kỹ**, tách lớp và đặt tên lớp ngay từ đầu.
   Nhân vật thứ hai trở đi là biến thể màu của nhân vật gốc, không vẽ lại.
3. **Dựng thư viện module bối cảnh** trước khi dựng bối cảnh. Bối cảnh thứ nhất
   làm bằng tay sẽ cám dỗ bạn làm bối cảnh thứ hai cũng bằng tay, và tới cái thứ
   mười thì không còn ngân sách nữa.

Trước khi dựng hàng loạt, luôn render thử một khung ghép đủ nhân vật + bối cảnh
và nhìn nó. Lỗi tỉ lệ và lỗi bố cục chỉ lộ ra khi các thành phần đứng cạnh nhau.

---

## Chặng 3 — Shot chuyển động cao và tự động hoá

### Khi nào phải dùng Blender

SVG và After Effects giả được rất nhiều thứ, nhưng không giả được:

- **Parallax thật** khi camera đi một quãng dài — tỉ lệ trượt giữa các lớp đổi
  liên tục chứ không phải một hằng số.
- **God-ray thể tích** bám theo khe hở giữa các vật thể khi góc máy đổi.
- **Depth of field** biến thiên khi vật thể lướt qua camera.
- **Phối cảnh đổi** khi camera ngẩng lên hoặc vòng quanh chủ thể.

Phần còn lại — hội thoại, shot tĩnh, push-in nhẹ — nên ở lại SVG + AE vì nhanh hơn
nhiều. Trên một video 20 phút thường chỉ 6–10 shot thật sự cần Blender.

Công thức dựng scene, và **danh sách bẫy API đã gặp thật**, nằm ở
**`references/blender.md`**. Đọc file đó trước khi viết script Blender — nhiều bẫy
trong đó không báo lỗi mà âm thầm cho ra khung hình phẳng một màu.

### Tự động hoá After Effects

Với vài trăm shot thì keyframe tay là bất khả thi. Cách gán chuyển động camera
hàng loạt bằng script JSX, cả chế độ phẳng lẫn chế độ parallax theo độ sâu lớp,
nằm ở **`references/after-effects.md`**.

---

## Quy tắc kiểm chứng

Chặng 3 sinh ra ảnh, và ảnh thì có thể sai một cách im lặng. Vài thói quen bắt buộc:

- **Kiểm tra đúng cấu hình sẽ dùng để render thật.** Nếu render thử với một tuỳ
  chọn tắt rồi render thật với nó bật, bạn chưa kiểm tra gì cả. Đây là lỗi dễ mắc
  nhất và tốn nhất.
- **Đo frame thay vì nhìn thumbnail.** Một khung phẳng một màu và một khung chưa
  sinh thumbnail trông giống hệt nhau trong trình quản lý file:

  ```python
  import numpy as np
  from PIL import Image
  a = np.asarray(Image.open("frame.png").convert("RGB")).reshape(-1, 3)
  print(len(np.unique(a, axis=0)), "màu khác nhau")
  ```

  Dưới 50 màu trên một khung render là hỏng, không cần tranh luận thêm.
- **Bisect khi kết quả sai.** Dựng lại đường xử lý ở mức tối giản rồi thêm từng
  node một, thay vì đoán. Thường chỉ mất 2–3 lần render thử ở độ phân giải thấp.
- **Cẩn thận với code phòng thủ.** `hasattr()` và `try/except` quanh lời gọi API
  biến một lỗi phiên bản thành một kết quả sai không ai biết. Nếu phải dùng, hãy
  in ra cái gì đã được áp dụng và cái gì bị bỏ qua.

---

## File trong skill này

| Đường dẫn | Nội dung |
|---|---|
| `scripts/phan_tich_video.py` | Đo video tham chiếu, sinh báo cáo + contact sheet |
| `references/doc-so-lieu.md` | Biến từng con số thành quyết định sản xuất |
| `references/asset-svg.md` | Quy ước SVG, đặt tên lớp cho AE, ba mẫu sinh asset hàng loạt |
| `references/blender.md` | Công thức dựng scene và danh sách bẫy API |
| `references/after-effects.md` | Script JSX gán chuyển động camera hàng loạt |

Phụ thuộc: `pip install imageio-ffmpeg pillow numpy` (gói đầu mang sẵn ffmpeg).
Blender và After Effects chỉ cần khi làm tới chặng 3.
