# -*- coding: utf-8 -*-
"""
Sinh thư viện module bối cảnh + props dạng SVG <symbol>.
Chạy:  python tao-thu-vien.py
Kết quả: thu-vien-boi-canh.svg  (vừa là file thư viện, vừa tự hiển thị thành bảng tra cứu)

Cách dùng trong sản xuất:
  - Mỗi module là một <symbol> có id riêng, viewBox 0 0 100 120.
  - Dựng bối cảnh mới = ghép <use href="#id" x= y= width= height="/> vào một file SVG khác,
    rồi import vào After Effects ở chế độ Composition – Retain Layer Sizes.
  - Muốn thêm module: thêm một mục vào MODULES rồi chạy lại script.
"""

import io

W, H = 100, 120          # khung chuẩn của mọi module
COLS = 6
CELL_W, CELL_H = 190, 215
MARGIN_X, MARGIN_Y = 40, 96

# Hệ màu dùng chung — trùng với nhân vật và hai bối cảnh đã dựng
C = {
    "green":   "#378F4D", "green_d": "#1D542F", "green_l": "#5BB06C",
    "gold":    "#F7BC40", "gold_d":  "#B89436",
    "metal":   "#8B919D", "metal_l": "#C5CED3", "metal_d": "#5E6672",
    "stone":   "#6E8077", "stone_d": "#44534C",
    "wood":    "#7A5230", "wood_d":  "#4F351E", "wood_l": "#9A6D42",
    "cream":   "#F3EAD2", "night":   "#101436", "fire": "#FF7A1E",
    "fire_l":  "#FFD05A", "sky":     "#A3D1F8", "purple": "#5459AC",
    "red":     "#9C262A", "snow":    "#E6EEF5",
}

GRAD = """
    <linearGradient id="gV" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#fff" stop-opacity=".14"/>
      <stop offset=".5" stop-color="#fff" stop-opacity="0"/>
      <stop offset="1" stop-color="#000" stop-opacity=".26"/>
    </linearGradient>
    <radialGradient id="gGlow" cx=".5" cy=".5" r=".5">
      <stop offset="0" stop-color="#FFB24A" stop-opacity=".55"/>
      <stop offset="1" stop-color="#FFB24A" stop-opacity="0"/>
    </radialGradient>
"""

