# Chiến dịch kênh YouTube mới

Kế hoạch sản xuất, bắt đầu **03/12/2026**.

Mọi con số về nhịp dựng và khối lượng lấy từ
[bản phân tích hai video tham chiếu](PHAN-TICH-VISUAL-2-VIDEO.md), đo bằng ffmpeg
chứ không ước lượng. Chỗ nào là giả định thì ghi rõ là giả định.

---

## 0. Quyết định đã chốt (02/12/2026)

| | |
|---|---|
| **Định dạng** | Dạng "The ENTIRE History Of X" — kể trọn lịch sử một nhân vật |
| **Ngôn ngữ** | Tiếng Anh |
| **Thời lượng tập** | 8–10 phút |
| **Tần suất** | 1 tập / tuần |
| **Phong cách** | Hướng B — motion graphics, vector phẳng không outline |

Hai hệ quả tốt của bộ quyết định này:

- Video tham chiếu `The ENTIRE History Of DOCTOR DOOM` **cũng là tiếng Anh và
  cùng định dạng**, nên shot trung vị 1,83 giây và nhịp 23–36 cut/phút áp dụng
  trực tiếp, không phải quy đổi theo tốc độ thoại.
- Toàn bộ asset đã dựng (vector phẳng, lãnh chúa, lâu đài, phòng ngai vàng) đúng
  hướng, không phải bỏ đi cái nào.

Hai thứ cần biết trước khi bắt đầu:

- **Giọng đọc tiếng Anh là dependency mới.** Nhịp 1 tập/tuần nghĩa là cần giọng
  đọc đều đặn mỗi tuần. Tự đọc, thuê, hay dùng TTS — chưa chốt, xem mục 8.
- **Mảng này đông kênh lớn** và chủ yếu nói về nhân vật thuộc bản quyền Marvel/DC.
  Dạng bình luận, kể lại thì các kênh lớn vẫn làm bình thường, nhưng cần biết
  trước là có rủi ro khiếu nại bản quyền và khó thương mại hoá.

---

## 1. Điểm xuất phát

Kênh mới hoàn toàn: chưa có video nào, chưa có dữ liệu khán giả, chưa có thư viện
asset tích luỹ.

- **Không có số liệu retention của chính mình.** Tạm mượn nhịp dựng đo được từ
  kênh cùng định dạng, hiệu chỉnh sau 3–5 tập đầu.
- **Mỗi asset dựng lần đầu là chi phí chìm.** Tập một luôn đắt nhất. Mục tiêu của
  giai đoạn đầu không phải tập hay nhất mà là **rút ngắn chi phí tập thứ hai**.

Đã có sẵn:

| Thứ | Trạng thái |
|---|---|
| Bản phân tích định lượng hai video tham chiếu | Xong |
| Hệ màu thương hiệu (8 mã hex, có vai trò) | Xong |
| Nhân vật chính tách lớp, rig được | Xong |
| Biến thể màu sinh tự động | 4 |
| Nhân vật phụ | 1 |
| Bối cảnh hoàn chỉnh | 2 |
| Thư viện module bối cảnh | 24 |
| Kit biểu cảm | 8 mắt người, 4 mắt mặt nạ, 8 khẩu hình |
| Script dựng scene 3D Blender | Xong, đã render thật |
| Script tự động hoá camera trong AE | Viết xong, **chưa chạy thử** |
| Skill `video-style-pipeline` | Xong, **chưa chạy eval** |

---

## 2. Bài toán khối lượng

Công thức: `số shot ≈ thời lượng (giây) / shot trung vị`.

Với tập 9 phút (540 giây) và shot trung vị 1,83 giây:

| | Mỗi tập | Mỗi tuần |
|---|---|---|
| Số shot | **~295** | ~295 |
| Số bối cảnh xuất hiện | ~26 | — |
| Bối cảnh **mới** phải dựng | tập 1: ~24 · tập 10: ~8 | giảm dần |

Số bối cảnh suy ra từ tỉ lệ của video tham chiếu: 60–80 bối cảnh cho 24 phút,
tức **một bối cảnh cho mỗi 20–25 giây**.

### Nhịp 1 tập/tuần có khả thi không

Thẳng thắn: **ở tập 1–3 thì không**, và kế hoạch phải thừa nhận điều đó thay vì
giả vờ ngược lại.

