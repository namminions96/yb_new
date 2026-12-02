# After Effects — tự động hoá chuyển động camera

Với vài trăm shot thì keyframe tay là bất khả thi. Script JSX gán chuyển động cho
toàn bộ comp được chọn trong một lần chạy.

Chạy: `File > Scripts > Run Script File...`

---

## Biên độ

Lấy từ số đo của video tham chiếu, không bịa. Biên độ điển hình ở các kênh kể
chuyện dạng dài:

| Loại | Biên độ | Dùng khi |
|---|---|---|
| Push-in | 3–9% | Câu thoại quan trọng, cận mặt nhân vật, lúc nhân vật quyết định |
| Pull-out | 3–9% | Tiết lộ quy mô — "reveal shot" |
| Pan ngang | 1,5–4% chiều rộng | Dẫn mắt sang chủ thể mới trong cùng bối cảnh, thay cho một cú cắt |
| Rise | 1,5–3% chiều cao | Shot thiết lập, ngẩng dần lên chủ thể |

Hai điều quan trọng hơn cả biên độ:

- **Luôn ease in-out.** Chuyển động tuyến tính lộ ngay là máy làm.
- **Không lặp lại cùng một kiểu hai shot liền nhau.** Người xem không nhận ra
  từng cú máy, nhưng nhận ra sự lặp.

---

## Hai chế độ

### Phẳng

Thêm một Adjustment Layer có effect **Transform** (matchName `ADBE Geometry2`),
animate `Scale` và `Position` của effect đó — không animate transform của layer,
vì effect Transform cho phép đặt anchor point riêng và không ảnh hưởng tới các
layer con.

Hợp với shot hội thoại tĩnh. Nhanh, một layer cho cả shot.

### Parallax

Animate trực tiếp từng layer với hệ số độ sâu lấy từ thứ tự lớp. Layer trên cùng
(gần camera nhất) chạy mạnh nhất, layer dưới cùng chạy yếu nhất:

```javascript
depth = (n - i) / (n - 1);            // i = chỉ số layer, 1 = trên cùng
k = nearFactor + (farFactor - nearFactor) * depth;   // 1.25 → 0.35
```

Đây là thứ tạo ảo giác 3D trên asset hoàn toàn phẳng, và là phần lớn "giá trị sản
xuất" mà người xem cảm nhận được. Chỉ chạy đúng nếu bối cảnh đã được tách lớp và
đặt tên theo thứ tự parallax.

---

## Những chỗ hay vỡ

- **Tên thuộc tính phụ thuộc ngôn ngữ giao diện AE.** Script dùng tên tiếng Anh
  (`Scale`, `Position`) sẽ không tìm thấy trên bản AE ngôn ngữ khác. Viết hàm thử
  lần lượt nhiều tên, gồm cả matchName (`ADBE Geometry2-0006`), và báo rõ khi
  không tìm được thay vì bỏ qua im lặng.
- **Luôn bọc trong `app.beginUndoGroup()` / `endUndoGroup()`.** Nếu không, người
  dùng không hoàn tác được một lần chạy đã gán lên 200 comp.
- **Bỏ qua null layer và adjustment layer** khi chạy chế độ parallax, nếu không
  một null điều khiển sẽ bị animate theo.
- **Đọc `Scale` hiện tại làm gốc**, đừng giả định nó bằng 100%. Nhiều layer đã
  được scale sẵn khi dựng bối cảnh.
- **Báo cáo cuối cùng phải nói rõ comp nào bị bỏ qua và vì sao.** Chạy trên 200
  comp mà im lặng bỏ 30 cái là không chấp nhận được.

---

## Khung script

```javascript
(function () {
    var CFG = { zoomMin: 0.03, zoomMax: 0.09, panMin: 0.015, panMax: 0.040,
                easeIn: 55, easeOut: 70, parallaxFar: 0.35, parallaxNear: 1.25 };

    function easeKeys(prop, dims) {
        var inE = [], outE = [], i;
        for (i = 0; i < dims; i++) {
            inE.push(new KeyframeEase(0, CFG.easeIn));
            outE.push(new KeyframeEase(0, CFG.easeOut));
        }
        for (i = 1; i <= prop.numKeys; i++) {
            prop.setTemporalEaseAtKey(i, inE, outE);
            prop.setInterpolationTypeAtKey(i, KeyframeInterpolationType.BEZIER,
                                              KeyframeInterpolationType.BEZIER);
        }
    }

    function getProp(group, names) {
        for (var i = 0; i < names.length; i++) {
            try { var p = group.property(names[i]); if (p) return p; } catch (e) {}
        }
        return null;
    }
    // ... chọn comp, dựng giao diện, gán keyframe, báo cáo
})();
```

Viết ExtendScript theo chuẩn ES3: không `let`, không `const`, không arrow function.