# --------------------------------------------------------------------------
#  MODULES: id -> (nhãn tiếng Việt, nội dung SVG trong khung 100 x 120)
# --------------------------------------------------------------------------
MODULES = {
# ---- KIẾN TRÚC ----
"cot-da": ("Cột đá", f"""
  <rect x="26" y="10" width="48" height="100" fill="{C['stone_d']}"/>
  <rect x="26" y="10" width="14" height="100" fill="{C['stone']}"/>
  <rect x="18" y="0" width="64" height="14" rx="3" fill="{C['stone']}"/>
  <rect x="18" y="104" width="64" height="16" rx="3" fill="{C['stone']}"/>
  <rect x="18" y="100" width="64" height="5" fill="{C['gold_d']}"/>
  <rect x="26" y="10" width="48" height="100" fill="url(#gV)"/>"""),

"cua-so-vom": ("Cửa sổ vòm", f"""
  <rect x="20" y="8" width="60" height="104" rx="30" fill="{C['metal_d']}"/>
  <rect x="25" y="13" width="50" height="94" rx="25" fill="{C['sky']}"/>
  <rect x="25" y="56" width="50" height="5" fill="{C['metal_d']}"/>
  <rect x="47" y="13" width="6" height="94" fill="{C['metal_d']}"/>
  <path d="M30,96 q20,-16 40,0 v11 h-40 Z" fill="#CFE6FB"/>"""),

"cua-so-kinh": ("Cửa sổ kính màu", f"""
  <rect x="20" y="8" width="60" height="104" rx="30" fill="#0C1412"/>
  <rect x="25" y="13" width="50" height="94" rx="25" fill="{C['gold']}"/>
  <path d="M50,26 l13,16 -13,16 -13,-16 Z" fill="{C['green']}"/>
  <path d="M50,66 l13,16 -13,16 -13,-16 Z" fill="{C['green']}"/>
  <rect x="25" y="58" width="50" height="4" fill="#0C1412" opacity=".8"/>"""),

"cua-go": ("Cửa gỗ vòm", f"""
  <path d="M22,112 V44 a28,28 0 0 1 56,0 v68 Z" fill="{C['wood_d']}"/>
  <path d="M26,112 V45 a24,24 0 0 1 48,0 v67 Z" fill="{C['wood']}"/>
  <rect x="48" y="20" width="4" height="92" fill="{C['wood_d']}"/>
  <circle cx="40" cy="74" r="4" fill="{C['gold_d']}"/>
  <circle cx="60" cy="74" r="4" fill="{C['gold_d']}"/>
  <rect x="26" y="52" width="48" height="5" fill="{C['gold_d']}" opacity=".7"/>"""),

"lan-can": ("Lan can", f"""
  <rect x="6" y="40" width="88" height="9" rx="3" fill="{C['stone']}"/>
  <rect x="6" y="100" width="88" height="11" rx="3" fill="{C['stone']}"/>
  <g fill="{C['stone_d']}">
    <path d="M18,49 h10 l-3,22 h-4 Z"/><path d="M18,100 h10 l-3,-22 h-4 Z"/>
    <path d="M45,49 h10 l-3,22 h-4 Z"/><path d="M45,100 h10 l-3,-22 h-4 Z"/>
    <path d="M72,49 h10 l-3,22 h-4 Z"/><path d="M72,100 h10 l-3,-22 h-4 Z"/>
  </g>
  <g fill="{C['stone']}">
    <ellipse cx="23" cy="75" rx="7" ry="5"/><ellipse cx="50" cy="75" rx="7" ry="5"/><ellipse cx="77" cy="75" rx="7" ry="5"/>
  </g>"""),

"bac-thang": ("Bậc thang", f"""
  <path d="M8,112 h84 v-14 h-72 v-14 h58 v-14 h-44 v-14 h30 v-14 h-16 v-12" fill="none"/>
  <rect x="8" y="98" width="84" height="14" fill="{C['stone_d']}"/>
  <rect x="20" y="84" width="60" height="14" fill="{C['stone']}"/>
  <rect x="30" y="70" width="40" height="14" fill="{C['stone_d']}"/>
  <rect x="38" y="56" width="24" height="14" fill="{C['stone']}"/>
  <rect x="8" y="98" width="84" height="4" fill="{C['gold_d']}" opacity=".8"/>
  <rect x="20" y="84" width="60" height="4" fill="{C['gold_d']}" opacity=".8"/>"""),

"gia-nen": ("Giá nến", f"""
  <rect x="46" y="44" width="8" height="58" rx="3" fill="{C['gold_d']}"/>
  <ellipse cx="50" cy="104" rx="22" ry="8" fill="{C['gold']}"/>
  <ellipse cx="50" cy="44" rx="17" ry="6" fill="{C['gold']}"/>
  <rect x="36" y="20" width="7" height="24" rx="3" fill="{C['cream']}"/>
  <rect x="46" y="12" width="7" height="32" rx="3" fill="{C['cream']}"/>
  <rect x="56" y="22" width="7" height="22" rx="3" fill="{C['cream']}"/>
  <circle cx="39" cy="17" r="4" fill="{C['fire_l']}"/>
  <circle cx="49" cy="9" r="4" fill="{C['fire_l']}"/>
  <circle cx="59" cy="19" r="4" fill="{C['fire_l']}"/>"""),

"duoc-tuong": ("Đuốc tường", f"""
  <circle cx="50" cy="44" r="46" fill="url(#gGlow)"/>
  <rect x="43" y="56" width="14" height="40" rx="4" fill="{C['wood_d']}"/>
  <path d="M36,56 h28 l-6,-12 h-16 Z" fill="{C['stone']}"/>
  <path d="M50,14 c10,14 14,24 14,31 a14,14 0 0 1 -28,0 c0,-9 7,-18 14,-31 Z" fill="{C['fire']}"/>
  <path d="M50,26 c6,9 8,15 8,19 a8,8 0 0 1 -16,0 c0,-5 4,-12 8,-19 Z" fill="{C['fire_l']}"/>"""),

# ---- NỘI THẤT ----
"ban-go": ("Bàn gỗ", f"""
  <rect x="8" y="42" width="84" height="12" rx="3" fill="{C['wood_l']}"/>
  <rect x="8" y="54" width="84" height="6" fill="{C['wood_d']}"/>
  <rect x="16" y="60" width="10" height="50" fill="{C['wood']}"/>
  <rect x="74" y="60" width="10" height="50" fill="{C['wood']}"/>
  <rect x="16" y="78" width="68" height="6" fill="{C['wood_d']}"/>"""),

"ghe-cao": ("Ghế lưng cao", f"""
  <path d="M30,96 V26 a20,20 0 0 1 40,0 v70 Z" fill="{C['wood_d']}"/>
  <path d="M34,92 V28 a16,16 0 0 1 32,0 v64 Z" fill="{C['red']}"/>
  <rect x="26" y="88" width="48" height="12" rx="3" fill="{C['wood']}"/>
  <rect x="30" y="100" width="8" height="14" fill="{C['wood_d']}"/>
  <rect x="62" y="100" width="8" height="14" fill="{C['wood_d']}"/>
  <path d="M50,36 l9,11 -9,11 -9,-11 Z" fill="{C['gold']}"/>"""),

"ke-sach": ("Kệ sách", f"""
  <rect x="12" y="10" width="76" height="100" rx="3" fill="{C['wood_d']}"/>
  <rect x="16" y="14" width="68" height="92" fill="{C['wood']}"/>
  <rect x="16" y="46" width="68" height="5" fill="{C['wood_d']}"/>
  <rect x="16" y="78" width="68" height="5" fill="{C['wood_d']}"/>
  <g>
    <rect x="21" y="22" width="8" height="24" fill="{C['red']}"/>
    <rect x="31" y="26" width="7" height="20" fill="{C['green']}"/>
    <rect x="40" y="20" width="9" height="26" fill="{C['gold_d']}"/>
    <rect x="21" y="56" width="7" height="22" fill="{C['purple']}"/>
    <rect x="30" y="58" width="9" height="20" fill="{C['red']}"/>
    <rect x="41" y="54" width="7" height="24" fill="{C['green']}"/>
  </g>"""),

"khung-tranh": ("Khung tranh", f"""
  <rect x="16" y="22" width="68" height="76" rx="3" fill="{C['gold_d']}"/>
  <rect x="22" y="28" width="56" height="64" fill="{C['green_d']}"/>
  <path d="M50,44 a11,11 0 0 1 11,11 v24 h-22 v-24 a11,11 0 0 1 11,-11 Z" fill="{C['green']}"/>
  <rect x="42" y="50" width="16" height="18" rx="6" fill="{C['metal']}"/>
  <rect x="16" y="22" width="68" height="76" rx="3" fill="url(#gV)"/>"""),

# ---- THIÊN NHIÊN ----
"cay-thong": ("Cây thông", f"""
  <rect x="45" y="86" width="10" height="26" fill="{C['wood_d']}"/>
  <path d="M50,8 L74,46 H26 Z" fill="{C['green_d']}"/>
  <path d="M50,32 L80,70 H20 Z" fill="{C['green']}"/>
  <path d="M50,56 L86,96 H14 Z" fill="{C['green_d']}"/>
  <path d="M50,56 L86,96 H50 Z" fill="#000" opacity=".12"/>"""),

"cay-la-tron": ("Cây lá tròn", f"""
  <rect x="45" y="72" width="10" height="40" fill="{C['wood_d']}"/>
  <circle cx="36" cy="54" r="22" fill="{C['green_d']}"/>
  <circle cx="64" cy="50" r="24" fill="{C['green']}"/>
  <circle cx="50" cy="34" r="20" fill="{C['green_l']}"/>
  <circle cx="50" cy="52" r="26" fill="url(#gV)"/>"""),

"tang-da": ("Tảng đá", f"""
  <path d="M10,112 L22,74 L44,58 L70,66 L88,96 L92,112 Z" fill="{C['stone_d']}"/>
  <path d="M22,74 L44,58 L52,88 L30,96 Z" fill="{C['stone']}"/>
  <path d="M70,66 L88,96 L62,94 Z" fill="#55655D"/>"""),

"day-nui": ("Dãy núi xa", f"""
  <path d="M0,112 L18,60 L34,82 L56,44 L74,78 L92,58 L100,112 Z" fill="#4A3F63"/>
  <path d="M18,60 L26,72 L10,72 Z" fill="{C['snow']}"/>
  <path d="M56,44 L66,60 L46,60 Z" fill="{C['snow']}"/>
  <path d="M92,58 L100,70 L84,70 Z" fill="{C['snow']}"/>
  <rect x="0" y="92" width="100" height="20" fill="#E09A62" opacity=".22"/>"""),

"dam-may": ("Đám mây", f"""
  <ellipse cx="38" cy="66" rx="26" ry="16" fill="#FFFFFF"/>
  <ellipse cx="60" cy="60" rx="22" ry="18" fill="#FFFFFF"/>
  <ellipse cx="74" cy="70" rx="18" ry="12" fill="#F2F7FC"/>
  <ellipse cx="50" cy="74" rx="34" ry="11" fill="#E4EDF6"/>"""),

"bui-tuyet": ("Nền tuyết", f"""
  <path d="M0,112 V86 q14,-10 26,-2 t26,-2 t24,4 t24,-2 v28 Z" fill="{C['snow']}"/>
  <path d="M0,112 V96 q18,-6 30,0 t28,-2 t42,2 v16 Z" fill="#CFDCE8"/>
  <g fill="#FFFFFF" opacity=".9">
    <circle cx="20" cy="40" r="2"/><circle cx="48" cy="26" r="1.6"/><circle cx="72" cy="46" r="2.2"/>
    <circle cx="34" cy="62" r="1.5"/><circle cx="86" cy="30" r="1.8"/>
  </g>"""),

# ---- PROPS & UI ----
"sach-mo": ("Sách mở", f"""
  <path d="M8,84 L50,72 L92,84 L92,98 L50,86 L8,98 Z" fill="{C['cream']}"/>
  <path d="M8,84 L50,72 V86 L8,98 Z" fill="#E2D7BA"/>
  <path d="M50,72 L92,84 V98 L50,86 Z" fill="#F7F1E0"/>
  <path d="M12,96 L50,85 L88,96 L88,104 L50,93 L12,104 Z" fill="{C['red']}"/>
  <g stroke="{C['metal_d']}" stroke-width="1.4" opacity=".55">
    <path d="M18,88 L44,80"/><path d="M18,92 L44,84"/><path d="M56,80 L82,88"/><path d="M56,84 L82,92"/>
  </g>"""),

"binh-thuoc": ("Bình thí nghiệm", f"""
  <path d="M40,24 h20 v24 l18,40 a8,8 0 0 1 -7,12 h-42 a8,8 0 0 1 -7,-12 l18,-40 Z" fill="#CFE6FB" opacity=".55"/>
  <path d="M33,74 h34 l9,18 a8,8 0 0 1 -7,8 h-38 a8,8 0 0 1 -7,-8 Z" fill="{C['green_l']}"/>
  <rect x="38" y="18" width="24" height="8" rx="3" fill="{C['metal']}"/>
  <circle cx="44" cy="86" r="3" fill="#FFFFFF" opacity=".7"/>
  <circle cx="58" cy="92" r="2" fill="#FFFFFF" opacity=".6"/>"""),

"ruong-go": ("Rương gỗ", f"""
  <path d="M14,60 a36,22 0 0 1 72,0 v4 H14 Z" fill="{C['wood']}"/>
  <rect x="14" y="64" width="72" height="42" rx="4" fill="{C['wood_d']}"/>
  <rect x="14" y="60" width="72" height="8" fill="{C['gold_d']}"/>
  <rect x="44" y="62" width="12" height="20" rx="3" fill="{C['gold']}"/>
  <circle cx="50" cy="76" r="3" fill="{C['wood_d']}"/>
  <rect x="22" y="44" width="6" height="62" fill="{C['gold_d']}" opacity=".7"/>
  <rect x="72" y="44" width="6" height="62" fill="{C['gold_d']}" opacity=".7"/>"""),

"man-hinh-ui": ("Màn hình điều khiển", f"""
  <rect x="8" y="22" width="84" height="64" rx="5" fill="{C['metal_d']}"/>
  <rect x="13" y="27" width="74" height="54" rx="3" fill="#0E2238"/>
  <rect x="18" y="33" width="26" height="18" rx="2" fill="{C['sky']}" opacity=".35"/>
  <rect x="48" y="33" width="34" height="8" rx="2" fill="{C['sky']}" opacity=".5"/>
  <rect x="48" y="45" width="24" height="6" rx="2" fill="{C['sky']}" opacity=".3"/>
  <g fill="{C['gold']}"><rect x="18" y="58" width="18" height="4" rx="2"/><rect x="40" y="58" width="26" height="4" rx="2"/></g>
  <g><circle cx="22" cy="72" r="3.5" fill="#E04B4B"/><circle cx="34" cy="72" r="3.5" fill="{C['fire_l']}"/><circle cx="46" cy="72" r="3.5" fill="{C['green_l']}"/></g>
  <rect x="24" y="86" width="52" height="8" rx="3" fill="{C['metal_d']}"/>
  <rect x="16" y="94" width="68" height="10" rx="3" fill="{C['stone_d']}"/>"""),

"qua-dia-cau": ("Quả địa cầu", f"""
  <circle cx="50" cy="56" r="38" fill="#1E5A8A"/>
  <path d="M26,38 q14,-8 24,0 t20,6 -12,14 -20,-4 -12,-16 Z" fill="{C['green']}"/>
  <path d="M40,76 q16,-6 28,2 -10,12 -24,8 Z" fill="{C['green']}"/>
  <ellipse cx="50" cy="56" rx="38" ry="38" fill="url(#gV)"/>
  <ellipse cx="38" cy="42" rx="12" ry="8" fill="#FFFFFF" opacity=".18"/>"""),

"vong-phep": ("Vòng phép thuật", f"""
  <circle cx="50" cy="60" r="40" fill="none" stroke="{C['green_l']}" stroke-width="3" opacity=".9"/>
  <circle cx="50" cy="60" r="30" fill="none" stroke="{C['green_l']}" stroke-width="2" opacity=".7"/>
  <circle cx="50" cy="60" r="20" fill="none" stroke="{C['green_l']}" stroke-width="2" opacity=".5"/>
  <path d="M50,26 L70,54 L30,54 Z" fill="none" stroke="{C['green_l']}" stroke-width="2.4" opacity=".8"/>
  <path d="M50,94 L30,66 L70,66 Z" fill="none" stroke="{C['green_l']}" stroke-width="2.4" opacity=".8"/>
  <circle cx="50" cy="60" r="7" fill="{C['green_l']}" opacity=".9"/>
  <g fill="{C['green_l']}" opacity=".8">
    <circle cx="50" cy="20" r="2.5"/><circle cx="90" cy="60" r="2.5"/><circle cx="50" cy="100" r="2.5"/><circle cx="10" cy="60" r="2.5"/>
  </g>"""),
}


