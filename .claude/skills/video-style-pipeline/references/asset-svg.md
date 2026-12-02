# Asset flat-vector bằng SVG

SVG sinh trực tiếp là cách nhanh nhất để ra asset animation phẳng: sửa được tới
từng mảng màu, diff được trong git, và import thẳng vào After Effects ở chế độ
**Composition – Retain Layer Sizes** là có sẵn layer tách rời để rig.

---

## Quy ước hình hoạ

Phong cách flat-vector hiện đại (kiểu các kênh kể chuyện dạng dài) có bốn đặc
điểm bắt buộc. Thiếu một cái là asset trông "phẳng chết":

1. **Không outline đen.** Tách khối bằng chênh lệch sắc độ, không bằng viền.
2. **Mỗi shape có một gradient dọc nhẹ** cộng một lớp tối ở mép dưới. Đây là thứ
   tạo cảm giác giấy cắt dán nhiều tầng.
3. **Bóng đổ ellipse mờ dưới chân nhân vật** để dính nhân vật vào mặt đất.
4. **Hình khối bo tròn**, không góc nhọn trừ khi cố ý.

Hai gradient dùng lại cho mọi shape:

```xml
<linearGradient id="sh" x1="0" y1="0" x2="0" y2="1">
  <stop offset="0" stop-color="#000" stop-opacity="0"/>
  <stop offset=".55" stop-color="#000" stop-opacity="0"/>
  <stop offset="1" stop-color="#000" stop-opacity=".30"/>
</linearGradient>
<linearGradient id="hl" x1="0" y1="0" x2="0" y2="1">
  <stop offset="0" stop-color="#fff" stop-opacity=".16"/>
  <stop offset=".45" stop-color="#fff" stop-opacity="0"/>
</linearGradient>
```

Cách dùng: vẽ shape với màu nền, rồi vẽ **đúng shape đó một lần nữa** với
`fill="url(#sh)"` đè lên.

---

## Đặt tên lớp để rig được

Đây là quyết định rẻ nhất và có giá trị nhất trong cả quy trình. Đặt tên lớp sai
thì mỗi nhân vật mới phải rig lại từ đầu.

Nhân vật — nhóm theo bộ phận, đánh số theo thứ tự vẽ từ sau ra trước:

```
L0_bong            bóng đổ dưới chân
L1_aochoang_sau    lớp sau cùng
L2_chan_trai / L2_chan_phai
L3_than            thân + thắt lưng
L4_aochoang_truoc
L5_tay_trai / L5_tay_phai
L6_phu_kien
L7_dau             gồm L7_matna, L7_mat, L7_mieng lồng bên trong
```

Bối cảnh — đánh số theo **thứ tự parallax**, lớp 0 đứng yên, lớp cuối chạy nhanh
nhất khi camera di chuyển:

```
L0_tuong      0%    nền xa nhất
L1_cuaso      10%
L2_vet_sang   10%
L3_cot        25%
L5_chu_the    40%   chủ thể chính của bối cảnh
L6_san        60%
L7_tien_canh  70%   props gần camera
L8_bui        100%  hạt bụi lơ lửng
L9_vignette          luôn trên cùng
```

Ghi luôn phần trăm parallax vào comment trong file SVG. Người rig sẽ cảm ơn bạn.

---

## Ba mẫu sinh asset hàng loạt

Một video 20 phút cần hàng chục nhân vật và 60–80 bối cảnh. Vẽ tay từng cái là
không khả thi. Ba mẫu dưới đây giải quyết gần hết khối lượng.

### 1. Thư viện module bối cảnh

Mỗi module là một `<symbol>` trong khung chuẩn (ví dụ `viewBox="0 0 100 120"`).
Dựng bối cảnh mới = một file SVG chỉ gồm các thẻ `<use>` đặt đúng vị trí và tỉ lệ,
xếp theo thứ tự lớp.

