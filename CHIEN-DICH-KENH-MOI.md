# Chiến dịch kênh YouTube mới

Tài liệu kế hoạch cho giai đoạn sản xuất, bắt đầu **03/12/2026**.

Mọi con số về nhịp dựng và khối lượng trong tài liệu này lấy từ
[bản phân tích hai video tham chiếu](PHAN-TICH-VISUAL-2-VIDEO.md), đo bằng ffmpeg
chứ không ước lượng. Chỗ nào là giả định thì ghi rõ là giả định.

---

## 1. Điểm xuất phát

Kênh mới hoàn toàn: chưa có video nào, chưa có dữ liệu khán giả, chưa có thư viện
asset tích luỹ. Điều này đổi cách ra quyết định ở hai chỗ:

- **Không có số liệu retention của chính mình** để dựa vào. Vì vậy tạm mượn nhịp
  dựng đã đo được từ các kênh cùng định dạng, rồi hiệu chỉnh sau 3–5 tập đầu khi
  đã có dữ liệu thật.
- **Mỗi asset dựng ra lần đầu đều là chi phí chìm.** Tập một luôn đắt nhất. Mục
  tiêu của giai đoạn đầu không phải là tập hay nhất mà là **rút ngắn chi phí tập
  thứ hai**.

Đã có sẵn khi bắt đầu:

| Thứ | Trạng thái |
|---|---|
| Bản phân tích định lượng hai video tham chiếu | Xong |
| Hệ màu thương hiệu (8 mã hex, có vai trò) | Xong |
| Nhân vật chính tách lớp, rig được | Xong |
| 4 biến thể màu sinh tự động từ nhân vật gốc | Xong |
| Nhân vật phụ (cậu bé) | Xong |
| Bối cảnh hoàn chỉnh | 2 (phòng ngai vàng, thung lũng mở đầu) |
| Thư viện module bối cảnh | 24 module |
| Kit biểu cảm | 8 mắt người, 4 mắt mặt nạ, 8 khẩu hình |
| Script dựng scene 3D Blender | Xong, đã render thật |
| Script tự động hoá camera trong AE | Viết xong, **chưa chạy thử** |
| Skill `video-style-pipeline` | Xong, **chưa chạy eval** |

---

## 2. Chọn format

Hai video tham chiếu đại diện hai trường phái đối lập. Đây là quyết định đầu tiên
và nó chi phối mọi thứ phía sau.

| | **Hướng A** — hài, nhân vật dẫn dắt | **Hướng B** — kể chuyện, motion graphics |
|---|---|---|
| Thời lượng điển hình | 5 phút | 20–24 phút |
| Shot trung vị | 2,50 s | **1,83 s** |
| Nhịp cut | 17–27 / phút | 23–36 / phút, rất đều |
| Camera tĩnh hoàn toàn | **73 %** shot | 15 % shot |
| Frame đứng im | 62 % | 1 % |
| Số bối cảnh | **1** cho cả video | 60–80 |
| Art | Vẽ tay, line dày, cel-shading | Vector phẳng, không outline |
| Chi phí dồn vào | Thiết kế nhân vật, kịch bản hài | Bối cảnh, chuyển động camera |
| Claude hỗ trợ được | Kịch bản, nhịp dựng, tự động hoá | **Cả asset lẫn pipeline** |

### Khuyến nghị: đi hướng B

Ba lý do:

1. **Toàn bộ asset đã dựng đều theo hướng B** — vector phẳng, không outline,
   shading gradient. Chuyển sang hướng A nghĩa là bỏ đi và vẽ lại bằng tay.
2. **Hướng A bắt buộc phải có hoạ sĩ vẽ tay.** Claude không tạo được ảnh raster.
   Hướng B thì Claude sinh được asset trực tiếp bằng SVG, đó là chênh lệch rất
   lớn về tốc độ ra tập.
