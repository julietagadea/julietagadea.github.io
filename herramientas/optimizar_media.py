"""Convierte las imágenes PNG a WebP (miniatura + grande), genera posters
de los reels y los recomprime a 720p. Uso:
    python optimizar_media.py <carpeta_origen_png_mp4> <carpeta_sitio>
"""
import sys, pathlib, subprocess
from PIL import Image
import imageio_ffmpeg

SRC = pathlib.Path(sys.argv[1])
OUT = pathlib.Path(sys.argv[2]) / "media"
(OUT / "thumb").mkdir(parents=True, exist_ok=True)
(OUT / "full").mkdir(parents=True, exist_ok=True)
(OUT / "video").mkdir(parents=True, exist_ok=True)
FF = imageio_ffmpeg.get_ffmpeg_exe()

def slug(name):
    return name.replace("ñ", "n").replace(" ", "_").lower()

sizes = {}
for f in sorted(SRC.glob("*.png")):
    s = slug(f.stem)
    im = Image.open(f).convert("RGB")
    sizes[s] = im.size
    for kind, maxw, q in (("thumb", 720, 78), ("full", 1800, 86)):
        dst = OUT / kind / f"{s}.webp"
        if dst.exists():
            continue
        c = im.copy()
        c.thumbnail((maxw, maxw * 3))
        c.save(dst, "WEBP", quality=q, method=6)

# foto para compartir en redes (Open Graph)
foto_src = SRC / "foto_perfil_linkedin.png"
if not foto_src.exists():
    foto_src = SRC / "julieta_foto.png"
foto = Image.open(foto_src).convert("RGB")
og = Image.new("RGB", (1200, 630), (26, 10, 46))
p = foto.copy(); p.thumbnail((630, 630)); og.paste(p, (1200 - 630, 0))
og.save(OUT / "og.jpg", quality=85)

for f in sorted(SRC.glob("*.mp4")):
    s = slug(f.stem)
    poster = OUT / "thumb" / f"{s}.webp"
    vid = OUT / "video" / f"{s}.mp4"
    if not poster.exists():
        tmp = OUT / "thumb" / f"{s}.png"
        subprocess.run([FF, "-y", "-loglevel", "error", "-ss", "1", "-i", str(f),
                        "-frames:v", "1", "-vf", "scale=720:-2", str(tmp)], check=True)
        Image.open(tmp).convert("RGB").save(poster, "WEBP", quality=78)
        tmp.unlink()
    if not vid.exists():
        subprocess.run([FF, "-y", "-loglevel", "error", "-i", str(f),
                        "-vf", "scale='min(720,iw)':-2", "-c:v", "libx264", "-crf", "26",
                        "-preset", "slow", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
                        "-c:a", "aac", "-b:a", "96k", str(vid)], check=True)
    sizes[s] = Image.open(poster).size

import json
(OUT / "sizes.json").write_text(json.dumps(sizes, indent=0))
print("listo", len(sizes))
