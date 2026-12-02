# Blender — dựng scene bằng script, và những cái bẫy

Dùng Blender chỉ cho các shot mà SVG + After Effects không làm nổi: parallax thật
khi camera đi quãng dài, god-ray thể tích, depth of field biến thiên, phối cảnh
đổi khi camera ngẩng hoặc vòng. Phần còn lại ở lại SVG vì nhanh hơn nhiều.

Dựng scene bằng `.py` chứ không model tay: scene tái lập được, sửa một con số
rồi chạy lại, và diff được trong git.

```bash
blender --background --python dung_scene.py
```

---

## Công thức giữ chất 2.5D

Điểm mấu chốt để shot 3D không lạc khỏi phần còn lại của video: **núi và vách đá
vẫn là tấm phẳng**, chỉ đặt ở các độ sâu Y khác nhau. Camera 3D lo phần parallax,
còn hình hoạ vẫn là các mảng phẳng như trong SVG.

```python
def polygon_object(name, points_xz, depth_y, material, thickness=0.0):
    """Tấm bìa đứng: đa giác trong mặt phẳng XZ, đặt tại độ sâu Y."""
    verts = [(x, depth_y, z) for (x, z) in points_xz]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], [list(range(len(verts)))])
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(material)
    if thickness:
        solid = obj.modifiers.new("Solidify", "SOLIDIFY")
        solid.thickness = thickness
    return obj
```

Vật liệu phẳng: Principled với `Roughness = 1.0` và specular = 0, hoặc Emission
cho những thứ tự phát sáng (cửa sổ, đèn, phép thuật).

**Lớp càng gần camera càng tối.** Đây là atmospheric perspective, và là thứ tạo
chiều sâu trên hình phẳng mà không cần thêm hình học nào. Nội suy màu giữa lớp xa
nhất và lớp gần nhất theo một hệ số 0→1.

---

## Ánh sáng

- **Back-light là bạn.** Mặt trời thấp phía sau chủ thể cho silhouette đọc được
  ngay và tạo cớ cho god-ray.
- **Đèn fill phải là SUN, không phải AREA.** Ở khoảng cách 50–200 đơn vị, area
  light suy giảm theo bình phương khoảng cách nên gần như không tới nơi — scene
  sẽ chết đen mà không có lỗi nào báo ra. Sun với energy 0,5–2,0 là đủ.
- **Đĩa mặt trời nhìn thấy được** làm bằng một circle Emission đặt sau chủ thể,
  tách rời khỏi đèn sun.

### God-ray

Cần ba thứ cùng lúc: nguồn sáng mạnh phía sau, hình học che chắn một phần, và
một khối sương **hữu hạn**.

```python
bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 110, 24))
fog = bpy.context.object
fog.scale = (420, 300, 90)
# vật liệu: Volume Scatter, Density ~0.001, Anisotropy ~0.7
```

Mật độ là tham số nhạy nhất. Quá cao thì cả khung trắng bệch và mất hết tương
phản; quá thấp thì không thấy tia. Với scene cỡ vài trăm đơn vị, bắt đầu từ
**0,001** rồi dò. Luôn render thử một frame rồi nhìn, đừng đoán.

---

## Danh sách bẫy — đọc trước khi viết script

Những lỗi dưới đây đã gặp thật trên Blender 5.3. Phần lớn **không báo lỗi**, chỉ
âm thầm cho ra kết quả sai.

### 1. Volume Scatter đặt ở World sẽ nuốt sạch bầu trời

Volume của world là vô hạn. Camera nằm trong một môi trường tán xạ không giới hạn
nên nền trời bị che hoàn toàn và render ra đen. Luôn dùng khối volume hữu hạn.

### 2. Gradient bầu trời phải lấy từ trục Z của vector Generated

`TexCoord.Generated → Mapping → Gradient Texture` không cho ra gradient dọc trên
world shader. Cách đúng:

```python
TexCoord.Generated → SeparateXYZ.Z → MapRange(-0.35..0.55 → 0..1) → ColorRamp → Background
```

### 3. World strength vừa là nền vừa là ánh sáng môi trường

Đẩy strength lên cho bầu trời đẹp sẽ đồng thời rọi sáng đều mọi vật và làm bệt
hết khối. Giữ quanh 0,8–1,2 rồi bù bằng đèn sun.

### 4. `action.fcurves` không còn từ Blender 4.4

Slotted actions thay thế. Viết hàm lấy fcurve chạy được cả hai nhánh:

