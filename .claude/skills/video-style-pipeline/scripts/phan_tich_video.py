# -*- coding: utf-8 -*-
"""
Đo ngôn ngữ hình ảnh của một video tham chiếu — bằng số, không bằng cảm tính.

    python phan_tich_video.py "video.mp4" --out ketqua/

Sinh ra:
    ketqua/bao-cao.md        báo cáo số liệu
    ketqua/cuts.txt          mốc thời gian từng cut
    ketqua/sheets/*.png      contact sheet để đọc bằng mắt
    ketqua/full/*.png        frame full-res tại các mốc đáng chú ý

Cần: pip install imageio-ffmpeg pillow numpy
(imageio-ffmpeg mang sẵn bản ffmpeg nên không phải cài ffmpeg riêng.)

Vì sao cần script này: xem video rồi đoán "cắt nhanh", "màu ấm", "camera động"
cho ra kết luận không ai kiểm chứng được và không dịch được thành quyết định
sản xuất. Các con số dưới đây thì dịch được: nhịp cut trung vị quyết định bạn
cần bao nhiêu shot cho 20 phút, tỉ lệ shot tĩnh quyết định có cần rig camera
hay không, tỉ lệ frame đứng im quyết định animation theo lối limited hay full.
"""

import argparse
import collections
import glob
import json
import os
import re
import statistics
import subprocess
import sys

import numpy as np
from PIL import Image


# ---------------------------------------------------------------- hạ tầng

def ffmpeg_exe():
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError:
        return "ffmpeg"


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True,
                          errors="replace").stderr


def probe(ff, path):
    """Lấy thời lượng, fps, độ phân giải. ffmpeg không có ffprobe vẫn đọc được."""
    err = run([ff, "-hide_banner", "-i", path])
    dur = re.search(r"Duration:\s*(\d+):(\d+):([\d.]+)", err)
    seconds = None
    if dur:
        h, m, s = dur.groups()
        seconds = int(h) * 3600 + int(m) * 60 + float(s)
    size = re.search(r"(\d{2,5})x(\d{2,5})", err)
    fps = re.search(r"([\d.]+)\s*fps", err)
    return {
        "duration": seconds,
        "width": int(size.group(1)) if size else None,
        "height": int(size.group(2)) if size else None,
        "fps": float(fps.group(1)) if fps else None,
    }


# ---------------------------------------------------------------- phép đo

def detect_cuts(ff, path, threshold=0.25):
    """
    Dò cut bằng bộ lọc scene của ffmpeg.
    0.25 là ngưỡng hợp lý cho animation: thấp hơn thì một cú pan mạnh cũng bị
    tính là cut, cao hơn thì bỏ sót cut giữa hai shot cùng bối cảnh.
    """
    err = run([ff, "-hide_banner", "-i", path,
               "-vf", "select='gt(scene,%s)',showinfo" % threshold,
               "-fps_mode", "vfr", "-f", "null", "-"])
    return [float(x) for x in re.findall(r"pts_time:([\d.]+)", err)]


def extract(ff, path, out_dir, fps, width, extra=""):
    os.makedirs(out_dir, exist_ok=True)
    vf = "fps=%s,scale=%d:-1" % (fps, width)
    if extra:
        vf += "," + extra
    run([ff, "-hide_banner", "-loglevel", "error", "-i", path,
         "-vf", vf, os.path.join(out_dir, "%05d.png"), "-y"])
    return sorted(glob.glob(os.path.join(out_dir, "*.png")))


