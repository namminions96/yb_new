# Đọc số liệu — biến phép đo thành quyết định sản xuất

Mỗi con số trong `bao-cao.md` trả lời một câu hỏi sản xuất cụ thể. Dưới đây là
cách đọc từng cái, kèm ngưỡng rút ra từ việc đo các video kể chuyện dạng dài.

---

## Shot trung vị — quyết định quy mô dự án

Dùng **trung vị**, không dùng trung bình: một shot credits dài 25 giây kéo lệch
trung bình nhưng không nói gì về nhịp thật.

| Trung vị | Nghĩa là | Hệ quả |
|---|---|---|
| dưới 2s | Nhịp metronome của video kể chuyện dài | 20 phút ≈ 600 shot. Bắt buộc tự động hoá camera và dùng lại asset. |
| 2–3,5s | Nhịp hài / hội thoại | Cắt theo câu thoại. Đầu tư vào biểu cảm nhân vật hơn là số lượng bối cảnh. |
| trên 4s | Nhịp chậm, chiêm nghiệm | Mỗi khung phải tự nuôi sự chú ý: cần chuyển động trong khung hoặc chi tiết dày. |

Ước lượng khối lượng: `số shot ≈ thời lượng giây / trung vị`. Nhân với thời gian
dựng một shot để ra ngân sách. Nếu con số đó vô lý thì phải đổi chiến lược ngay ở
bước này, chứ không phải khi đã dựng được 80 shot.

## Phân bố độ dài shot — nhịp đều hay nhịp có nhấn

Nhìn histogram, không nhìn mỗi trung vị.

- **Tập trung hẹp** (ví dụ 86% nằm trong 1–3s): nhịp cố ý đều. Người xem không bao
  giờ phải nhìn một khung quá lâu. Đây là cơ chế giữ chân chính ở định dạng dài.
  Khi dựng, nhấn mạnh **không** bằng cách cắt chậm lại mà bằng đổi bảng màu, đẩy
  camera, hoặc một khung đối xứng.
- **Trải rộng**, có cả shot dưới 1s lẫn shot trên 6s: nhịp có nhấn. Cụm shot cực
  ngắn liên tiếp thường là shot-reverse-shot cho một câu đùa — cắt sang mặt người
  nghe ngay sau câu chốt. Shot dài là lúc cho thở hoặc thiết lập bối cảnh mới.

## Cut mỗi phút — tìm đoạn chùng

Dãy `cut_moi_phut` dao động hẹp nghĩa là không có đoạn nào bị bỏ rơi. Một phút
tụt hẳn so với các phút xung quanh là chỗ cần xem lại: thường đó chính là chỗ
người xem rời đi.

## Tỉ lệ shot tĩnh — quyết định có cần rig camera không

| Shot tĩnh hoàn toàn | Trường phái | Hệ quả |
|---|---|---|
| trên 60% | Camera khoá chết, như sân khấu | Nhịp đổi **cỡ cảnh** thay cho chuyển động camera. Cần hệ cỡ cảnh rõ ràng: toàn thân → trung → cận → đại cận. |
| 15–40% | Chuyển động vừa phải | Dùng chuyển động để nhấn, không dùng đại trà. |
| dưới 20% | Camera không bao giờ dừng | Bắt buộc tự động hoá. Biên độ thường rất nhỏ — pan 1,5–4%, zoom 3–9% — chậm tới mức không nhận ra nhưng đủ để mắt luôn có việc. |

Tỉ lệ đẩy vào và lùi ra thường xấp xỉ nhau. Lùi ra hay dùng để tiết lộ quy mô;
đẩy vào dùng cho câu thoại quan trọng và cho cận mặt nhân vật.

## Frame đứng im — quyết định lối animation

Đây là con số phân biệt hai trường phái rõ nhất.

