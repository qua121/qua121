"""見出しの絵(banner-*.svg)とバッジ(badge-*.svg)を作り直すスクリプト。

外部の画像サービスを使わずに済むよう、文字を輪郭にした SVG をリポジトリに置く。
使い方: pip install fonttools; npm pack simple-icons で取った icons フォルダを用意して
    python build.py <Zen Kaku Gothic New Regular の ttf> <同 Medium の ttf> <icons フォルダ>
"""
import re
import sys
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

OUT = Path(__file__).parent


def outline(font, text, x, y, size, track=0.0):
    """文字列を輪郭のパスにする。(パス, 右端の x) を返す。"""
    glyphs, cmap = font.getGlyphSet(), font.getBestCmap()
    k = size / font["head"].unitsPerEm
    paths = []
    for ch in text:
        name = cmap[ord(ch)]
        pen = SVGPathPen(glyphs, lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
        glyphs[name].draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
        paths.append(pen.getCommands())
        x += glyphs[name].width * k + track
    return "".join(paths), x - track


def banner(regular, medium, name, bg, ink, sub, line, accent):
    kana, x = outline(regular, "くあ", 24, 144, 84, -6)
    latin, _ = outline(regular, "qua", x + 16, 144, 28, 3)
    label1, _ = outline(medium, "robot", 494, 176, 15, 0.5)
    label2, _ = outline(medium, "translate", 684, 176, 15, 0.5)
    a, _ = outline(medium, "A", 676, 101, 34)
    hira, _ = outline(medium, "あ", 728, 101, 34)
    (OUT / f"banner-{name}.svg").write_text(f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 846 212" role="img" aria-label="くあ / qua">
<rect width="846" height="212" rx="12" fill="{bg}"/>
<rect x="40" y="38" width="28" height="4" rx="2" fill="{accent}"/>
<path fill="{ink}" d="{kana}"/>
<path fill="{sub}" d="{latin}"/>
<g fill="none" stroke="{accent}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
<rect x="464" y="52" width="100" height="78" rx="12"/>
<path d="M496 130v9h36v-9M482 150v-3a8 8 0 0 1 8-8h48a8 8 0 0 1 8 8v3z"/>
<path d="M505 104h18"/>
<path stroke-dasharray="0 8" d="M586 91h52"/>
</g>
<circle cx="494" cy="88" r="4" fill="{accent}"/><circle cx="534" cy="88" r="4" fill="{accent}"/>
<path fill="none" stroke="{line}" stroke-width="2.5" stroke-linejoin="round" d="M672 52h96a12 12 0 0 1 12 12v54a12 12 0 0 1-12 12h-62l-18 18v-18h-16a12 12 0 0 1-12-12V64a12 12 0 0 1 12-12z"/>
<path fill="{sub}" d="{a}"/><path fill="{ink}" d="{hira}"/>
<path fill="none" stroke="{accent}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" d="M706 89h15m-5-5 5 5-5 5"/>
<path fill="{accent}" d="{label1}"/><path fill="{sub}" d="{label2}"/>
</svg>
''', encoding="utf-8")


def badge(medium, icons, name, label, icon, bg):
    x = 10
    mark = ""
    if icon:
        d = re.search(r' d="([^"]+)"', (icons / f"{icon}.svg").read_text()).group(1)
        mark = f'<path fill="#fff" transform="translate(9 6) scale(.6667)" d="{d}"/>\n'
        x = 32
    text, right = outline(medium, label, x, 19, 14, 0.2)
    width = round(right + 10)
    (OUT / f"badge-{name}.svg").write_text(f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="28" viewBox="0 0 {width} 28" role="img" aria-label="{label}">
<rect x=".5" y=".5" width="{width - 1}" height="27" rx="6" fill="{bg}" stroke="#fff" stroke-opacity=".18"/>
{mark}<path fill="#fff" d="{text}"/>
</svg>
''', encoding="utf-8")


def main():
    regular, medium, icons = TTFont(sys.argv[1]), TTFont(sys.argv[2]), Path(sys.argv[3])
    banner(regular, medium, "light", "#f3f6f6", "#1f2328", "#59636e", "#a9b4b8", "#0f766e")
    banner(regular, medium, "dark", "#12181c", "#f0f6fc", "#9198a1", "#46525a", "#5cc8b5")
    link, tech = "#0f766e", "#24292f"
    for args in [
        ("x", "X", "x", link), ("discord", "Discord", "discord", link), ("kofi", "Ko-fi", "kofi", link),
        ("python", "Python", "python", tech), ("mujoco", "MuJoCo", None, tech),
        ("fastapi", "FastAPI", "fastapi", tech), ("threejs", "three.js", "threedotjs", tech),
        ("javascript", "JavaScript", "javascript", tech), ("deepl", "DeepL", "deepl", tech),
        ("google-translate", "Google 翻訳", "googletranslate", tech), ("ollama", "Ollama", "ollama", tech),
    ]:
        badge(medium, icons, *args)


if __name__ == "__main__":
    main()
