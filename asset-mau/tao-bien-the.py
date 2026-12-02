# -*- coding: utf-8 -*-
"""
Sinh biến thể nhân vật từ MỘT file gốc bằng cách thay bảng màu.
Chạy:  python tao-bien-the.py

Vào:   nv-lanh-chua.svg          (nhân vật gốc, đã tách lớp)
Ra:    nv-bien-the-<slug>.svg    (mỗi phe một file, giữ nguyên tên lớp -> rig dùng lại được)
       nv-bien-the-bang.svg      (bảng so sánh tất cả biến thể cạnh nhau)

Đây chính là cơ chế đã phân tích ở video tham chiếu: một rig duy nhất,
mỗi nhân vật mới chỉ là một bộ màu khác. Thêm phe mới = thêm một mục vào VARIANTS.
"""

import io
import re

SOURCE = "nv-lanh-chua.svg"

# Màu gốc trong file nhân vật, theo vai trò
BASE = {
    "main":    "#378F4D",   # thân áo, mũ trùm
    "mid":     "#2E7A3E",   # hoạ tiết ngực, vạt răng cưa
    "mid2":    "#2A6B3B",   # vạt áo choàng trước
    "dark":    "#1D542F",   # áo choàng sau
    "darkest": "#0E2A18",   # lòng mũ trùm
    "belt":    "#7A5230",   # thắt lưng
}

VARIANTS = {
    "tim-hoang-gia": ("Tím hoàng gia", {
        "main": "#6A4FB0", "mid": "#5A4199", "mid2": "#523A8C",
        "dark": "#3A2A66", "darkest": "#1E1538", "belt": "#5E4436",
    }),
    "do-huyet": ("Đỏ huyết", {
        "main": "#B33A33", "mid": "#9C2F2A", "mid2": "#8E2A26",
        "dark": "#651D1C", "darkest": "#330E0E", "belt": "#4F351E",
    }),
    "lam-thep": ("Lam thép", {
        "main": "#3A6FA8", "mid": "#2F5D90", "mid2": "#2A5483",
        "dark": "#1C3A5C", "darkest": "#0D1C2E", "belt": "#44535E",
    }),
    "vang-sa-mac": ("Vàng sa mạc", {
        "main": "#C79A3C", "mid": "#AE8430", "mid2": "#9F782C",
        "dark": "#6E5119", "darkest": "#33250B", "belt": "#5E4436",
    }),
}


def recolor(svg_text, mapping):
    """Thay màu theo vai trò, không đụng tới kim loại / vàng kim."""
    out = svg_text
    for role, old in BASE.items():
        new = mapping.get(role, old)
        out = out.replace(old, new).replace(old.lower(), new)
    return out


def prefix_ids(svg_text, prefix):
    """Đổi tên mọi id và mọi tham chiếu tới id, để ghép nhiều bản vào một file."""
    ids = set(re.findall(r'id="([^"]+)"', svg_text))
    out = svg_text
    for i in sorted(ids, key=len, reverse=True):
        out = out.replace('id="%s"' % i, 'id="%s%s"' % (prefix, i))
        out = out.replace('url(#%s)' % i, 'url(#%s%s)' % (prefix, i))
        out = out.replace('href="#%s"' % i, 'href="#%s%s"' % (prefix, i))
    return out


def inner(svg_text):
    """Lấy phần nội dung giữa <svg ...> và </svg>."""
    start = svg_text.index(">", svg_text.index("<svg")) + 1
    end = svg_text.rindex("</svg>")
    return svg_text[start:end]


def main():
    src = io.open(SOURCE, encoding="utf-8").read()

    entries = [("goc", "Gốc — Lãnh Chúa", src)]
    for slug, (label, mapping) in VARIANTS.items():
        variant = recolor(src, mapping)
        io.open("nv-bien-the-%s.svg" % slug, "w", encoding="utf-8").write(variant)
        entries.append((slug, label, variant))
        print("  + nv-bien-the-%s.svg" % slug)

    # ---- Bảng so sánh ----
    cell_w, cell_h = 250, 400
    pad_x, pad_y = 30, 92
    width = pad_x * 2 + cell_w * len(entries)
    height = pad_y + cell_h + 90
    scale = 0.56                      # 440x640 -> 246x358

    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d">'
        % (width, height, width, height),
        '  <title>Biến thể nhân vật — một rig, năm bộ màu</title>',
        '  <style>',
        "    .lbl{font-family:'Be Vietnam Pro',Arial,sans-serif;font-size:14px;fill:#E8EFEA}",
        "    .id{font-family:ui-monospace,Consolas,monospace;font-size:11px;fill:#F7BC40}",
        "    .hdr{font-family:'Oswald',Arial,sans-serif;font-size:20px;fill:#E8EFEA;letter-spacing:.08em}",
        "    .sub{font-family:'Be Vietnam Pro',Arial,sans-serif;font-size:13px;fill:#8FA69C}",
        '  </style>',
        '  <rect width="%d" height="%d" fill="#0E1413"/>' % (width, height),
        '  <text class="hdr" x="%d" y="44">MỘT RIG — NĂM NHÂN VẬT</text>' % pad_x,
        '  <text class="sub" x="%d" y="68">Cùng một file gốc, chỉ đổi 6 mã màu. Tên lớp giữ nguyên nên rig trong AE dùng lại được ngay.</text>' % pad_x,
    ]
    for i, (slug, label, text) in enumerate(entries):
        x = pad_x + i * cell_w
        body = prefix_ids(inner(text), "v%d_" % i)
        parts.append('  <g transform="translate(%d,%d)">' % (x, pad_y))
        parts.append('    <rect width="%d" height="%d" rx="6" fill="#16211E" stroke="#2A3A33" stroke-width="1.5"/>'
                     % (cell_w - 14, cell_h - 30))
        parts.append('    <g transform="translate(-5,6) scale(%s)">%s</g>' % (scale, body))
        parts.append('    <text class="lbl" x="2" y="%d">%s</text>' % (cell_h, label))
        parts.append('    <text class="id" x="2" y="%d">%s</text>' % (cell_h + 20, slug))
        parts.append('  </g>')
    parts.append('</svg>')

    io.open("nv-bien-the-bang.svg", "w", encoding="utf-8").write("\n".join(parts))
    print("  + nv-bien-the-bang.svg (%d bien the)" % len(entries))


if __name__ == "__main__":
    main()
