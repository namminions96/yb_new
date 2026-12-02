# Phân tích visual chi tiết – 2 video trong thư mục "Dự án DOM"

> Cách thực hiện: giải mã toàn bộ 2 file bằng ffmpeg, dựng contact sheet (96 + 96 ô),
> đọc frame full-res 1280×720 tại các mốc chủ chốt, chạy scene-detection (803 cut),
> đo phase-correlation từng shot để xác định pan/zoom, đo histogram sáng/bão hoà theo
> thời gian, trích palette bằng median-cut và lấy mẫu pixel tại vị trí cụ thể.
> **Chỉ phân tích hình ảnh** – phần audio/VO/nhạc không nằm trong phạm vi báo cáo này.

---

## 0. Thông số kỹ thuật & chỉ số đo được

| | **Video A** – *Avengers vs Dr. Doom (TOON SANDWICH)* | **Video B** – *The ENTIRE History Of Doctor Doom* |
|---|---|---|
| Thời lượng | 5:12 (312 s) | 23:55 (1435 s) |
| Độ phân giải / fps | 1280×720, 24 fps, H.264 | 1280×720, 24 fps, H.264 |
| Bitrate video | 506 kb/s | 897 kb/s |
| Số cut phát hiện | 94 → **95 shot** | 709 → **710 shot** |
| Độ dài shot TB / trung vị | 3,29 s / **2,50 s** | 2,02 s / **1,83 s** |
| Nhịp cut | 17–27 cut/phút | **23–36 cut/phút, cực kỳ đều** |
| Camera tĩnh hoàn toàn | **73 %** số shot | **15 %** số shot |
| Shot có pan/track | 21 % | **50 %** |
| Shot có zoom (in/out) | 23 % | **67 %** |
| Frame đứng im tuyệt đối (mẫu 20 s) | **62 %** | **1 %** |
| Độ sáng TB (luma 0–1) | 0,351 | 0,435 |
| Bão hoà TB | 0,320 | 0,398 |
| Vignette (góc/tâm) | 1,07 → **không vignette** | 0,75 → **vignette mạnh ~25 %** |
| Watermark | TOON SANDWICH (trái dưới) + ArtSpear Entertainment (phải dưới), **thường trực** | không có |

**Kết luận nhanh:** hai video đại diện cho **hai trường phái hoàn toàn đối lập**.
Video A = *character-driven comedy*, art dày, animation tiết kiệm (limited animation),
camera khoá chết, hài nằm ở biểu cảm + thoại. Video B = *motion-graphics storytelling*,
art phẳng nhưng **mọi frame đều chuyển động**, camera không bao giờ đứng yên,
giữ chân người xem bằng dòng chảy thị giác liên tục suốt 24 phút.

---

## 1. Phong cách art tổng quan & bối cảnh

### 1.1 Video A – "Toon Sandwich" (ArtSpear Entertainment)

- **2D digital drawing, vẽ tay hoàn toàn** (không phải vector thuần, không phải 3D).
- Đường nét: **contour đen rất dày (6–10 px ở 720p)**, nét có độ dày biến thiên
  (tapered), rõ ràng là nét brush trong Photoshop/Clip Studio chứ không phải stroke
  đều của Illustrator. Nét trong (chi tiết giáp, nếp vải) mảnh hơn ~2–3 px → tạo
  **phân cấp nét 3 tầng**: viền ngoài nhân vật > viền chi tiết lớn > line chi tiết nhỏ.
- Tô màu: **cel-shading 2 tầng** (base + shadow) cho nhân vật, cộng thêm một lớp
  **airbrush gradient mềm** để tạo khối ở áo choàng và kim loại → nhìn "dày" hơn
  cartoon phẳng nhưng vẫn giữ chất comic.
- Bối cảnh: **matte painting vẽ tay, soft brush**, gần như không có nét đen –
  đối lập có chủ đích với nhân vật (nhân vật line dày → luôn nổi khỏi nền).
- Toàn bộ video chỉ dùng **1 bối cảnh duy nhất**: hoang mạc nứt nẻ + dãy núi mờ +
  trời hoàng hôn mây cuộn. Đây là chiến lược sản xuất rất khôn: 1 background,
  tái sử dụng ~90 shot, chỉ đổi khoảng cách camera và vị trí nhân vật.
- Rig: **cutout puppet** – nhân vật được cắt thành bộ phận (đầu, thân, tay trên,
  tay dưới, bàn tay, áo choàng) và animate bằng xoay/dịch, miệng dùng bộ
  **mouth-chart phoneme** đổi ảnh. Bằng chứng: 62 % frame là frame đứng hoàn toàn,
  có hold dài tới **46 frame (~1,9 s) không nhúc nhích**.