def shot_stats(cuts, duration):
    marks = [0.0] + cuts + [duration]
    lengths = np.diff(marks)
    bins = [0, 1, 1.5, 2, 3, 4, 6, 10, 10 ** 6]
    hist = np.histogram(lengths, bins=bins)[0]
    per_min = collections.Counter(int(t // 60) for t in cuts)
    return {
        "so_shot": len(lengths),
        "trung_binh": float(lengths.mean()),
        "trung_vi": float(np.median(lengths)),
        "p25": float(np.percentile(lengths, 25)),
        "p75": float(np.percentile(lengths, 75)),
        "p90": float(np.percentile(lengths, 90)),
        "dai_nhat": float(lengths.max()),
        "histogram": [(bins[i], bins[i + 1], int(hist[i]),
                       round(100 * hist[i] / len(lengths))) for i in range(len(hist))],
        "cut_moi_phut": [per_min.get(i, 0) for i in range(int(duration // 60) + 1)],
    }


def phase_corr(a, b):
    """Dịch chuyển (dx, dy) giữa hai frame, tính bằng tương quan pha."""
    A, B = np.fft.fft2(a), np.fft.fft2(b)
    R = A * np.conj(B)
    R /= np.abs(R) + 1e-8
    r = np.fft.ifft2(R).real
    dy, dx = np.unravel_index(np.argmax(r), r.shape)
    H, W = a.shape
    if dy > H // 2:
        dy -= H
    if dx > W // 2:
        dx -= W
    return dx, dy


def best_scale(a, b, scales=(0.90, 0.94, 0.97, 1.0, 1.03, 1.06, 1.11)):
    """
    Tỉ lệ phóng to cần áp lên b để khớp a.
    s > 1 nghĩa là nội dung của a lớn hơn b -> trong shot camera đã lùi ra.
    s < 1 nghĩa là camera đã đẩy vào.
    """
    H, W = a.shape
    best = (1.0, -1.0)
    for s in scales:
        ib = Image.fromarray((b * 255).astype(np.uint8))
        ib = ib.resize((max(1, int(W * s)), max(1, int(H * s))), Image.BILINEAR)
        ab = np.asarray(ib, dtype=np.float32) / 255.0
        h, w = ab.shape
        if s >= 1:
            y0, x0 = (h - H) // 2, (w - W) // 2
            aa, cc = a, ab[y0:y0 + H, x0:x0 + W]
        else:
            y0, x0 = (H - h) // 2, (W - w) // 2
            aa, cc = a[y0:y0 + h, x0:x0 + w], ab
        aa = aa - aa.mean()
        cc = cc - cc.mean()
        denom = np.linalg.norm(aa) * np.linalg.norm(cc) + 1e-8
        v = float((aa * cc).sum() / denom)
        if v > best[1]:
            best = (s, v)
    return best[0]


def camera_moves(frames, cuts, duration, fps, min_len=0.6):
    """Phân loại chuyển động camera của từng shot."""
    marks = [0.0] + cuts + [duration]
    tinh = pan = day_vao = lui_ra = 0
    total = 0
    chi_tiet = []
    for i in range(len(marks) - 1):
        t0, t1 = marks[i], marks[i + 1]
        if t1 - t0 < min_len:
            continue
        i0, i1 = int((t0 + 0.15) * fps), int((t1 - 0.15) * fps)
        if i1 >= len(frames) or i1 <= i0:
            continue
        a = np.asarray(Image.open(frames[i0]).convert("L"), dtype=np.float32) / 255.0
        b = np.asarray(Image.open(frames[i1]).convert("L"), dtype=np.float32) / 255.0
        dx, dy = phase_corr(a, b)
        s = best_scale(a, b)
        total += 1
        co_pan = abs(dx) > 2 or abs(dy) > 2
        co_zoom = s <= 0.97 or s >= 1.03
        if co_pan:
            pan += 1
        if co_zoom:
            if s > 1:
                lui_ra += 1
            else:
                day_vao += 1
        if not co_pan and not co_zoom:
            tinh += 1
        chi_tiet.append({"t": round(t0, 2), "dai": round(t1 - t0, 2),
                         "dx": int(dx), "dy": int(dy), "scale": s})
    if total == 0:
        return {}
    pct = lambda n: round(100 * n / total)
    return {"so_shot_do": total, "tinh_pct": pct(tinh), "pan_pct": pct(pan),
            "day_vao_pct": pct(day_vao), "lui_ra_pct": pct(lui_ra),
            "chi_tiet": chi_tiet}


def tone_timeline(frames, bucket=30):
    """Độ sáng, bão hoà, tương phản theo thời gian — để thấy color-script theo chương."""
    rows = []
    for f in frames:
        a = np.asarray(Image.open(f).convert("RGB"), dtype=np.float32) / 255.0
        mx, mn = a.max(2), a.min(2)
        sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0).mean()
        lum = 0.2126 * a[:, :, 0] + 0.7152 * a[:, :, 1] + 0.0722 * a[:, :, 2]
        rows.append((float(lum.mean()), float(sat), float(lum.std())))
    arr = np.array(rows)
    chunk = lambda col: [round(float(arr[i:i + bucket, col].mean()), 2)
                         for i in range(0, len(arr), bucket)]
    return {"sang_tb": round(float(arr[:, 0].mean()), 3),
            "bao_hoa_tb": round(float(arr[:, 1].mean()), 3),
            "tuong_phan_tb": round(float(arr[:, 2].mean()), 3),
            "sang_theo_%ds" % bucket: chunk(0),
            "bao_hoa_theo_%ds" % bucket: chunk(1),
            "toi_nhat_giay": sorted(range(len(arr)), key=lambda i: arr[i, 0])[:8],
            "sang_nhat_giay": sorted(range(len(arr)), key=lambda i: -arr[i, 0])[:8]}


def vignette(frames, step=7):
    """Tỉ lệ sáng góc / sáng tâm. Dưới 0.9 là có vignette rõ rệt."""
    ctr, cor = [], []
    for f in frames[::step]:
        a = np.asarray(Image.open(f).convert("L"), dtype=np.float32)
        H, W = a.shape
        ctr.append(a[H // 3:2 * H // 3, W // 3:2 * W // 3].mean())
        k = max(4, min(H, W) // 12)
        cor.append(np.mean([a[:k, :k].mean(), a[:k, -k:].mean(),
                            a[-k:, :k].mean(), a[-k:, -k:].mean()]))
    return round(float(np.mean(cor) / max(np.mean(ctr), 1e-6)), 3)


def held_frames(ff, path, start, length, width=320):
    """
    Tỉ lệ frame đứng im tuyệt đối trong một đoạn mẫu.
    Cao (>40%) = limited animation, hold dài, rig cutout.
    Thấp (<5%) = mọi frame đều nhúc nhích, thường do camera không bao giờ dừng.
    """
    tmp = os.path.join(os.path.dirname(path), "_held_tmp")
    os.makedirs(tmp, exist_ok=True)
    for old in glob.glob(os.path.join(tmp, "*.png")):
        os.remove(old)
    run([ff, "-hide_banner", "-loglevel", "error", "-ss", str(start),
         "-t", str(length), "-i", path, "-vf", "scale=%d:-1" % width,
         os.path.join(tmp, "%04d.png"), "-y"])
    fs = sorted(glob.glob(os.path.join(tmp, "*.png")))
    if len(fs) < 3:
        return None
    g = [np.asarray(Image.open(f).convert("L"), dtype=np.float32) for f in fs]
    d = np.array([np.abs(g[i + 1] - g[i]).mean() for i in range(len(g) - 1)])
    runs, c = [], 0
    for v in d:
        if v < 0.35:
            c += 1
        elif c:
            runs.append(c)
            c = 0
    if c:
        runs.append(c)
    for f in fs:
        os.remove(f)
    os.rmdir(tmp)
    return {"so_frame": len(fs),
            "dung_im_pct": round(100 * int((d < 0.35).sum()) / len(d)),
            "vi_dong_pct": round(100 * int(((d >= 0.35) & (d < 3)).sum()) / len(d)),
            "hold_dai_nhat_frame": max(runs) if runs else 0}


def palette(frames, n=12, step=1):
    """Palette tổng bằng median-cut, gộp các màu quá gần nhau."""
    counter = collections.Counter()
    for f in frames[::step]:
        im = Image.open(f).convert("RGB").quantize(colors=16, method=Image.MEDIANCUT)
        pal = im.getpalette()
        for cnt, idx in im.getcolors():
            rgb = tuple((v // 8) * 8 for v in pal[idx * 3:idx * 3 + 3])
            counter[rgb] += cnt
    total = sum(counter.values())
    out = []
    for rgb, cnt in counter.most_common(400):
        if any(sum((rgb[i] - o[i]) ** 2 for i in range(3)) < 1200 for o, _ in out):
            continue
        out.append((rgb, round(100 * cnt / total, 1)))
        if len(out) >= n:
            break
    return [{"hex": "#%02X%02X%02X" % rgb, "pct": p} for rgb, p in out]


# ---------------------------------------------------------------- báo cáo

def write_report(path, info, cuts, shots, cam, tone, vig, held, pal, out_dir):
    L = []
    a = L.append
    a("# Đo ngôn ngữ hình ảnh — %s\n" % os.path.basename(path))
    a("| | |\n|---|---|")
    a("| Thời lượng | %.0f giây |" % info["duration"])
    a("| Độ phân giải / fps | %sx%s @ %s |" % (info["width"], info["height"], info["fps"]))
    a("| Số cut | %d → %d shot |" % (len(cuts), shots["so_shot"]))
    a("| Shot trung bình / trung vị | %.2fs / **%.2fs** |" % (shots["trung_binh"], shots["trung_vi"]))
    a("| Khoảng p25–p75 | %.2fs – %.2fs |" % (shots["p25"], shots["p75"]))
    a("| Shot dài nhất | %.1fs |" % shots["dai_nhat"])
    if cam:
        a("| Camera tĩnh hoàn toàn | **%d%%** |" % cam["tinh_pct"])
        a("| Shot có pan/track | %d%% |" % cam["pan_pct"])
        a("| Shot đẩy vào / lùi ra | %d%% / %d%% |" % (cam["day_vao_pct"], cam["lui_ra_pct"]))
    a("| Độ sáng / bão hoà / tương phản TB | %.3f / %.3f / %.3f |"
      % (tone["sang_tb"], tone["bao_hoa_tb"], tone["tuong_phan_tb"]))
    a("| Vignette (góc/tâm) | %.3f%s |" % (vig, " → có vignette rõ" if vig < 0.9 else " → không vignette"))
    if held:
        a("| Frame đứng im (mẫu) | **%d%%**, hold dài nhất %d frame |"
          % (held["dung_im_pct"], held["hold_dai_nhat_frame"]))
    a("\n## Phân bố độ dài shot\n")
    a("| Khoảng | Số shot | Tỉ lệ |\n|---|---|---|")
    for lo, hi, n, pct in shots["histogram"]:
        if n:
            label = "trên %.0fs" % lo if hi > 1000 else "%.1f – %.1fs" % (lo, hi)
            a("| %s | %d | %d%% |" % (label, n, pct))
    a("\n## Nhịp cut theo từng phút\n")
    a("`" + " ".join(str(x) for x in shots["cut_moi_phut"]) + "`\n")
    a("Dao động hẹp = nhịp đều, không có đoạn chùng. Dao động rộng = có đoạn nhấn, đoạn thở.\n")
    a("## Độ sáng theo từng 30 giây\n")
    key_s = [k for k in tone if k.startswith("sang_theo")][0]
    key_b = [k for k in tone if k.startswith("bao_hoa_theo")][0]
    a("`" + " ".join("%.2f" % x for x in tone[key_s]) + "`\n")
    a("## Bão hoà theo từng 30 giây\n")
    a("`" + " ".join("%.2f" % x for x in tone[key_b]) + "`\n")
    a("Hai dãy trên cho thấy color-script: mỗi lần nhảy bậc là một chương mới.\n")
    a("## Palette\n")
    a("| Mã | Tỉ lệ |\n|---|---|")
    for c in pal:
        a("| `%s` | %s%% |" % (c["hex"], c["pct"]))
    a("\n## File kèm theo\n")
    a("- `cuts.txt` — mốc thời gian từng cut")
    a("- `sheets/` — contact sheet, đọc bằng mắt để nắm bố cục và bảng màu")
    a("- `full/` — frame full-res tại các mốc sáng nhất và tối nhất")
    a("- `so-lieu.json` — toàn bộ số liệu thô\n")
    return "\n".join(L)


# ---------------------------------------------------------------- chạy

def main():
    ap = argparse.ArgumentParser(description="Đo ngôn ngữ hình ảnh của video tham chiếu")
    ap.add_argument("video")
    ap.add_argument("--out", default="phan-tich")
    ap.add_argument("--scene-threshold", type=float, default=0.25)
    ap.add_argument("--motion-fps", type=float, default=4.0,
                    help="fps dùng cho đo chuyển động camera; video ngắn nên tăng lên 8")
    ap.add_argument("--sheet-every", type=float, default=0.0,
                    help="giây giữa hai ô contact sheet; 0 = tự chọn theo thời lượng")
    args = ap.parse_args()

    ff = ffmpeg_exe()
    os.makedirs(args.out, exist_ok=True)
    info = probe(ff, args.video)
    if not info["duration"]:
        sys.exit("Khong doc duoc thoi luong. Kiem tra duong dan video.")
    print("Thoi luong %.0fs, %sx%s @ %s fps" %
          (info["duration"], info["width"], info["height"], info["fps"]))

    print("1/6 Do cut...")
    cuts = detect_cuts(ff, args.video, args.scene_threshold)
    open(os.path.join(args.out, "cuts.txt"), "w").write(
        "\n".join("%.3f" % c for c in cuts))
    shots = shot_stats(cuts, info["duration"])
    print("    %d cut, shot trung vi %.2fs" % (len(cuts), shots["trung_vi"]))

    print("2/6 Trich frame...")
    tmp_tone = os.path.join(args.out, "_1fps")
    tone_frames = extract(ff, args.video, tmp_tone, 1, 160)
    tmp_motion = os.path.join(args.out, "_motion")
    motion_frames = extract(ff, args.video, tmp_motion, args.motion_fps, 192)

    print("3/6 Do chuyen dong camera...")
    cam = camera_moves(motion_frames, cuts, info["duration"], args.motion_fps)
    if cam:
        print("    tinh %d%%, pan %d%%, zoom %d%%" %
              (cam["tinh_pct"], cam["pan_pct"], cam["day_vao_pct"] + cam["lui_ra_pct"]))

    print("4/6 Do mau va anh sang...")
    tone = tone_timeline(tone_frames)
    vig = vignette(tone_frames)
    pal = palette(tone_frames, step=max(1, len(tone_frames) // 200))

    print("5/6 Do frame dung im...")
    held = held_frames(ff, args.video, min(40, info["duration"] / 4), 20)

    print("6/6 Dung contact sheet va frame full-res...")
    every = args.sheet_every or max(2.0, info["duration"] / 96)
    sheets = os.path.join(args.out, "sheets")
    os.makedirs(sheets, exist_ok=True)
    run([ff, "-hide_banner", "-loglevel", "error", "-i", args.video,
         "-vf", "fps=1/%.3f,scale=320:-1,tile=6x4" % every, "-fps_mode", "vfr",
         os.path.join(sheets, "sheet_%02d.png"), "-y"])
    full = os.path.join(args.out, "full")
    os.makedirs(full, exist_ok=True)
    for sec in sorted(set(tone["toi_nhat_giay"][:4] + tone["sang_nhat_giay"][:4])):
        run([ff, "-hide_banner", "-loglevel", "error", "-ss", str(sec),
             "-i", args.video, "-frames:v", "1", "-q:v", "2",
             os.path.join(full, "t%05d.png" % sec), "-y"])

    data = {"info": info, "shots": shots, "camera": cam, "tone": tone,
            "vignette": vig, "held": held, "palette": pal,
            "sheet_every_seconds": every}
    json.dump(data, open(os.path.join(args.out, "so-lieu.json"), "w"),
              ensure_ascii=False, indent=2)
    report = write_report(args.video, info, cuts, shots, cam, tone, vig, held, pal, args.out)
    open(os.path.join(args.out, "bao-cao.md"), "w", encoding="utf-8").write(report)

    for d in (tmp_tone, tmp_motion):
        for f in glob.glob(os.path.join(d, "*.png")):
            os.remove(f)
        os.rmdir(d)

    print("\nXong. Doc %s" % os.path.join(args.out, "bao-cao.md"))


if __name__ == "__main__":
    main()