3. **Hướng A sống bằng kịch bản hài**, thứ khó nhất và khó dự đoán nhất. Hướng B
   sống bằng tư liệu và nhịp dựng, hai thứ có quy trình rõ ràng.

Phần còn lại của tài liệu giả định đi hướng B.

---

## 3. Bài toán khối lượng

Công thức: `số shot ≈ thời lượng (giây) / shot trung vị`.

Với shot trung vị 1,83 giây đo được từ video tham chiếu:

| Thời lượng tập | Số shot cần | Số bối cảnh ước tính |
|---|---|---|
| 8 phút | ~260 | 12–16 |
| 10 phút | ~330 | 15–20 |
| 15 phút | ~490 | 22–30 |
| 20 phút | ~655 | 30–40 |

Số bối cảnh suy ra từ tỉ lệ của video tham chiếu: 60–80 bối cảnh cho 24 phút,
tức khoảng **một bối cảnh cho mỗi 20–25 giây**. Mỗi bối cảnh được tái sử dụng
qua nhiều shot bằng cách đổi cỡ cảnh và góc máy.

**Đề xuất cho tập đầu: 8–10 phút.** Đủ dài để định hình format, đủ ngắn để không
chết chìm ở tập một. Nâng dần thời lượng khi thư viện bối cảnh dày lên.

### Vì sao con số này quan trọng

330 shot không phải là 330 lần dựng. Nếu có 15 bối cảnh và 8 nhân vật, phần lớn
công việc là **ghép lại và đổi góc máy**, không phải dựng mới. Nhưng nếu không có
thư viện thì 330 shot đúng là 330 lần dựng, và tập đó sẽ không bao giờ xong.

Đây là lý do thư viện module phải đi trước, không đi sau.

---

## 4. Thư viện còn thiếu gì

Để ra một tập 10 phút theo ước tính trên, cần khoảng 15–20 bối cảnh. Hiện có 2.

Nhưng không phải dựng 18 bối cảnh từ đầu — có 24 module ghép được. Việc cần làm:

- **Bổ sung module theo đề tài của tập đầu.** Thư viện hiện thiên về kiến trúc
  trung cổ và nội thất. Nếu tập đầu có cảnh hiện đại, vũ trụ, hay thiên nhiên thì
  phải thêm module nhóm đó trước.
- **Dựng 15–20 bối cảnh bằng cách ghép module**, mỗi cái là một file SVG chỉ gồm
  các thẻ `<use>` xếp theo thứ tự lớp parallax.
- **Thêm nhân vật phụ** bằng script biến thể màu — chi phí gần như bằng không.
- **Chốt danh sách shot cần Blender.** Theo tỉ lệ của video tham chiếu, khoảng
  6–10 shot trên 20 phút thật sự cần 3D. Với tập 10 phút thì là **3–5 shot**.

---

## 5. Phân công công cụ

| Việc | Công cụ | Ghi chú |
|---|---|---|
| Kịch bản, shot list có timecode | Claude | Mục tiêu 25–30 cut/phút |
| Module bối cảnh, nhân vật, props | Claude → SVG | `tao-thu-vien.py`, `tao-bien-the.py` |
| Ghép bối cảnh từ module | Claude → SVG | Thẻ `<use>`, xếp theo lớp parallax |
| Rig nhân vật, lip-sync | After Effects | RubberHose 3 |
| Chuyển động camera hàng loạt | AE + script JSX | `ae_camera_auto.jsx` |
| Shot chuyển động cao | Blender | `blender_doan2_mo_dau.py` làm mẫu |
| Ghép, grade, vignette, render | ffmpeg | `ghep-video.py` |

**Ràng buộc đã biết:** máy hiện tại có Blender 5.3 và Python nhưng **không có
After Effects**. Nghĩa là mọi thứ viết cho Blender kiểm chứng được bằng render
thật, còn script JSX chỉ kiểm tra được cú pháp cho tới khi chạy trên máy có AE.

---

## 6. Lộ trình