- **Trên 40%, hold dài tới 1–2 giây**: limited animation, rig cutout, mouth chart
  theo khẩu hình. Sức hấp dẫn nằm ở thiết kế nhân vật và thoại, không ở chuyển động.
  Rẻ, và hợp khi đầu tư vào art dày.
- **Dưới 5%**: mọi frame đều nhúc nhích. Thường không phải vì nhân vật diễn nhiều
  mà vì **camera và các lớp nền luôn trôi**. Đây là cách làm cho asset phẳng trông
  đắt tiền mà không tốn công animate nhân vật.

## Độ sáng và bão hoà theo thời gian — tìm color script

Đọc hai dãy số theo từng 30 giây như một đường cong. Mỗi lần nhảy bậc rõ rệt là
một chương mới.

Ở video dài, bão hoà dao động mạnh (ví dụ 0,22 ở cảnh vũ trụ tới 0,71 ở chương
địa ngục) nghĩa là cứ 2–4 phút khán giả lại được thưởng một bảng màu hoàn toàn
mới. Đây là vũ khí chống chán quan trọng nhất ở định dạng dài, và là thứ phải
lên kế hoạch từ lúc viết kịch bản chứ không phải lúc tô màu.

Ngược lại, một đường gần như phẳng suốt 10 phút nghĩa là video dồn toàn bộ sức
hấp dẫn vào thoại và biểu cảm. Chọn hướng đó thì phần viết phải thật tốt.

## Vignette — một con số, nhiều hệ quả

Tỉ lệ góc/tâm dưới 0,9 là có vignette rõ. Nó làm hai việc cùng lúc: ép mắt vào
trung tâm khung, và làm art phẳng trông có chiều sâu điện ảnh. Nếu video tham
chiếu có, hãy thêm vào — nó rẻ và hiệu quả bất thường.

Làm vignette ở bước ghép video bằng ffmpeg thay vì trong node graph của phần mềm
3D: kiểm chứng được ngay và không phụ thuộc phiên bản.

```
-vf "vignette=angle=PI/5:mode=backward"
```

## Palette — màu thương hiệu và màu bối cảnh

Tách bảng màu làm hai nhóm:

- **Màu nhận diện** (2–4 mã): màu của nhân vật chính, giữ nguyên ở mọi bối cảnh.
  Đây là thứ giúp nhân vật luôn tách khỏi nền dù nền đổi sang đỏ địa ngục hay
  xanh vũ trụ.
- **Màu bối cảnh**: đổi hẳn theo chương.

Chú ý quan hệ nóng–lạnh giữa nhân vật và nền. Nhân vật màu lạnh trên nền ấm (hoặc
ngược lại) hút mắt ngay mà không cần viền sáng hay outline. Bão hoà trung bình
thấp (quanh 0,32) thường là cố ý — màu bị "bẩn" đi để trông như comic in giấy.

Khi một prop hoặc một mảng text đột ngột phá luật bằng bão hoà rất cao, đó là
tín hiệu "đây là điểm nhấn". Dùng tiết kiệm thì nó hiệu quả.

---

## Những thứ số liệu không đo được — phải nhìn

Luôn xem contact sheet và vài frame full-res trước khi kết luận:

- **Bố cục và tỉ lệ nhân vật trong khung.** Nhân vật chiếm 55–70% chiều cao khung
  là tối ưu cho điện thoại; 35–45% là bố cục cho màn hình lớn.
- **Cách xử lý text.** Video không có caption nào mà chỉ có text như đạo cụ trong
  thế giới phim là một lựa chọn rất khác với video dùng nhãn tên nhân vật.
- **Chất liệu nét.** Line dày đều, line có độ dày biến thiên, hay không có line —
  ba thứ này đòi ba quy trình sản xuất khác nhau.
- **Vùng an toàn.** Watermark cố định ở góc buộc mọi bố cục phải tránh chỗ đó.
- **Có dùng stock hay B-roll không.** Nếu không, nhận diện thương hiệu sẽ rất mạnh
  nhưng chi phí asset cao hơn nhiều.