### 1.2 Video B – Flat-vector / "2.5D motion graphics"

- **Vector phẳng, KHÔNG có outline đen**, hình khối bo tròn, tỉ lệ nhân vật
  "bean-shaped" (đầu to, thân ống, chân tay hình que bo tròn).
- Mỗi mảng màu có **một lớp shading rất nhẹ**: gradient dọc + inner-shadow mềm ở
  mép dưới của shape → tạo cảm giác giấy cắt dán nhiều tầng (paper-cut / 2.5D).
- Bối cảnh dựng bằng **layer phẳng xếp lớp theo chiều sâu** (foreground props →
  mid-ground → wall → window → sky), mỗi layer parallax khác nhau khi camera di chuyển.
- Hậu kỳ phủ lên toàn bộ: **vignette ~25 %**, **hạt bụi trắng lơ lửng** (particle
  dust, thấy rõ ở mọi cảnh nội thất và vũ trụ), **ánh sáng god-ray / glow mềm**.
- Không có watermark, không có outline → toàn bộ "độ sang" đến từ shading + lighting
  + chuyển động, không đến từ độ chi tiết nét vẽ.
- Đây là pipeline **After Effects (hoặc Animate) + rig nhân vật vector + camera 3D/parallax**,
  rất giống style các kênh kể chuyện lịch sử/comic lore dạng dài.

### 1.3 Cái nào Claude làm được trực tiếp – cái nào phải dùng công cụ khác

| Hạng mục | Claude làm trực tiếp được? | Cách làm thực tế |
|---|---|---|
| Storyboard / shot list / script timing | ✅ Rất mạnh | Claude viết bảng shot list kèm timecode, độ dài, mô tả camera, lời thoại. Đây là việc nên giao cho Claude đầu tiên. |
| **Asset vector phẳng (style Video B)** | ✅ Được, qua **SVG code** | Claude viết trực tiếp SVG cho nhân vật, props, background layer (shape bo tròn + linearGradient + feDropShadow). Xuất SVG → import vào AE/Figma/Animate để rig. **Đây là điểm mạnh nhất của Claude với style này.** |
| Hoạt hình vector phẳng hoàn chỉnh | ⚠️ Được một phần | Claude viết được **HTML/CSS/JS canvas hoặc SVG+GSAP** animation chạy trong trình duyệt, hoặc viết **Remotion (React) / Lottie JSON** để render ra video. Chất lượng đạt được ~70–80 % Video B nếu asset tốt. |
| **Art vẽ tay, line dày, matte painting (style Video A)** | ❌ Không | Claude không tạo được ảnh raster. Phải vẽ tay (Photoshop / Clip Studio / Procreate) hoặc dùng AI image gen, rồi rig. |
| Rig cutout puppet + lip-sync | ❌ Không | After Effects (Duik Ángela / RubberHose) hoặc Adobe Animate, Moho, Cartoon Animator 5. |
| Camera parallax, zoom/pan mượt (Video B) | ⚠️ Gián tiếp | Claude viết được **AE expression** (`wiggle`, `linear`, `ease`), script ExtendScript/JSX để tự động hoá camera move hàng loạt shot. Rất hữu ích khi có 710 shot. |
| Scene 3D (nếu muốn nâng cấp) | ⚠️ Gián tiếp | Claude viết **Blender Python script** để dựng set, đặt camera, bake lighting. Không có cảnh 3D thật nào trong 2 video này. |
| Stock / B-roll | – | **Không video nào dùng stock hay B-roll.** 100 % là asset tự sản xuất. Đây là lý do cả hai giữ được nhận diện thương hiệu rất mạnh. |
| Bảng màu, kiểm tra tương phản, palette hệ thống | ✅ | Claude sinh palette, kiểm tra contrast ratio, xuất file .ase/JSON cho cả team. |
| Tự động hoá dựng (cut theo nhịp, render hàng loạt) | ✅ | Claude viết script ffmpeg / Python để cắt, ghép, chèn, chuẩn hoá màu, render. |

---

## 2. Nhân vật và độ chi tiết

### 2.1 Video A

**Dàn nhân vật:** Doctor Doom (phiên bản comic cổ điển), Captain America, Thor,
Hulk, Hawkeye, Black Widow, và một nhân vật "người thật" đeo kính (caricature diễn viên).

Độ chi tiết đo được trên frame full-res:

- **Mặt nạ Doom**: khoảng **40–50 mảng riêng biệt** – rivet, đường nối tấm giáp,
  khe miệng, hốc mắt. Mắt có **lòng trắng + tròng nâu + highlight trắng 1 chấm**,
  lông mày vẽ chìm vào kim loại để biểu cảm được (rất quan trọng: mặt nạ kim loại
  mà vẫn diễn được cảm xúc).
- **Áo giáp**: ngực có **lưới ô vuông 6×5 ô**, mỗi ô có hoạ tiết kim cương nhỏ bên trong.
  Vai có **2 huy hiệu tròn hoạ tiết khác nhau** nối bằng **dây xích vẽ từng mắt**.
  Tay/chân là các tấm giáp xếp lớp, mỗi tấm có highlight trắng chạy dọc mép.
- **Áo choàng**: 5–7 nếp gấp lớn, mỗi nếp có vùng tối riêng; mép trong áo choàng
  dùng tông xanh đậm hơn ~30 % so với mặt ngoài.
- **Mặt người (Thor, Hawkeye, Black Widow…)**: vẽ theo lối **caricature bán tả thực** –
  nhận ra được diễn viên nhưng vẫn là cartoon. Râu Thor vẽ bằng ~15 nhát brush chồng lớp,
  tóc xoăn vẽ từng cụm chứ không phải một khối.
- Tỉ lệ cơ thể: **~7 đầu**, gần tả thực. Đây là điểm tạo "chất Toon Sandwich":
  tỉ lệ nghiêm túc + hành vi hài hước.

**Cách tạo để đạt chất lượng tương tự:**
1. Vẽ character sheet ở **2000–3000 px** (turnaround: front / 3-4 / side) trong
   Clip Studio hoặc Photoshop, brush có pressure-taper.
2. Tách layer theo bộ phận ngay từ khi vẽ (head / torso / upper-arm / forearm /
   hand A-B-C / cape-front / cape-back).
3. Vẽ **mouth chart** 8–12 khẩu hình + 4–6 bộ mắt (thường, nheo, trợn, nhắm).
4. Import PSD vào After Effects, rig bằng **Duik Ángela**; lip-sync bằng
   **Joysticks 'n Sliders** hoặc time-remap thủ công.
5. Giữ nguyên tắc: **line nhân vật luôn dày hơn mọi thứ trong nền.**

### 2.2 Video B

- Thiết kế **cực kỳ tối giản, dễ nhân bản**: thân = 1 shape bo tròn, chân tay = ống bo tròn,
  bàn tay = mitten 4 ngón. Không có outline.
- **Mắt là tài sản lớn nhất**: oval trắng rất to (~1/4 chiều cao đầu), con ngươi đen,
  và một **mí dưới/trên hình cung** riêng – chính cái mí này gánh gần như toàn bộ
  biểu cảm (giận, lo, vui, khinh). Mặt nạ Doom cũng áp dụng đúng cơ chế đó:
  khe mắt chữ nhật + lông mày kim loại trượt lên xuống.
- Miệng: 1 shape đơn giản, chỉ ~6–8 trạng thái, **không lip-sync chuẩn phoneme** –
  chỉ mở/đóng theo nhịp thoại. Đây là lựa chọn tiết kiệm có chủ đích cho video 24 phút.
- Shading nhân vật: mỗi shape có **1 gradient dọc nhẹ + inner shadow mép dưới**,
  cộng **1 bóng đổ ellipse mờ dưới chân** → dính nhân vật vào mặt đất.
- Nhận diện nhân vật dựa **100 % vào màu + silhouette**, không vào chi tiết:
  Doom = xanh lá + mũ trùm + mặt nạ xám; Dr. Strange = đỏ + xanh dương + tóc hai bên bạc;
  Thing = cam khối; Fantastic Four = xanh navy + số 4.
- Số nhân vật rất lớn (hàng chục), nhưng vì template giống nhau nên chi phí sản xuất thấp.

**Cách tạo để đạt chất lượng tương tự:**
1. Dựng **1 template nhân vật gốc** (head / body / arm / leg / hand) trong Illustrator
   hoặc trực tiếp bằng **SVG do Claude sinh**.
2. Mỗi nhân vật mới = đổi màu + đổi tóc/mũ + đổi phụ kiện. Giữ nguyên rig.
3. Rig trong AE bằng **RubberHose 3** (tay chân ống cong) – đúng cảm giác chuyển động
   trong video B.
4. Bộ mắt làm bằng **shape layer + path animation cho mí**, điều khiển bằng slider.
5. Luôn kèm **bóng đổ ellipse** + **inner shadow** trên mọi shape, nếu không sẽ bị
   "phẳng chết" và mất hẳn chất lượng.

---

## 3. Background và các chủ thể khác

### 3.1 Video A – một bối cảnh, khai thác triệt để