295 shot không phải 295 lần dựng. Khi thư viện đủ dày, phần lớn công việc là ghép
lại và đổi góc máy — script camera lo phần chuyển động, mỗi shot chỉ còn là chọn
bối cảnh, đặt nhân vật, chọn cỡ cảnh. Nhưng khi thư viện mới có 2 bối cảnh thì
295 shot đúng là 295 lần dựng, và tập đó sẽ không ra kịp một tuần.

Cách duy nhất để nhịp tuần chạy được là **tách việc xây thư viện ra khỏi việc làm
tập**, và **tích luỹ đệm trước khi đăng tập đầu tiên**. Xem lộ trình ở mục 4.

---

## 3. Thư viện còn thiếu gì

Định dạng "ENTIRE History" có một thuận lợi lớn: các tập dùng lại bối cảnh rất
nhiều. Gần như tập nào cũng có phòng thí nghiệm, thành phố, vũ trụ, nơi quyền lực,
cảnh chiến đấu, cảnh hồi tưởng tuổi thơ. Dựng kỹ một lần thì dùng được nhiều năm.

Cần bổ sung trước khi làm tập đầu:

- **Module nhóm hiện đại và khoa học viễn tưởng.** Thư viện hiện thiên hẳn về
  trung cổ. Cần: nội thất phòng thí nghiệm, bảng điều khiển, toà nhà thành phố,
  phi thuyền, cổng không gian, mảnh vỡ, hiệu ứng năng lượng.
- **Bối cảnh lõi dùng chung cho mọi tập** — khoảng 12–15 cái, dựng bằng cách ghép
  module: phòng thí nghiệm, phố thành phố, toà soạn/tin tức, vũ trụ, hành tinh,
  đống đổ nát, nơi quyền lực, phòng ngủ tuổi thơ, nghĩa địa, chiều không gian khác.
- **Bộ nhân vật archetype** sinh bằng script biến thể: anh hùng, phản diện, nhà
  khoa học, dân thường, quân lính. Chi phí gần như bằng không.
- **Mẫu lower-third và nhãn tên nhân vật** kiểu chữ thường kèm mũi tên vẽ tay —
  đúng cách video tham chiếu làm.

---

## 4. Lộ trình

### Giai đoạn 0 — Xây nền (tuần 1–3, chưa đăng gì)

Mục tiêu duy nhất: làm cho tập thứ tư trở đi rẻ.

1. Viết **shot list tập 1 và tập 2** trước. Đây là thứ duy nhất cho biết cần
   module nhóm nào, tránh dựng thừa.
2. Bổ sung thư viện module theo hai shot list đó, nhắm tới **~40 module**.
3. Dựng **12–15 bối cảnh lõi** bằng cách ghép module.
4. Sinh bộ nhân vật archetype.
5. **Chạy thử `ae_camera_auto.jsx` trên 2–3 comp** trước khi áp cho cả tập.
6. Dựng tập 1 trọn vẹn, **bấm giờ từng bước**.

Số liệu bấm giờ ở bước 6 quan trọng hơn bản thân tập 1. Nó cho biết nhịp tuần có
thật sự khả thi không, và bước nào đang ngốn thời gian.

### Giai đoạn 1 — Tích luỹ đệm (tuần 4–6)

Làm tập 2 và 3 mà chưa đăng. Khi có **3 tập trong kho** thì bắt đầu đăng mỗi tuần
một tập. Đệm này là thứ giữ cho nhịp tuần không gãy ở tuần đầu tiên gặp sự cố.

Trong giai đoạn này, thời gian mỗi tập phải giảm rõ rệt so với tập 1. Nếu không
giảm, vấn đề nằm ở quy trình chứ không ở tay nghề — quay lại xem bước nào chưa
được tự động hoá.

### Giai đoạn 2 — Chạy nhịp tuần (từ tuần 7)

Đăng mỗi tuần, luôn giữ đệm tối thiểu 2 tập. Sau mỗi tập ghi lại:

- Bao nhiêu bối cảnh dùng lại, bao nhiêu dựng mới
- Thời gian thực tế từng bước
- Nhịp cut thực tế so với kế hoạch

Sau tập 3–5 sẽ có dữ liệu retention thật. Lúc đó **đo lại chính video của mình**
bằng `phan_tich_video.py` và so với video tham chiếu, xem chỗ nào lệch.

