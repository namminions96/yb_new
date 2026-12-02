# -*- coding: utf-8 -*-
"""
Ghép PNG sequence do Blender render thành MP4, kèm vignette.

Chạy:  python ghep-video.py

Vì sao vignette làm ở đây chứ không làm trong Blender: node EllipseMask + Mix
đổi cách đánh số socket qua từng đời Blender, và khi sai thì nó không báo lỗi,
chỉ âm thầm cho ra khung phẳng một màu. Làm bằng ffmpeg thì kiểm chứng được ngay.

Cần: pip install imageio-ffmpeg   (gói này mang sẵn bản ffmpeg, không phải cài riêng)
"""

import glob
import os
import subprocess
import sys

FPS = 24
SRC_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "render")
PATTERN = "doan2_%04d.png"
OUT = os.path.join(SRC_DIR, "doan2_mo_dau.mp4")

# Vignette 25% — đúng con số đo được từ video tham chiếu (góc tối hơn tâm 25%)
VIGNETTE = "vignette=angle=PI/5:mode=backward"


def ffmpeg_exe():
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError:
        return "ffmpeg"


def main():
    frames = sorted(glob.glob(os.path.join(SRC_DIR, "doan2_*.png")))
    if not frames:
        sys.exit("Khong tim thay frame nao trong %s" % SRC_DIR)
    print("Tim thay %d frame." % len(frames))

    cmd = [
        ffmpeg_exe(), "-y",
        "-framerate", str(FPS),
        "-start_number", "1",
        "-i", os.path.join(SRC_DIR, PATTERN),
        "-vf", VIGNETTE + ",format=yuv420p",
        "-c:v", "libx264",
        "-preset", "slow",
        "-crf", "18",
        "-movflags", "+faststart",
        OUT,
    ]
    print("Dang ghep ->", OUT)
    subprocess.run(cmd, check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    size = os.path.getsize(OUT) / 1024 / 1024
    print("Xong: %s (%.2f MB, %.1f giay)" % (OUT, size, len(frames) / FPS))


if __name__ == "__main__":
    main()