def build():
    ids = list(MODULES.keys())
    rows = (len(ids) + COLS - 1) // COLS
    width = MARGIN_X * 2 + COLS * CELL_W
    height = MARGIN_Y + rows * CELL_H + 110

    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'width="{width}" height="{height}">',
        '  <title>Thư viện module bối cảnh &amp; props — Dự án DOM</title>',
        '  <style>',
        "    .lbl{font-family:'Be Vietnam Pro',Arial,sans-serif;font-size:12.5px;fill:#8FA69C}",
        "    .id{font-family:ui-monospace,Consolas,monospace;font-size:10.5px;fill:#F7BC40}",
        "    .hdr{font-family:'Oswald',Arial,sans-serif;font-size:20px;fill:#E8EFEA;letter-spacing:.08em}",
        "    .sub{font-family:'Be Vietnam Pro',Arial,sans-serif;font-size:13px;fill:#8FA69C}",
        '  </style>',
        '  <defs>' + GRAD,
    ]
    for sid, (_, body) in MODULES.items():
        out.append(f'    <symbol id="{sid}" viewBox="0 0 {W} {H}">{body}\n    </symbol>')
    out.append('  </defs>')
    out.append(f'  <rect width="{width}" height="{height}" fill="#0E1413"/>')
    out.append(f'  <text class="hdr" x="{MARGIN_X}" y="46">THƯ VIỆN MODULE BỐI CẢNH &amp; PROPS</text>')
    out.append(f'  <text class="sub" x="{MARGIN_X}" y="70">{len(ids)} module dùng lại được — ghép ra mọi bối cảnh mà không vẽ mới</text>')

    for i, sid in enumerate(ids):
        label = MODULES[sid][0]
        cx = MARGIN_X + (i % COLS) * CELL_W
        cy = MARGIN_Y + (i // COLS) * CELL_H
        out.append(
            f'  <g transform="translate({cx},{cy})">'
            f'<rect width="{CELL_W - 16}" height="150" rx="6" fill="#16211E" stroke="#2A3A33" stroke-width="1.5"/>'
            f'<use href="#{sid}" x="{(CELL_W - 16 - 100) / 2:.0f}" y="18" width="100" height="120"/>'
            f'<text class="lbl" x="4" y="172">{label}</text>'
            f'<text class="id" x="4" y="190">#{sid}</text></g>'
        )

    fy = MARGIN_Y + rows * CELL_H + 18
    out.append(f'  <text class="hdr" x="{MARGIN_X}" y="{fy}" style="font-size:16px">CÁCH GHÉP</text>')
    out.append(f'  <text class="sub" x="{MARGIN_X}" y="{fy + 26}">'
               'Dựng bối cảnh mới = một file SVG chỉ gồm các thẻ &lt;use href="#id"&gt; đặt đúng vị trí và tỉ lệ,'
               ' xếp theo thứ tự lớp parallax.</text>')
    out.append(f'  <text class="sub" x="{MARGIN_X}" y="{fy + 48}">'
               'Thêm module mới: sửa dict MODULES trong tao-thu-vien.py rồi chạy lại — thư viện tự dựng lại cả bảng tra cứu.</text>')
    out.append('</svg>')
    return "\n".join(out)


if __name__ == "__main__":
    svg = build()
    io.open("thu-vien-boi-canh.svg", "w", encoding="utf-8").write(svg)
    print("Da sinh thu-vien-boi-canh.svg voi %d module." % len(MODULES))