Cấu trúc 4 lớp:
1. **Trời** (chiếm 55–60 % khung hình): mây vẽ bằng brush cụm tròn chồng lớp,
   2 tầng mây – tầng tối phía trên, tầng được mặt trời rọi ở giữa.
2. **Mặt trời**: quầng sáng khuếch tán, **luôn nằm sau nhân vật**, tạo
   rim-light tự nhiên và tách silhouette.
3. **Dãy núi mờ**: giảm tương phản mạnh (atmospheric perspective), gần như hoà vào trời.
4. **Mặt đất nứt nẻ**: vệt nứt + bụi cây khô, vẽ thưa, **không chi tiết** để không
   cạnh tranh với nhân vật.

Props xuất hiện rất ít và luôn là **điểm nhấn hài**: điện thoại (UI giả lập),
tấm thẻ "SMASH OR PASS?", khiên Captain America, búa Mjolnir.
Props được vẽ **chi tiết hơn hẳn nền** và thường chiếm 40–60 % khung hình khi xuất hiện.

### 3.2 Video B – khoảng 60–80 bối cảnh khác nhau

Đây là điểm đầu tư lớn nhất của video B. Đếm được từ contact sheet: lều du mục tuyết,
lâu đài Latveria nội/ngoại, phòng thí nghiệm đại học, giảng đường, lò rèn tu viện Tây Tạng,
phòng ngai vàng, boong-ke điều khiển, thành phố New York, bãi biển kho báu, vũ trụ/Trái Đất,
Địa ngục Mephisto, Battleworld tinh thể, nghĩa địa, bệnh viện, toà thị chính, đền thờ phép thuật…

Nguyên tắc dựng background:
- **Luôn 3–5 lớp** rõ rệt, lớp xa giảm tương phản + ngả về màu trời.
- **Khung hình đối xứng tuyệt đối** khi cần uy quyền (phòng ngai vàng, đền thờ,
  shot mở đầu và shot kết thúc) – đây là motif lặp lại xuyên suốt.
- Chi tiết nền được "gợi" bằng icon đơn giản: cửa sổ = chữ nhật sáng, thành phố =
  khối xám + ô vuông vàng, rừng = tam giác.
- **Mọi nguồn sáng trong nền đều có glow**: nến, đuốc, cửa sổ, màn hình, phép thuật.
- Các màn hình UI (bảng điều khiển của Doom, TV tin tức, bản đồ Trái Đất) được
  thiết kế như **infographic**: icon + checkmark + biểu đồ – giúp khán giả hiểu
  thông tin ngay cả khi không nghe lời thoại.

**Cách tạo:** dựng **thư viện component dùng lại** (cửa sổ, cột, đuốc, bàn, cây, nhà)
rồi lắp ghép – đó là cách duy nhất để ra 60–80 bối cảnh trong một video. Claude
có thể sinh toàn bộ thư viện này dưới dạng **SVG symbol library**.

---

## 4. Màu sắc (mã màu đo trực tiếp từ frame)

### 4.1 Video A – palette hoàng hôn ám khói

| Vai trò | Mã màu | Ghi chú |
|---|---|---|
| Xanh Doom (áo/mũ) | `#165842` → `#196629` | xanh lục ngả lam, **tối và trầm** |
| Xanh Doom (bóng) | `#0E1A16` | gần như đen |
| Xanh Doom (sáng) | `#4A6052` | |
| Kim loại giáp | `#9BA89F` / `#A4A7A7` | xám ngả lục nhẹ |
| Mặt trời / tâm sáng | `#FDB97D` | |
| Trời ấm | `#E09165` → `#B16646` | |
| Mây tối | `#2D363B` / `#23292C` | |
| Núi mờ | `#937F6C` | |
| Mặt đất | `#544436` → `#BAA187` | |
| Line art | `#000000` | đen tuyệt đối |

**Phân bổ:** ~45 % tông cam-nâu (nền) · ~20 % xám xanh đậm (mây, giáp) ·
~15 % xanh lục (Doom) · ~20 % đen (line + bóng).
Nguyên lý: **nền ấm – nhân vật lạnh**. Doom xanh lục lạnh đặt trên nền cam nóng →
tương phản bổ túc, mắt bị hút vào nhân vật ngay lập tức mà không cần outline sáng.
Bão hoà trung bình chỉ 0,32 – màu bị "bẩn" có chủ đích để trông như comic in giấy.

Riêng các **prop hài** thì phá luật: thẻ "Smash or Pass" dùng `#870D38` (đỏ mận),
`#E8E753` (vàng chanh), `#AF1635`, `#0A84FF` – bão hoà cao vọt → **tín hiệu
"đây là điểm nhấn gây cười"**, mắt bắt ngay.

