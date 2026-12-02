# =============================================================================
#  ĐOẠN 2 — SHOT MỞ ĐẦU (chuyển động cao) — dựng scene Blender bằng script
#  Dùng cho: Blender 4.x, render engine EEVEE (Next).
#  Chạy: mở Blender > tab Scripting > Open > chạy file này (Alt+P).
#  Hoặc dòng lệnh:  blender --background --python blender_doan2_mo_dau.py -- --render
#
#  Scene này tái tạo đúng "look" của khung bc-mo-dau-lookdev.svg nhưng ở dạng 3D
#  để có thể bay camera qua thung lũng — việc mà SVG/After Effects không làm nổi.
#  Toàn bộ núi vẫn là các lớp phẳng (cardboard layers) đặt ở các độ sâu Y khác nhau,
#  nên giữ nguyên ngôn ngữ đồ hoạ 2.5D của phần còn lại trong video.
# =============================================================================

import bpy
import math
import random

random.seed(7)

FPS = 24
SHOT_SECONDS = 6
FRAME_END = FPS * SHOT_SECONDS          # 144 frame
RES_X, RES_Y = 1920, 1080               # render 1080p rồi hạ xuống 720p khi dựng

# --- Bảng màu: lấy đúng từ palette đã phân tích -------------------------------
PALETTE = {
    "sky_top":     (0.063, 0.078, 0.212, 1.0),   # #101436
    "sky_horizon": (0.965, 0.784, 0.471, 1.0),   # #F6C878
    "ridge_far":   (0.416, 0.353, 0.518, 1.0),   # #6A5A84
    "ridge_mid":   (0.290, 0.247, 0.388, 1.0),   # #4A3F63
    "crag":        (0.169, 0.141, 0.251, 1.0),   # #2B2440
    "castle":      (0.141, 0.118, 0.220, 1.0),   # #241E38
    "fg_rock":     (0.071, 0.059, 0.118, 1.0),   # #120F1E
    "window":      (1.000, 0.788, 0.388, 1.0),   # #FFC963
    "banner":      (0.180, 0.478, 0.243, 1.0),   # #2E7A3E
    "sun":         (1.000, 0.914, 0.710, 1.0),   # #FFE9B5
}


# =============================================================================
#  Tiện ích
# =============================================================================

def wipe_scene():
    """Xoá sạch scene hiện tại."""
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for block in (bpy.data.meshes, bpy.data.materials, bpy.data.curves,
                  bpy.data.cameras, bpy.data.lights):
        for item in list(block):
            if item.users == 0:
                block.remove(item)