Viết một script Python giữ các module trong một dict rồi xuất ra file SVG, trong
đó file SVG **vừa là thư viện vừa tự hiển thị thành bảng tra cứu**. Thêm module
mới = thêm một mục vào dict rồi chạy lại.

Nhóm module nên có: kiến trúc (cột, cửa sổ, cửa, lan can, bậc thang, đuốc, giá
nến), nội thất (bàn, ghế, kệ, khung tranh), thiên nhiên (cây, đá, dãy núi, mây,
nền tuyết), props và UI (sách, rương, màn hình điều khiển, quả địa cầu, vòng
phép). Khoảng 24 module là đủ để ghép ra phần lớn bối cảnh.

### 2. Kit biểu cảm

Điểm then chốt: **cảm xúc nằm ở mí và lông mày, không ở con ngươi**. Nhờ vậy một
mặt nạ kim loại không có cơ mặt vẫn diễn được giận, nghi ngờ, sững sờ — chỉ cần
hai thanh lông mày trượt và khe mắt đổi hình.

Bộ tối thiểu: 8 trạng thái mắt người (thường, giận, lo lắng, trợn, nheo, nhắm,
liếc, khinh), 8 khẩu hình miệng (nghỉ, cười, A, O, E, M/B/P, mếu, nghiến). Với
video dài, lip-sync theo khẩu hình chuẩn là quá tốn; mở/đóng theo nhịp thoại là
đủ và đó cũng là điều các kênh lớn thực sự làm.

Tránh dùng mảng màu da để che bớt mắt khi làm trạng thái nheo — nó khoá asset vào
một tông da. Vẽ tròng mắt thành hình thấu kính thay vì che.

### 3. Biến thể màu nhân vật

Một rig, nhiều nhân vật. Script đọc file nhân vật gốc, thay 5–6 mã màu theo vai
trò (màu chính, màu trung gian, màu tối, lòng mũ trùm, thắt lưng), xuất ra file
mới. **Tên lớp giữ nguyên** nên rig trong AE dùng lại được ngay.

Giữ cố định màu kim loại và màu kim loại quý để các phe vẫn thuộc cùng một thế
giới. Chỉ đổi màu vải và màu đặc trưng.

Nếu cần ghép nhiều biến thể vào một file (bảng so sánh), phải đổi tên id để tránh
trùng:

```python
def prefix_ids(svg_text, prefix):
    ids = set(re.findall(r'id="([^"]+)"', svg_text))
    out = svg_text
    for i in sorted(ids, key=len, reverse=True):
        out = out.replace('id="%s"' % i, 'id="%s%s"' % (prefix, i))
        out = out.replace('url(#%s)' % i, 'url(#%s%s)' % (prefix, i))
        out = out.replace('href="#%s"' % i, 'href="#%s%s"' % (prefix, i))
    return out
```

---

## Bẫy hay gặp

- **Mảng màu giống nhau dính thành một khối.** Hai chân cạnh nhau cùng màu sẽ đọc
  thành một ống. Thêm một dải tối hẹp ở khe giữa.
- **Tay cùng màu áo thì biến mất.** Hạ sắc độ tay áo xuống một bậc.
- **Áo choàng nuốt mất chân.** Tách áo choàng thành hai cánh hai bên thay vì một
  tấm chuông phía sau, chừa chỗ cho chân và giày đọc được.
- **Màu nhân vật phải tách khỏi nền.** Kiểm tra bằng cách ghép thử vào đúng bối
  cảnh sẽ dùng, không kiểm tra trên nền trắng.
- **Tỉ lệ nhân vật trong khung.** 55–70% chiều cao khung cho shot hội thoại nếu
  khán giả xem trên điện thoại.

Luôn render thử một khung ghép đủ nhân vật + bối cảnh và **nhìn nó** trước khi
dựng hàng loạt. Lỗi tỉ lệ chỉ lộ ra khi các thành phần đứng cạnh nhau.