### 4.2 Video B – palette rực, phân vùng theo chương

| Vai trò | Mã màu |
|---|---|
| Xanh Doom chính | `#378F4D` / `#2E7A3E` / `#479E52` |
| Xanh Doom tối (bóng, mũ trùm) | `#1D542F` / `#0E1D14` |
| Mặt nạ / giáp | `#8B919D` / `#C5CED3` |
| Vàng kim (viền, huy hiệu, god-ray) | `#F7BC40` / `#B89436` / `#F9D161` |
| Trời ban ngày / cửa sổ | `#A3D1F8` / `#A8D4F6` |
| Đêm xanh lam | `#30394F` / `#101639` / `#000818` |
| Tường kem / đền thờ | `#F0E6D1` / `#B6ADA5` |
| Địa ngục | `#C1603C` / `#D98146` / `#F8AD4E` / `#98412F` |
| Ma thuật / Strange | `#5459AC` / `#5975CC` / `#9C262A` (áo choàng đỏ) |
| Gỗ / nội thất | `#705842` / `#48311F` |

**Phân bổ & chiến lược:** video dùng **color-scripting theo chương** – đo được
bão hoà dao động từ 0,22 (cảnh vũ trụ/trắng) tới **0,71 (chương Địa ngục, phút 15–17)**,
độ sáng từ 0,29 (Latveria về đêm) tới 0,65 (cảnh ngoài trời ban ngày).
Nghĩa là: **cứ 2–4 phút là cả bảng màu đổi hẳn một lần**. Đây chính là cơ chế
chống chán quan trọng nhất của một video 24 phút.

Bộ 3 màu thương hiệu bất biến xuyên suốt: **xanh lá `#378F4D` + vàng kim `#F7BC40`
+ xám giáp `#8B919D`**. Dù cảnh đổi sang địa ngục đỏ hay vũ trụ xanh tím,
Doom vẫn giữ nguyên bộ 3 này → luôn tách khỏi nền.

---

## 5. Ánh sáng

### 5.1 Video A
- **Một setup duy nhất cho cả video**: mặt trời hoàng hôn phía sau → **back-light**.
- Nhân vật được tô sáng mép (rim-light) tông cam nhạt ở vai và cạnh áo choàng,
  phần thân trước giữ tối hơn nền → silhouette luôn đọc được.
- **Không có chuyển ngày-đêm**, không đổi môi trường. Độ sáng đo theo từng 30 s
  gần như là đường thẳng (0,32–0,36) suốt 10 phút đầu, chỉ nhảy lên 0,63 ở credits.
- Hiệu ứng sáng duy nhất: **tia sét xanh lá `#1E7A3A`** chạy trên ngực giáp Doom,
  dùng additive glow – xuất hiện đúng vào những câu thoại cần nhấn.
- Ưu điểm: rẻ, nhất quán, dễ sản xuất. Nhược điểm: phải gánh toàn bộ sự hấp dẫn
  bằng thoại và biểu cảm.

### 5.2 Video B – ánh sáng là công cụ kể chuyện chính
Đo được các chuyển môi trường rõ rệt (độ sáng trung bình mỗi 30 giây):

- **0–2 phút**: 0,54 → 0,35 – mở bằng đền thờ sáng rực rồi chìm vào đêm tuyết Latveria.
- **Phút 4–4,5**: nhảy lên **0,65** – cảnh ngoài trời/vũ trụ sáng, "thở".
- **Phút 7–7,5**: tụt xuống **0,29** kèm bão hoà vọt lên 0,49 – bước vào chương tối.
- **Phút 15–17**: bão hoà **0,55 → 0,71 → 0,65**, sáng 0,32–0,36 – **chương Địa ngục**,
  đỏ cam rực nhất toàn video.
- **Phút 20–21**: sáng 0,61 – cao trào ánh sáng vàng (cảnh thần thánh/god-ray).

Kỹ thuật ánh sáng cụ thể:
- **God-ray hình nan quạt vàng** sau lưng Doom ở các shot "uy quyền" (phút 0:05, 20:40, 23:52).
- **Glow mềm quanh mọi nguồn sáng** + **lens-flare đơn giản hoá** ở mặt trời/ngôi sao.
- **Ánh sáng lạnh xanh cho phòng thí nghiệm**, **ấm vàng cho nội thất gỗ**,
  **tím-xanh cho phép thuật**, **đỏ cam cho địa ngục** – mỗi không gian một nhiệt độ màu riêng.
