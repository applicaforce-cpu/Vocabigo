"""Iki thumbnail taslagi ve YouTube baslik/aciklama/etiket/kaynakca dosyasi."""
import json
from PIL import Image, ImageDraw, ImageEnhance, ImageFont
from textlib import EP

ren = EP / "renders"; ren.mkdir(exist_ok=True)
AI = EP / "assets/ai"
font = lambda s: ImageFont.truetype("DejaVuSerif-Bold.ttf", s)

def fit(n, w, h):
    im = Image.open(AI / f"{n}.jpg").convert("RGB"); k = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2
    return ImageEnhance.Contrast(im.crop((x, y, x + w, y + h))).enhance(1.15)

def shade(im):
    g = Image.new("L", (1, 720)); g.putdata([int(max(0, y - 340) / 380 * 225) for y in range(720)])
    im.paste((8, 12, 14), (0, 0), g.resize((1280, 720)))

def word(d, xy, t, size, color, anchor="mm"):
    d.text(xy, t, font=font(size), fill=color, anchor=anchor, stroke_width=7, stroke_fill=(5, 8, 10))

a = Image.new("RGB", (1280, 720))
a.paste(fit("g33_suleymaniye", 640, 720), (0, 0)); a.paste(fit("g06_byzantine_enclave", 640, 720), (640, 0)); shade(a)
d = ImageDraw.Draw(a); d.rectangle((636, 0, 644, 720), fill=(229, 231, 235))
word(d, (320, 620), "TWO", 130, (244, 162, 97)); word(d, (960, 620), "FUTURES", 110, (45, 212, 191))
a.save(ren / "thumbnail_A.jpg", quality=92)
b = fit("g15_siege_lifted", 1280, 720); shade(b); d = ImageDraw.Draw(b)
word(d, (640, 625), "THE SIEGE LIFTS", 110, (244, 162, 97))
b.save(ren / "thumbnail_B.jpg", quality=92)

src = json.loads((EP / "02_sources.json").read_text(encoding="utf-8"))
al = json.loads((EP / "audio/full/alignment.json").read_text(encoding="utf-8"))
start = {s["id"]: s["start"] for s in al["scenes"]}
chapters = [("s01_1", "Two maps"), ("s02_1", "April 1453"), ("s03_1", "Ships over land"), ("s04_1", "The fork in history"),
            ("s05_1", "Trade and the oceans"), ("s06_1", "Scholars and books"), ("s07_1", "Moscow and the Balkans"),
            ("s08_1", "The Ottoman world"), ("s09_1", "What actually followed"), ("s10_1", "Two futures")]
refs = []
def walk(x):
    if isinstance(x, str):
        refs.extend(w.strip(".,;()[]") for w in x.split() if w.startswith("http"))
    elif isinstance(x, (list, dict)):
        for v in (x.values() if isinstance(x, dict) else x):
            walk(v)
walk(src["claims"])
refs = list(dict.fromkeys(refs))
text = ["# YouTube upload pack", "", "## Title", "What If Constantinople Never Fell?", "", "## Description",
  "What if Constantinople had survived the siege of 1453? We compare the history that happened with a carefully reasoned alternative: trade, scholarship, Moscow, the Balkans and the Ottoman world itself.",
  "", "The alternate timeline is speculation, clearly separated from the historical record.",
  "Visuals are AI-generated illustrations, not archival images or photographs.", "", "Chapters"]
text += [f"{int(start[i])//60}:{int(start[i])%60:02} {n}" for i, n in chapters]
text += ["", "Sources"] + refs
text += ["", "## Tags", "Constantinople, 1453, alternate history, Ottoman Empire, Byzantine Empire, Mehmed II, Istanbul, what if, history documentary, Renaissance, Third Rome",
         "", "## Upload checklist", "- Mark 'altered or synthetic content' as YES", "- Upload captions: ep001_final.srt", "- Upload as private first and review"]
(ren / "youtube_pack.md").write_text("\n".join(text), encoding="utf-8")
print("kaynak", len(refs))