Nếu đệm tụt xuống dưới 2 tập trong hai tuần liên tiếp, **hạ thời lượng tập xuống
6–7 phút** thay vì bỏ tuần đăng. Nhịp đăng đều quan trọng hơn độ dài.

### Giai đoạn 3 — Mở rộng

Khi mỗi tập hầu như không phải dựng bối cảnh mới, nâng thời lượng lên 15–20 phút.
Đây cũng là lúc color-scripting theo chương trở nên quan trọng: video tham chiếu
đổi hẳn bảng màu mỗi 2–4 phút, và đó là cơ chế chống chán chính ở định dạng dài.

---

## 5. Phân công công cụ

| Việc | Công cụ | Ghi chú |
|---|---|---|
| Kịch bản, shot list có timecode | Claude | Mục tiêu 25–30 cut/phút |
| Module bối cảnh, nhân vật, props | Claude → SVG | `tao-thu-vien.py`, `tao-bien-the.py` |
| Ghép bối cảnh từ module | Claude → SVG | Thẻ `<use>`, xếp theo lớp parallax |
| Rig nhân vật, lip-sync | After Effects | RubberHose 3 |
| Chuyển động camera hàng loạt | AE + script JSX | `ae_camera_auto.jsx` |
| Shot chuyển động cao | Blender | 3–5 shot mỗi tập |
| Ghép, grade, vignette, render | ffmpeg | `ghep-video.py` |

**Ràng buộc:** máy hiện tại có Blender 5.3 và Python nhưng **không có After
Effects**. Script Blender kiểm chứng được bằng render thật; script JSX chỉ kiểm
tra được cú pháp cho tới khi chạy trên máy có AE.

---

## 6. Nhân vật dẫn chuyện

Định dạng này không cần nhân vật dẫn chuyện cố định — video tham chiếu chỉ có
giọng đọc, nhân vật chính đổi theo từng tập. Đề xuất:

- **Không dựng narrator riêng.** Tiết kiệm và đúng định dạng.
- **Lãnh Chúa đã dựng trở thành asset archetype** "kẻ thống trị mặc giáp", dùng
  lại cho bất kỳ nhân vật nào hợp hình, đổi màu bằng script.
- **Nhận diện kênh nằm ở intro và bảng màu**, không ở một nhân vật. Một intro
  3–4 giây dùng lại mọi tập, dựng một lần bằng Blender.

Nếu muốn có mascot riêng thì nói, nhưng mình khuyên để sau tập 5, khi đã biết
kênh đi về đâu.

---

## 7. Rủi ro đã biết

| Rủi ro | Mức | Xử lý |
|---|---|---|
| Nhịp 1 tập/tuần quá gấp cho giai đoạn đầu | **Cao** | Tích luỹ đệm 3 tập trước khi đăng; hạ thời lượng thay vì bỏ tuần |
| Chưa có giọng đọc tiếng Anh ổn định | **Cao** | Chốt phương án trước khi dựng tập 1 |
| Script AE chưa từng chạy thật | Cao | Chạy thử trên 2–3 comp trước khi áp cả tập |
| Ước tính khối lượng mượn từ kênh khác | Trung bình | Bấm giờ tập 1 rồi hiệu chỉnh |
| Thư viện lệch hẳn về trung cổ | Trung bình | Bổ sung nhóm hiện đại ở giai đoạn 0 |
| Bản quyền nhân vật Marvel/DC | Trung bình | Biết trước; cân nhắc xen kẽ nhân vật thần thoại hoặc lịch sử |
| API Blender đổi giữa các bản | Trung bình | Bẫy đã biết ghi ở `.claude/skills/video-style-pipeline/references/blender.md` |
| Ổ C chỉ còn ~22 GB | Thấp | PNG sequence chiếm chỗ nhanh; xoá sau khi ghép |

Rủi ro không ghi thành bảng được: **dựng thừa asset không dùng tới**. Cách phòng
duy nhất là shot list đi trước thư viện.

---

## 8. Còn chờ quyết định

1. **Giọng đọc tiếng Anh** — tự đọc, thuê, hay TTS. Chặn việc dựng tập 1.
2. **Nhân vật của tập đầu tiên.** Quyết định nhóm module cần bổ sung trước nhất.
3. **Tên kênh và intro.**