- **Vignette 25 %** phủ đều mọi shot → ép mắt vào trung tâm, đồng thời làm
  art phẳng trông "có chiều sâu điện ảnh".
- Ngày ↔ đêm được xử lý bằng cách **đổi màu bầu trời + đổi màu cửa sổ + bật/tắt
  đèn nội thất**, không đổi asset nhân vật → rất tiết kiệm.

---

## 6. Nhịp dựng – đoạn nào nhấn, khi nào cắt

### 6.1 Video A (95 shot)
Phân bố độ dài shot: 8 % dưới 1 s · 26 % từ 1–2 s · **31 % từ 2–3 s** · 15 % từ 3–4 s ·
14 % từ 4–6 s · 7 % trên 6 s (dài nhất 25,4 s).

Cấu trúc nhịp:
- **0–30 s (mở)**: 21 cut – nhịp nhanh, giới thiệu Doom bằng loạt shot đổi cỡ cảnh
  liên tục (toàn thân → trung → cận → đại cận) để "khoá" người xem.
- **30–70 s**: nhịp **punchline** – xuất hiện chuỗi shot cực ngắn 0,8–1,6 s
  (ở 38,7 s / 39,5 s / 40,6 s). Đây là **shot-reverse-shot cho câu đùa**:
  cắt sang mặt người nghe ngay sau câu chốt để lấy phản ứng. Đây là nhịp hài kinh điển.
- **Giữa video**: 17–20 cut/phút, ổn định, xen các shot dài 4–6 s cho đoạn thoại dài.
- **Phút 3–4**: vọt lên **27 cut/phút** – cao trào tranh cãi nhiều nhân vật.
- **Phút cuối**: 0 cut – credits tĩnh, có nút Subscribe animate.

Quy luật cắt: **cắt theo câu thoại, không cắt theo hành động.** Mỗi khi đổi người nói →
cắt. Mỗi khi có punchline → cắt sang reaction. Cắt cứng 100 %, **không dùng dissolve/wipe**.

### 6.2 Video B (710 shot) – nhịp "metronome"
Phân bố: 4 % dưới 1 s · **21 % từ 1–1,5 s · 34 % từ 1,5–2 s · 31 % từ 2–3 s** ·
chỉ 10 % trên 3 s · **không có shot nào quá 9,4 s**.
→ **86 % số shot nằm gọn trong khoảng 1–3 giây.**

Đây là mô hình dựng cho video kể chuyện dài:
- **Cứ mỗi 1 đến 2 câu narration là đổi hình.** Người xem không bao giờ phải
  nhìn một khung hình quá 3 giây → gần như không có cơ hội để "drop off".
- Mật độ cut gần như không đổi suốt 24 phút (23–36 cut/phút). Không có đoạn chùng.
  Đây là điểm mấu chốt giúp giữ retention ở độ dài 24 phút.
- **Nhấn mạnh không bằng cách cắt chậm lại, mà bằng cách**:
  (a) đổi hẳn bảng màu (chương mới),
  (b) đẩy camera push-in vào cận mặt nạ Doom,
  (c) dùng shot đối xứng tuyệt đối với god-ray.
- Các shot dài nhất (6–9 s) rơi vào cảnh thiết lập bối cảnh mới hoặc cảnh hoành tráng
  (vũ trụ, Battleworld) – cho người xem "thở" rồi lại tăng tốc.
- Cắt cứng là chủ đạo; chuyển cảnh mềm chỉ dùng ở ranh giới chương (fade/whip theo
  hướng chuyển động của camera).

---

## 7. Bố cục, chiều sâu và xử lý text

### 7.1 Video A
- **Bố cục trung tâm (centered) là mặc định.** Nhân vật chính đứng giữa, chiếm
  **35–45 % chiều cao khung** ở shot toàn thân, và tràn khung ở shot cận.
- Khi có 2 nhân vật: **chia khung 1/3 – 2/3**, người đang nói lớn hơn và
  gần camera hơn; người nghe bị cắt cụt ở mép khung (crop mạnh) → tạo chiều sâu
  giả bằng chênh lệch kích thước, không cần blur.
- Khi có 4–6 nhân vật: xếp thành **hàng ngang có cao độ so le** (Hulk cao nhất,
  Hawkeye thấp nhất) → đường viền trên của nhóm tạo thành một đường gãy khúc dễ nhìn.
- **Vùng an toàn**: hai góc dưới luôn bị watermark chiếm (TOON SANDWICH trái,
  ArtSpear phải) → mọi nhân vật đều được đặt cao hơn, không bao giờ đè lên.