```python
def iter_fcurves(obj):
    ad = obj.animation_data
    if not ad or not ad.action:
        return []
    action = ad.action
    if hasattr(action, "fcurves"):          # <= 4.3
        return list(action.fcurves)
    curves, slot = [], getattr(ad, "action_slot", None)
    for layer in getattr(action, "layers", []):
        for strip in getattr(layer, "strips", []):
            bags = []
            if slot is not None and hasattr(strip, "channelbag"):
                bag = strip.channelbag(slot)
                if bag:
                    bags.append(bag)
            if not bags:
                bags = list(getattr(strip, "channelbags", []))
            for bag in bags:
                curves.extend(getattr(bag, "fcurves", []))
    return curves
```

Ease in-out: đặt `interpolation = "BEZIER"` và hai handle `AUTO_CLAMPED`. Thuộc
tính `easing` chỉ có tác dụng với các kiểu nội suy khác Bezier, nên bọc try/except.

### 5. `scene.node_tree` không còn từ Blender 5.0

Compositor thành một node group gán vào `scene.compositing_node_group`.

```python
if hasattr(scene, "compositing_node_group"):
    tree = bpy.data.node_groups.new("HauKy", "CompositorNodeTree")
    scene.compositing_node_group = tree
else:
    scene.use_nodes = True
    tree = scene.node_tree
    tree.nodes.clear()
```

Bên trong group, **nguồn ảnh vẫn là `CompositorNodeRLayers`**, không phải Group
Input. Group Input không được nối với kết quả render — nó trả về màu mặc định
0.8 xám, nên nếu dùng nhầm thì **mọi frame sẽ phẳng lì một màu** mà không có lỗi
nào. Đích thì ngược lại: `CompositorNodeComposite` không tạo được trong group,
phải dùng `NodeGroupOutput` kèm một interface socket kiểu `NodeSocketColor`.

### 6. Node Glare: property thành socket ở Blender 5.0

`glare_type`, `quality`, `threshold`, `size` không còn là thuộc tính của node.
Chúng nằm trong `node.inputs` cùng với `Image`. Gán cả hai kiểu:

```python
for attr, value in (("glare_type", "FOG_GLOW"), ("quality", "HIGH"),
                    ("threshold", 0.85), ("size", 8)):
    if hasattr(glare, attr):
        try: setattr(glare, attr, value)
        except Exception: pass

for name, value in (("Type", "FOG_GLOW"), ("Quality", "HIGH"),
                    ("Threshold", 0.9), ("Strength", 0.22), ("Size", 0.42)):
    if name in glare.inputs:
        try: glare.inputs[name].default_value = value
        except Exception: pass
```

**Cảnh báo quan trọng:** kiểu code phòng thủ `if hasattr(...)` ở trên chính là cái
đã giấu lỗi này suốt nhiều vòng thử. Khi API đổi, mọi lệnh gán bị bỏ qua lặng lẽ
và node chạy bằng giá trị mặc định. Nếu dùng mẫu này, **hãy in ra cái gì đã được
áp dụng và cái gì bị bỏ qua**, đừng để nó im lặng.

### 7. EllipseMask + Mix cho vignette: đừng làm trong Blender

Số thứ tự socket của node Mix khác nhau giữa `CompositorNodeMixRGB` (Fac / Image /
Image, index 1 và 2) và `CompositorNodeMix` (Factor / A / B, index 6 và 7). Nối
nhầm thì lại ra khung phẳng một màu. Làm vignette bằng ffmpeg lúc ghép video thì
kiểm chứng được ngay.

### 8. Tên render engine đổi qua các đời

Thử lần lượt rồi in ra cái nào trúng:

```python
for engine in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
    try:
        scene.render.engine = engine
        break
    except TypeError:
        continue
print("[i] Render engine:", scene.render.engine)
```

### 9. `image_settings.file_format = 'FFMPEG'` không còn ở Blender 5.3

Xuất PNG sequence rồi ghép bằng ffmpeg. Dù sao thì PNG sequence mới là thứ cần
đưa vào After Effects, và ghép ngoài thì thêm được vignette và grade.

---

## Kiểm chứng trước khi render cả loạt

Quy trình này ngăn được gần như mọi lần render hỏng:

1. Render **một frame** ở độ phân giải thấp, **với đúng mọi tuỳ chọn sẽ dùng khi
   render thật**. Đây là chỗ dễ sai nhất: tắt compositor lúc thử rồi bật lúc chạy
   thật nghĩa là chưa kiểm tra gì cả.
2. Đếm số màu khác nhau trong frame đó. Dưới 50 là hỏng.
3. Nhìn frame đầu và frame cuối để kiểm tra khung hình đầu cuối của cú máy —
   camera rất hay kết thúc quá sát hoặc đâm xuyên qua vật thể.
4. Khi sai, bisect: dựng lại đường xử lý tối giản rồi thêm từng node một.

```python
import numpy as np
from PIL import Image
a = np.asarray(Image.open("test.png").convert("RGB")).reshape(-1, 3)
print(len(np.unique(a, axis=0)), "màu")
```