def flat_material(name, rgba, emission=0.0):
    """Vật liệu phẳng: gần như không bóng, đúng chất flat-vector."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    nodes.clear()
    out = nodes.new("ShaderNodeOutputMaterial")
    out.location = (300, 0)

    if emission > 0.0:
        shader = nodes.new("ShaderNodeEmission")
        shader.inputs["Color"].default_value = rgba
        shader.inputs["Strength"].default_value = emission
    else:
        shader = nodes.new("ShaderNodeBsdfPrincipled")
        shader.inputs["Base Color"].default_value = rgba
        if "Roughness" in shader.inputs:
            shader.inputs["Roughness"].default_value = 1.0
        for socket in ("Specular IOR Level", "Specular"):
            if socket in shader.inputs:
                shader.inputs[socket].default_value = 0.0
    shader.location = (0, 0)
    links.new(shader.outputs[0], out.inputs["Surface"])
    return mat


def polygon_object(name, points_xz, depth_y, material, thickness=0.0):
    """
    Tạo một 'tấm bìa' đứng: đa giác nằm trong mặt phẳng XZ, đặt tại độ sâu Y.
    points_xz: list [(x, z), ...] theo chiều kim đồng hồ.
    """
    verts = [(x, depth_y, z) for (x, z) in points_xz]
    faces = [list(range(len(verts)))]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(material)

    if thickness > 0.0:
        solid = obj.modifiers.new("Solidify", "SOLIDIFY")
        solid.thickness = thickness
        solid.offset = 0.0
    return obj


def ridge_profile(x_start, x_end, peaks, base_z, peak_min, peak_max):
    """Sinh đường gờ núi răng cưa low-poly."""
    pts = [(x_start, base_z)]
    step = (x_end - x_start) / peaks
    for i in range(peaks + 1):
        x = x_start + step * i
        z = random.uniform(peak_min, peak_max) if 0 < i < peaks else base_z + 0.4
        pts.append((x, z))
    pts.append((x_end, base_z))
    return pts


def iter_fcurves(obj):
    """
    Lấy mọi F-Curve của một object.
    Blender <= 4.3 : action.fcurves
    Blender >= 4.4 : action.layers[].strips[].channelbags[].fcurves  (slotted actions)
    """
    ad = obj.animation_data
    if not ad or not ad.action:
        return []
    action = ad.action
    if hasattr(action, "fcurves"):
        return list(action.fcurves)

    curves = []
    slot = getattr(ad, "action_slot", None)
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


def box(name, loc, size, material):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.object
    obj.name = name
    obj.scale = size
    obj.data.materials.append(material)
    return obj


def cone(name, loc, radius, height, material, vertices=4):
    bpy.ops.mesh.primitive_cone_add(vertices=vertices, radius1=radius,
                                    depth=height, location=loc)
    obj = bpy.context.object
    obj.name = name
    obj.rotation_euler[2] = math.radians(45)
    obj.data.materials.append(material)
    return obj


# =============================================================================
#  1. Bầu trời (world) + sương mù thể tích để có god-ray
# =============================================================================

def build_world():
    world = bpy.data.worlds.new("TroiHoangHon")
    bpy.context.scene.world = world
    world.use_nodes = True
    nodes, links = world.node_tree.nodes, world.node_tree.links
    nodes.clear()

    out = nodes.new("ShaderNodeOutputWorld");   out.location = (640, 0)
    bg = nodes.new("ShaderNodeBackground");     bg.location = (430, 0)
    ramp = nodes.new("ShaderNodeValToRGB");     ramp.location = (190, 0)
    rng = nodes.new("ShaderNodeMapRange");      rng.location = (-30, 0)
    sep = nodes.new("ShaderNodeSeparateXYZ");   sep.location = (-230, 0)
    texco = nodes.new("ShaderNodeTexCoord");    texco.location = (-430, 0)

    # Z của vector Generated = hướng nhìn theo trục dọc: -1 (nhìn xuống) .. +1 (nhìn lên)
    rng.inputs["From Min"].default_value = -0.35
    rng.inputs["From Max"].default_value = 0.55
    rng.inputs["To Min"].default_value = 0.0
    rng.inputs["To Max"].default_value = 1.0
    if "Clamp" in [s.name for s in rng.inputs]:
        pass
    rng.clamp = True

    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = PALETTE["sky_horizon"]
    ramp.color_ramp.elements[1].position = 1.0
    ramp.color_ramp.elements[1].color = PALETTE["sky_top"]
    warm = ramp.color_ramp.elements.new(0.18)
    warm.color = (0.878, 0.541, 0.278, 1.0)      # #E08A47 dải cam sát chân trời
    dusk = ramp.color_ramp.elements.new(0.42)
    dusk.color = (0.545, 0.290, 0.322, 1.0)      # #8B4A52 dải tím-đỏ giữa

    links.new(texco.outputs["Generated"], sep.inputs["Vector"])
    links.new(sep.outputs["Z"], rng.inputs["Value"])
    links.new(rng.outputs["Result"], ramp.inputs["Fac"])
    links.new(ramp.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = 0.9
    links.new(bg.outputs["Background"], out.inputs["Surface"])
    # KHÔNG đặt volume ở world: volume vô hạn sẽ nuốt sạch bầu trời.
    # God-ray làm bằng một khối Volume riêng, xem build_fog().


def build_fog():
    """
    Khối sương mù bao quanh thung lũng -> tia nắng xuyên qua khe núi hiện thành god-ray.
    Đây là cách đúng trong EEVEE: volume hữu hạn, không phải volume của world.
    """
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 110.0, 24.0))
    fog = bpy.context.object
    fog.name = "SuongMu"
    fog.scale = (420.0, 300.0, 90.0)
    fog.display_type = "WIRE"
    fog.hide_select = True

    mat = bpy.data.materials.new("VatLieuSuong")
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    nodes.clear()
    out = nodes.new("ShaderNodeOutputMaterial"); out.location = (260, 0)
    vol = nodes.new("ShaderNodeVolumeScatter");  vol.location = (0, 0)
    vol.inputs["Color"].default_value = (1.0, 0.86, 0.68, 1.0)
    vol.inputs["Density"].default_value = 0.0009
    vol.inputs["Anisotropy"].default_value = 0.72
    links.new(vol.outputs["Volume"], out.inputs["Volume"])
    fog.data.materials.append(mat)


# =============================================================================
#  2. Các lớp núi (cardboard layers) — đúng nguyên tắc parallax của video
# =============================================================================

def lerp_rgba(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(4))


def build_ridges():
    """
    Bốn lớp núi, lớp càng gần camera càng tối — đây là atmospheric perspective,
    thứ tạo chiều sâu trên asset phẳng mà không cần thêm hình học nào.
    """
    far, near = PALETTE["ridge_far"], PALETTE["crag"]

    # (tên, độ sâu Y, số đỉnh, z nền, z thấp, z cao, bề rộng, độ tối 0=xa 1=gần)
    layers = [
        ("Ridge_Far_A",  220.0, 11, -6.0, 10.0, 34.0, 320.0, 0.00),
        ("Ridge_Far_B",  170.0,  9, -6.0,  8.0, 28.0, 260.0, 0.30),
        ("Ridge_Mid_A",  120.0,  8, -6.0,  6.0, 24.0, 200.0, 0.58),
        ("Ridge_Mid_B",   78.0,  7, -6.0,  5.0, 19.0, 150.0, 0.82),
    ]
    for name, depth, peaks, base_z, lo, hi, width, dark in layers:
        mat = flat_material("Nui_" + name, lerp_rgba(far, near, dark))
        pts = ridge_profile(-width / 2, width / 2, peaks, base_z, lo, hi)
        polygon_object(name, pts, depth, mat, thickness=1.5)

    # Hai vách đá tối kèm hai bên mỏm trung tâm: lớp gần nhất, tối nhất,
    # đóng khung lâu đài và trượt nhanh nhất khi camera tiến -> ra chiều sâu.
    # Đặt ở hai bên đường bay (camera đi từ x=-72 tới x=8) nên không bị đâm xuyên.
    mat_fg = flat_material("DaTienCanh", PALETTE["fg_rock"])
    left = [(-130, -30), (-124, 30), (-104, 20), (-88, 36), (-66, 6), (-58, -30)]
    right = [(130, -30), (124, 34), (104, 22), (88, 38), (64, 8), (56, -30)]
    polygon_object("Rock_FG_L", left, 58.0, mat_fg, thickness=5.0)
    polygon_object("Rock_FG_R", right, 58.0, mat_fg, thickness=5.0)


# =============================================================================
#  3. Mỏm đá trung tâm + lâu đài (chủ thể của shot)
# =============================================================================

def build_castle():
    mat_crag = flat_material("MomDa", PALETTE["crag"])
    mat_castle = flat_material("LauDai", PALETTE["castle"])
    mat_window = flat_material("DenCuaSo", PALETTE["window"], emission=18.0)
    mat_banner = flat_material("Co", PALETTE["banner"])

    crag = [(-26, -20), (-22, 2), (-13, 10), (0, 14), (14, 10), (23, 1), (27, -20)]
    polygon_object("Crag", crag, 46.0, mat_crag, thickness=14.0)

    Y = 42.0
    # Tường thành
    box("TuongThanh", (0.0, Y, 15.0), (36.0, 5.0, 4.0), mat_castle)
    for i in range(10):
        box(f"LoChauMai_{i}", (-16.0 + i * 3.6, Y, 17.6), (1.6, 5.4, 1.6), mat_castle)

    # Tháp: (x, z tâm, bán kính, cao)
    towers = [(-9.0, 21.0, 2.6, 16.0), (4.5, 24.0, 3.2, 22.0),
              (-1.5, 19.5, 2.1, 13.0), (-14.5, 18.0, 1.8, 10.0)]
    for i, (x, z, r, h) in enumerate(towers):
        box(f"Thap_{i}", (x, Y, z), (r * 2, r * 2, h), mat_castle)
        cone(f"MaiThap_{i}", (x, Y, z + h / 2 + 2.2), r * 1.5, 4.6, mat_castle)
        # cửa sổ sáng — điểm vàng duy nhất trên khối tối, hút mắt vào lâu đài
        for j in range(3):
            box(f"CuaSo_{i}_{j}",
                (x + random.uniform(-r * 0.5, r * 0.5), Y - r - 0.15,
                 z - h / 2 + 3.0 + j * 3.4),
                (0.7, 0.3, 1.1), mat_window)

    # Cờ trên đỉnh tháp cao nhất
    box("CotCo", (4.5, Y, 39.0), (0.3, 0.3, 6.0), mat_castle)
    box("Co", (6.2, Y, 40.6), (3.2, 0.2, 1.8), mat_banner)


# =============================================================================
#  4. Ánh sáng: mặt trời thấp sau lâu đài -> back-light + god-ray
# =============================================================================

def build_light():
    sun_data = bpy.data.lights.new("MatTroi", type="SUN")
    sun_data.energy = 9.0
    sun_data.color = (1.0, 0.80, 0.55)
    sun_data.angle = math.radians(2.5)
    sun = bpy.data.objects.new("MatTroi", sun_data)
    bpy.context.collection.objects.link(sun)
    sun.location = (6.0, 160.0, 30.0)
    # chiếu gần như nằm ngang, hắt thẳng vào camera qua khe giữa các lớp núi
    sun.rotation_euler = (math.radians(78.0), 0.0, math.radians(188.0))

    # Đĩa mặt trời nhìn thấy được (emission plane) đặt sau lâu đài
    mat_sun = flat_material("DiaMatTroi", PALETTE["sun"], emission=40.0)
    bpy.ops.mesh.primitive_circle_add(vertices=48, radius=17.0,
                                      fill_type="NGON", location=(10.0, 150.0, 40.0))
    disc = bpy.context.object
    disc.name = "DiaMatTroi"
    disc.rotation_euler[0] = math.radians(90)
    disc.data.materials.append(mat_sun)

    # Fill lạnh từ phía camera để mặt trước các khối không chết đen.
    # Dùng SUN chứ không dùng AREA: ở khoảng cách 50-200 đơn vị, area light
    # suy giảm theo bình phương khoảng cách nên gần như không tới nơi.
    fill_data = bpy.data.lights.new("Fill", type="SUN")
    fill_data.energy = 0.6
    fill_data.color = (0.46, 0.56, 0.88)
    fill_data.angle = math.radians(25.0)
    fill_data.use_shadow = False
    fill = bpy.data.objects.new("Fill", fill_data)
    bpy.context.collection.objects.link(fill)
    fill.location = (-40.0, -40.0, 40.0)
    fill.rotation_euler = (math.radians(58), 0.0, math.radians(-28))


# =============================================================================
#  5. Camera: bay tới + hạ thấp + đẩy nhẹ tiêu cự  (đây là lý do phải dùng Blender)
# =============================================================================

def build_camera():
    cam_data = bpy.data.cameras.new("Camera")
    cam_data.lens = 38.0
    cam_data.clip_end = 2000.0
    cam_data.dof.use_dof = True
    cam_data.dof.focus_distance = 44.0
    cam_data.dof.aperture_fstop = 2.8
    cam = bpy.data.objects.new("Camera", cam_data)
    bpy.context.collection.objects.link(cam)
    bpy.context.scene.camera = cam

    # Mục tiêu để camera luôn nhìn vào lâu đài
    target = bpy.data.objects.new("CamTarget", None)
    bpy.context.collection.objects.link(target)
    target.location = (0.0, 42.0, 20.0)
    track = cam.constraints.new("TRACK_TO")
    track.target = target
    track.track_axis = "TRACK_NEGATIVE_Z"
    track.up_axis = "UP_Y"

    # Keyframe: khởi đầu thấp & xa bên trái, kết thúc cao & gần, hơi lệch phải
    keys = [
        (1,         (-78.0, -152.0,  8.0), 32.0),
        (FRAME_END, (  6.0,  -62.0, 26.0), 46.0),
    ]
    for frame, loc, lens in keys:
        cam.location = loc
        cam.keyframe_insert("location", frame=frame)
        cam_data.lens = lens
        cam_data.keyframe_insert("lens", frame=frame)

    # Target cũng trôi lên một chút -> tạo cảm giác ngẩng đầu nhìn lâu đài
    target.location = (0.0, 42.0, 10.0)
    target.keyframe_insert("location", frame=1)
    target.location = (0.0, 42.0, 25.0)
    target.keyframe_insert("location", frame=FRAME_END)

    # Ease in-out cho mọi keyframe: chuyển động phải "mượt", không tuyến tính
    for obj in (cam, cam_data, target):
        for fcurve in iter_fcurves(obj):
            for kp in fcurve.keyframe_points:
                kp.interpolation = "BEZIER"
                kp.handle_left_type = "AUTO_CLAMPED"
                kp.handle_right_type = "AUTO_CLAMPED"
                try:
                    kp.easing = "EASE_IN_OUT"
                except Exception:
                    pass


# =============================================================================
#  6. Thiết lập render + hậu kỳ (glare = thay cho bloom, vignette)
# =============================================================================

def setup_render():
    scene = bpy.context.scene
    # Tên engine EEVEE đổi qua các đời Blender -> thử lần lượt
    for engine in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
        try:
            scene.render.engine = engine
            break
        except TypeError:
            continue
    print("[i] Render engine:", scene.render.engine)

    scene.render.resolution_x = RES_X
    scene.render.resolution_y = RES_Y
    scene.render.fps = FPS
    scene.frame_start = 1
    scene.frame_end = FRAME_END
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = "//render/doan2_mo_dau_"

    ev = scene.eevee
    for attr, value in (
        ("use_volumetric_shadows", True),
        ("volumetric_tile_size", "2"),
        ("volumetric_samples", 128),
        ("volumetric_end", 400.0),
        ("taa_render_samples", 64),
        ("use_bloom", True),           # chỉ có ở EEVEE Legacy
        ("bloom_intensity", 0.06),
        ("use_gtao", True),
        ("use_raytracing", True),      # chỉ có ở EEVEE Next
    ):
        if hasattr(ev, attr):
            try:
                setattr(ev, attr, value)
            except Exception:
                pass

    scene.view_settings.view_transform = "AgX" if "AgX" in [
        t.name for t in scene.view_settings.bl_rna.properties["view_transform"].enum_items
    ] else "Filmic"
    for look in ("AgX - Medium High Contrast", "Medium High Contrast", "None"):
        try:
            scene.view_settings.look = look
            break
        except TypeError:
            continue

    try:
        setup_compositor(scene)
    except Exception as exc:
        print("[!] Bo qua compositor (API doi giua cac doi Blender):", exc)


def _set_many(obj, pairs):
    """Gán hàng loạt thuộc tính, bỏ qua cái nào đời Blender này không có."""
    for attr, value in pairs:
        if hasattr(obj, attr):
            try:
                setattr(obj, attr, value)
            except Exception:
                pass


def _set_sockets(node, pairs):
    for name, value in pairs:
        if name in node.inputs:
            try:
                node.inputs[name].default_value = value
            except Exception:
                pass


def setup_compositor(scene):
    """
    Glare (quầng sáng) + Vignette 25% như đã đo ở video gốc.
    Blender <= 4.4 : scene.node_tree (Render Layers -> Composite)
    Blender >= 5.0 : scene.compositing_node_group (Group Input -> Group Output)
    """
    if hasattr(scene, "compositing_node_group"):
        tree = bpy.data.node_groups.new("HauKy", "CompositorNodeTree")
        tree.interface.new_socket("Image", in_out="INPUT", socket_type="NodeSocketColor")
        tree.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        src = tree.nodes.new("NodeGroupInput");  src.location = (-560, 0)
        dst = tree.nodes.new("NodeGroupOutput"); dst.location = (460, 0)
        scene.compositing_node_group = tree
    else:
        scene.use_nodes = True
        tree = scene.node_tree
        tree.nodes.clear()
        src = tree.nodes.new("CompositorNodeRLayers");  src.location = (-560, 0)
        dst = tree.nodes.new("CompositorNodeComposite"); dst.location = (460, 0)
    src_out, dst_in = src.outputs[0], dst.inputs[0]

    # --- Quầng sáng mềm quanh mọi nguồn sáng ---
    glare = tree.nodes.new("CompositorNodeGlare")
    glare.location = (-300, 0)
    _set_many(glare, [("glare_type", "FOG_GLOW"), ("quality", "HIGH"),
                      ("mix", -0.72), ("threshold", 0.85), ("size", 8)])
    _set_sockets(glare, [("Strength", 0.16), ("Highlights Threshold", 0.85),
                         ("Size", 0.55), ("Saturation", 1.0)])

    # --- Vignette: ellipse mask làm mờ rồi nhân vào ảnh ---
    ellipse = tree.nodes.new("CompositorNodeEllipseMask")
    ellipse.location = (-560, -300)
    _set_many(ellipse, [("width", 1.25), ("height", 1.35)])
    blur = tree.nodes.new("CompositorNodeBlur")
    blur.location = (-300, -300)
    _set_many(blur, [("size_x", 220), ("size_y", 220), ("use_relative", False)])

    mix = None
    for ident in ("CompositorNodeMixRGB", "CompositorNodeMix"):
        try:
            mix = tree.nodes.new(ident)
            break
        except Exception:
            continue
    if mix is None:
        tree.links.new(glare.outputs["Image"], dst_in)
        return
    mix.location = (180, 0)
    _set_many(mix, [("data_type", "RGBA"), ("blend_type", "MULTIPLY")])

    # Tên socket khác nhau giữa MixRGB (Fac/Image/Image) và Mix (Factor/A/B)
    fac = "Fac" if "Fac" in mix.inputs else "Factor"
    _set_sockets(mix, [(fac, 0.62)])
    a_idx, b_idx = (1, 2) if fac == "Fac" else (6, 7)
    try:
        in_a, in_b = mix.inputs[a_idx], mix.inputs[b_idx]
    except Exception:
        in_a, in_b = mix.inputs[-2], mix.inputs[-1]

    tree.links.new(src_out, glare.inputs["Image"])
    tree.links.new(ellipse.outputs["Mask"], blur.inputs["Image"])
    tree.links.new(glare.outputs["Image"], in_a)
    tree.links.new(blur.outputs[0], in_b)
    tree.links.new(mix.outputs[0], dst_in)


# =============================================================================
#  Chạy
# =============================================================================

def main():
    wipe_scene()
    build_world()
    build_fog()
    build_ridges()
    build_castle()
    build_light()
    build_camera()
    setup_render()
    print("[OK] Scene dung xong: %d frame @ %d fps (%.1fs)."
          % (FRAME_END, FPS, SHOT_SECONDS))
    print("     Render PNG sequence ra thu muc //render/ roi dung trong AE/Premiere.")


main()

import sys
if "--render" in sys.argv:
    bpy.ops.render.render(animation=True)