- **Text gần như bằng 0.** Không caption, không lower-third, không title card.
  Text chỉ xuất hiện **như một đạo cụ trong thế giới phim** (màn hình điện thoại,
  tấm thẻ Smash-or-Pass). Đây là lý do khung hình không bao giờ bị rối.
- Khi có text đạo cụ: nó được đặt **chính giữa, chiếm 50–60 % khung, nền làm mờ (defocus)**
  → người xem bị ép đọc, không phải chia sự chú ý.
- Typography của đạo cụ: chữ in đậm nghiêng, **viền đen dày + đổ bóng cứng lệch 4–6 px**,
  màu bão hoà cao – đọc được ngay cả ở 240p trên điện thoại.

### 7.2 Video B
- **Hai kiểu bố cục xen kẽ:**
  1. **Đối xứng trục giữa tuyệt đối** – dùng cho uy quyền, nghi lễ, mở/kết video
     (ngai vàng, đền thờ, cổng địa ngục). Doom luôn ở chính tâm.
  2. **Bố cục lệch theo quy tắc 1/3** – dùng cho hội thoại: hai nhân vật đứng ở
     1/3 trái và 1/3 phải, khoảng trống giữa dành cho bối cảnh quan trọng.
- **Chiều sâu tạo bằng 4 kỹ thuật chồng lên nhau**:
  (a) layer parallax khác tốc độ, (b) giảm tương phản theo khoảng cách,
  (c) props foreground tối màu ở mép khung (cột, rèm, lan can) đóng khung tự nhiên,
  (d) vignette.
- Nhân vật chiếm **~55–70 % chiều cao khung** ở shot hội thoại – **lớn hơn hẳn video A**,
  phù hợp với việc xem trên điện thoại.
- **Text được dùng rất có kỷ luật**: chỉ là **nhãn tên nhân vật** (`the baron`,
  `cynthia`, `the purple man`) ở chữ thường, font sans-serif đơn giản, kèm
  **mũi tên vẽ tay cong** trỏ vào nhân vật. Nhãn xuất hiện ~1–2 s rồi biến mất.
- Text luôn đặt vào **vùng trống nhất của khung** (bầu trời, tường), không bao giờ
  đè lên mặt nhân vật, và luôn có độ tương phản cao với nền ngay phía sau nó.
- Các bảng thông tin (UI, bản đồ, giấy chứng nhận, màn hình TV) được dựng thành
  **một shot riêng chiếm trọn khung** thay vì chèn đè lên cảnh → không gây rối.

---

## 8. Camera angle, composition và chuyển động camera

### 8.1 Video A – camera khoá chết (73 % shot hoàn toàn tĩnh)
- Gần như toàn bộ là **eye-level, chính diện**. Không có góc thấp/cao đáng kể,
  không có góc nghiêng.
- Hệ cỡ cảnh dùng đúng 4 nấc, lặp lại theo chu kỳ:
  **Full shot (toàn thân) → Medium (nửa người) → Close-up (mặt) → Extreme CU (chỉ mắt/mặt nạ)**.
  Nhịp đổi cỡ cảnh chính là thứ thay thế cho chuyển động camera.
- Chuyển động camera chỉ xuất hiện ở ~26 shot: chủ yếu là **push-in/pull-out chậm
  3–6 %** để nhấn một câu thoại, và vài cú **pan ngang** (shot ở 40,6 s pan tới 62 px
  trên 192 px chiều rộng ≈ **1/3 khung hình**) khi quét qua cả nhóm Avengers.
- Hiệu ứng: cảm giác như một **vở kịch sân khấu / webcomic động**. Hài hước đến từ
  nội dung và biểu cảm, camera cố tình không giành sự chú ý.

### 8.2 Video B – camera không bao giờ đứng yên (chỉ 15 % shot tĩnh)
Số liệu đo:
- **50 % shot có pan/track** (dịch ngang hoặc dọc), trung vị dịch chuyển ~3 px/192 px
  → **chuyển động rất chậm, gần như không nhận ra**, nhưng đủ để mắt luôn "có việc".
- **~35 % shot push-in, ~32 % shot pull-out** (tỉ lệ zoom đo được 3–11 % mỗi shot).
- **99 % frame có thay đổi** (chỉ 1 % frame đứng im trong mẫu 20 giây).

Nguyên tắc sử dụng:
- **Push-in chậm** cho câu thoại quan trọng, cho lúc nhân vật đưa ra quyết định,
  và luôn luôn khi cắt vào cận mặt nạ Doom.
- **Pull-out** để tiết lộ quy mô (lâu đài, vũ trụ, Battleworld) – "reveal shot".
- **Pan ngang** để dẫn mắt sang nhân vật/chi tiết mới trong cùng một bối cảnh,
  thay cho việc phải cắt.
