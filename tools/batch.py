"""重逢後，社死系統逼我追回前女友: novels/exsystem/chNNN.txt -> docs/audio/eNNN.mp3."""
import glob, json, os, re, subprocess, sys, time
from datetime import datetime, timedelta, timezone
from email.utils import format_datetime

SRC = os.path.expanduser("~/.gemini/jetski/scratch/novels/exsystem")
COVER_SRC = f"{SRC}/pics/kado_cover.jpg"
COVER_DST = "docs/img/cover.jpg"
VOLS = {
    1: "倒數三秒，求妳別走",
    2: "系統你別逼我作死",
    3: "嘴硬破防與真相大白",
    4: "原來妳全都聽得到",
    5: "番外篇",
}
CN = "零一二三四五六七八九"


def cn(n):
    if n >= 100:
        r = n % 100
        return CN[n // 100] + "百" + (
            "" if r == 0 else ("零" + CN[r] if r < 10 else (CN[1] + cn(r) if r < 20 else cn(r)))
        )
    if n < 10:
        return CN[n]
    if n < 20:
        return "十" + (CN[n % 10] if n % 10 else "")
    return CN[n // 10] + "十" + (CN[n % 10] if n % 10 else "")


def maybe_update_cover():
    if os.path.exists(COVER_SRC) and (
        not os.path.exists(COVER_DST) or os.path.getmtime(COVER_SRC) > os.path.getmtime(COVER_DST) + 5
    ):
        from PIL import Image, ImageFilter, ImageEnhance
        im = Image.open(COVER_SRC).convert("RGB")
        w, h = im.size
        fg_w = int(round(w * 3000 / h))
        fg = im.resize((fg_w, 3000), Image.Resampling.LANCZOS)
        bg_h = int(round(h * 3000 / w))
        bg = im.resize((3000, bg_h), Image.Resampling.LANCZOS)
        top = max(0, (bg_h - 3000) // 2)
        bg = bg.crop((0, top, 3000, top + 3000)).filter(ImageFilter.GaussianBlur(radius=60))
        bg = ImageEnhance.Brightness(bg).enhance(0.65)
        bg.paste(fg, ((3000 - fg_w) // 2, 0))
        bg.save(COVER_DST, "JPEG", quality=92, optimize=True)
        print("updated cover from kado_cover.jpg", flush=True)


maybe_update_cover()
eps = json.load(open("episodes.json", encoding="utf-8")) if os.path.exists("episodes.json") else []
have = {e["file"] for e in eps}
MAX_NEW = int(os.environ.get("MAX_NEW", "100"))
made = 0


def save():
    json.dump(
        sorted(eps, key=lambda e: (e["season"], e["n"])),
        open("episodes.json.tmp", "w", encoding="utf-8"),
        ensure_ascii=False,
        indent=1,
    )
    os.replace("episodes.json.tmp", "episodes.json")


base = datetime(2026, 12, 8, 12, tzinfo=timezone(timedelta(hours=8)))
now = time.time()

for txt in sorted(glob.glob(f"{SRC}/ch[0-9][0-9][0-9].txt")):
    if made >= MAX_NEW:
        break
    if now - os.path.getmtime(txt) < 60:
        continue  # skip file actively being written
    n = int(re.search(r"ch(\d+)\.txt$", txt).group(1))
    first_line = open(txt, encoding="utf-8").readline().strip()
    title = first_line if first_line.startswith("第") else f"第{cn(n)}章"
    season = (n - 1) // 20 + 1
    vol = VOLS.get(season, f"第{cn(season)}卷")
    f = f"e{n:03d}.mp3"
    mp3 = f"docs/audio/{f}"
    if os.path.exists(mp3) and os.path.getmtime(txt) > os.path.getmtime(mp3) + 60:
        os.remove(mp3)
    meta = {
        "title": f"社死系統｜{title}",
        "summary": f"《重逢後，社死系統逼我追回前女友》第{cn(season)}卷「{vol}」　{title}。",
    }
    old = next((e for e in eps if e["file"] == f), None)
    if old and old["title"] != meta["title"]:
        old.update(meta)
        if os.path.exists(mp3):
            os.remove(mp3)
    if f in have and os.path.exists(mp3):
        continue
    if not os.path.exists(mp3):
        subprocess.run(
            [
                sys.executable, "-u", "tools/tts.py", txt, mp3,
                f"重逢後，社死系統逼我追回前女友。{title.replace('　', '，')}。",
                f"{title.split('　')[0]}，完。感謝收聽。",
            ],
            check=True,
        )
        made += 1
    if f not in have:
        eps.append({
            "n": n,
            "season": season,
            "file": f,
            **meta,
            "pub": format_datetime(base + timedelta(minutes=n)),
        })
        have.add(f)
    save()
    print("done", f, flush=True)