### Giai đoạn 0 — Quyết định (trước khi dựng gì thêm)

Năm quyết định dưới đây chặn mọi việc phía sau. Xem mục 8.

### Giai đoạn 1 — Tập đầu tiên

Thứ tự này cố ý: mỗi bước quyết định khối lượng của bước sau.

1. **Shot list có timecode** cho cả tập, nhịp 25–30 cut/phút. Đây là thứ duy nhất
   cho biết cần bao nhiêu bối cảnh và nhân vật.
2. **Rà thư viện theo shot list** — liệt kê module còn thiếu, bổ sung một lần.
3. **Dựng bối cảnh** bằng cách ghép module.
4. **Sinh nhân vật phụ** bằng script biến thể.
5. **Rig trong AE**, chạy script camera cho toàn bộ comp.
6. **Dựng 3–5 shot Blender.**
7. **Ghép, grade, render.**

Ở bước 1, nếu thấy số bối cảnh vượt quá sức thì **cắt thời lượng tập**, đừng cắt
nhịp cut. Nhịp cut thưa là thứ người xem cảm nhận được ngay; tập ngắn hơn thì không.

### Giai đoạn 2 — Ổn định nhịp (tập 2 đến 5)

Mục tiêu là thời gian mỗi tập giảm dần. Sau mỗi tập, ghi lại:

- Bao nhiêu bối cảnh dùng lại được, bao nhiêu phải dựng mới
- Bước nào tốn thời gian nhất ngoài dự kiến
- Nhịp cut thực tế so với kế hoạch

Sau tập 3–5 sẽ có dữ liệu retention thật. Lúc đó **đo lại chính video của mình**
bằng `phan_tich_video.py` và so với video tham chiếu, xem chỗ nào lệch.

### Giai đoạn 3 — Mở rộng

Khi mỗi tập không còn phải dựng bối cảnh mới nhiều, nâng thời lượng lên 15–20 phút.
Đây cũng là lúc color-scripting theo chương trở nên quan trọng: video tham chiếu
đổi hẳn bảng màu mỗi 2–4 phút, và đó là cơ chế chống chán chính ở định dạng dài.

---

## 7. Rủi ro đã biết

| Rủi ro | Mức | Xử lý |
|---|---|---|
| Script AE chưa từng chạy thật | Cao | Chạy thử trên 2–3 comp trước khi áp cho cả tập |
| Ước tính khối lượng mượn từ kênh khác | Trung bình | Hiệu chỉnh sau tập đầu bằng số liệu thật |
| Thư viện module lệch đề tài | Trung bình | Rà theo shot list trước khi dựng bối cảnh |
| API Blender đổi giữa các bản | Trung bình | Bẫy đã biết ghi ở `.claude/skills/video-style-pipeline/references/blender.md` |
| Ổ C chỉ còn ~22 GB | Thấp | PNG sequence chiếm chỗ nhanh; xoá sau khi ghép xong |

Một rủi ro không ghi được thành bảng: **dựng thừa asset không dùng tới**. Cách
phòng duy nhất là shot list đi trước thư viện, không làm ngược lại.

---

## 8. Quyết định đang chờ

Năm thứ này chưa có câu trả lời, và không có chúng thì không lập được shot list:

1. **Đề tài kênh.** Quyết định luôn nhóm module bối cảnh cần bổ sung.
2. **Ngôn ngữ.** Tiếng Việt hay tiếng Anh — ảnh hưởng tới tốc độ thoại, do đó
   ảnh hưởng trực tiếp tới số shot cho cùng một lượng nội dung.
3. **Thời lượng tập mục tiêu.** Đề xuất 8–10 phút cho tập đầu.
4. **Tần suất đăng.** Quyết định ngân sách thời gian cho mỗi tập.
5. **Nhân vật dẫn chuyện.** Dùng nhân vật đã dựng, hay kênh cần một nhân vật
   nhận diện riêng.