- **Parallax**: khi camera dịch, các layer nền dịch chậm hơn foreground → ảo giác 3D
  dù toàn bộ là vector phẳng. Đây là thứ tạo ra phần lớn "giá trị sản xuất" cảm nhận được.
- Góc máy đa dạng hơn video A: có **góc thấp (low-angle)** khi Doom thể hiện quyền lực,
  **góc cao (high-angle)** khi nhân vật yếu thế, **shot từ sau lưng (over-the-shoulder)**
  nhìn ra thành phố, và **wide extreme** cho vũ trụ.

---

## 9. Những yếu tố visual khác góp phần vào lượt xem cao

1. **Nhất quán thương hiệu thị giác.** Cả hai video có thể nhận ra chỉ qua một frame.
   Video A: line đen dày + hoàng hôn cam. Video B: flat vector không outline + vignette +
   xanh-vàng Doom. Không dùng stock, không dùng B-roll → không bị loãng nhận diện.

2. **Frame đầu tiên đã là "thumbnail".** Video A mở bằng Doom chính diện, đối xứng,
   lấp đầy khung. Video B mở bằng đền thờ đối xứng + god-ray vàng. Cả hai đều có thể
   cắt ra làm thumbnail trực tiếp.

3. **Đọc được ở màn hình nhỏ.** Cả hai đều tránh chi tiết nhỏ hơn ~8 px, dùng
   tương phản màu mạnh giữa nhân vật và nền, nhân vật chiếm tỉ lệ lớn trong khung.
   Video B còn đẩy nhân vật lên 55–70 % chiều cao khung – tối ưu cho mobile.

4. **Tiết kiệm có chiến lược, đầu tư đúng chỗ.**
   Video A: 1 background cho 95 shot, nhưng đầu tư toàn lực vào thiết kế nhân vật.
   Video B: nhân vật đơn giản tối đa, nhưng đầu tư vào 60–80 bối cảnh + chuyển động camera.
   Cả hai đều dồn ngân sách vào thứ mà khán giả của họ thực sự quan tâm.

5. **Không có "dead air" thị giác.** Video A dùng cut nhanh theo thoại;
   Video B dùng chuyển động liên tục. Không video nào để khung hình đứng im
   quá lâu mà không có lý do.

6. **Color-scripting theo chương (Video B)** là vũ khí giữ chân người xem ở định dạng dài:
   mỗi 2–4 phút khán giả lại được "thưởng" một bảng màu hoàn toàn mới.

7. **Hài hình ảnh tự giải thích (Video A)**: tấm thẻ Smash-or-Pass, màn hình điện thoại
   bán khiên Captain America – đây là loại nội dung được chụp màn hình và chia sẻ,
   kéo traffic ngược lại video.

8. **Watermark nhỏ, cố định, không xâm lấn (Video A)** – bảo vệ bản quyền khi bị
   re-upload mà không làm hỏng bố cục.

---

## 10. Đề xuất pipeline nếu muốn tái tạo

### Nếu chọn hướng Video B (khuyến nghị – khả thi nhất với Claude hỗ trợ)
1. **Claude**: viết script + shot list có timecode, mỗi shot 1,5–2,5 s, mục tiêu
   25–30 cut/phút.
2. **Claude**: sinh **thư viện SVG** – template nhân vật, bộ mắt/mí, thư viện props
   và module bối cảnh (cột, cửa sổ, đuốc, bàn, cây, toà nhà).
3. **Claude**: sinh **palette hệ thống** theo chương, kèm mã hex và quy tắc phân bổ.
4. **Illustrator/Figma**: tinh chỉnh SVG, tách layer theo chiều sâu.
5. **After Effects**: rig nhân vật bằng RubberHose 3; dựng mỗi bối cảnh thành
   comp có camera 3D + layer ở các độ sâu Z khác nhau.
6. **Claude**: viết **AE expression / script JSX** để gán tự động chuyển động camera
   (push-in 4 %, pan 3 %) cho hàng trăm shot – tiết kiệm phần lớn thời gian.
7. **Hậu kỳ**: thêm vignette 25 %, particle dust, glow trên mọi nguồn sáng.
8. **Claude**: viết script ffmpeg để ráp, chuẩn hoá và render hàng loạt.

### Nếu chọn hướng Video A
Bắt buộc có hoạ sĩ vẽ tay. Claude hỗ trợ ở: kịch bản, shot list, thiết kế nhịp
punchline (cắt reaction 0,8–1,6 s), bảng màu, và tự động hoá dựng/render.
Phần art và rig không thể tạo trực tiếp bằng Claude.
