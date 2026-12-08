"""Web版（docs/）のアイコン（ホーム画面に追加したときに出る画像）を作る。

docs/icon-192.png と docs/icon-512.png を書き出す。Chrome はこの 2 つの大きさのアイコンが
マニフェスト（docs/manifest.webmanifest）にないと、ページをアプリとしてインストールさせない。

絵柄: 青の背景に白い数独の盤面。数字は puzzles/easy.txt の問題の一部で、黒=問題の数字、青=答え
（ページの表示と同じ色分け）。Android はアイコンを丸や角丸に切り抜くため（maskable）、
背景は四隅まで塗り、盤面は切り抜かれても欠けない中央の円（直径 = 一辺の 80%）の内側に収める。

使い方: python tools/make_icons.py （Pillow が必要。requirements.txt の OpenCV と一緒に入る環境で実行する）
"""

import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from sudoku_solver import parse, solve  # noqa: E402

DOCS = ROOT / "docs"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SIZES = (192, 512)
SCALE = 4  # 大きく描いてから縮小し、線と文字の縁をなめらかにする

BG = (21, 101, 192)  # style.css の --primary
BOARD = (255, 255, 255)
LINE = (26, 26, 26)  # --line
THIN = (176, 176, 176)  # --thin
GIVEN = (26, 26, 26)  # --given
FILLED = (21, 101, 192)  # --filled

# 盤面に出すマス（行, 列）。数字を全部入れると小さいアイコンでは潰れるので、問題の数字の一部と答えの一部だけにする
SHOWN_GIVENS = [(0, 0), (0, 1), (0, 4), (1, 3), (1, 5), (2, 2), (2, 7), (3, 4), (4, 0), (4, 8),
                (5, 4), (6, 1), (6, 6), (7, 3), (7, 5), (8, 4), (8, 7), (8, 8)]
SHOWN_ANSWERS = [(1, 1), (3, 7), (5, 2), (7, 7)]


def draw_icon(size):
    s = size * SCALE
    img = Image.new("RGB", (s, s), BG)
    d = ImageDraw.Draw(img)

    # 中央の円（直径 0.8s）に内接する正方形の一辺は 0.8s / √2 ≒ 0.566s。少し余裕を見て 0.54s にする
    board = round(s * 0.54 / 9) * 9
    cell = board // 9
    o = (s - board) // 2
    d.rectangle([o, o, o + board, o + board], fill=BOARD)

    grid = parse((ROOT / "puzzles" / "easy.txt").read_text(encoding="utf-8"))
    answer = solve(grid).solution
    font = ImageFont.truetype(FONT, int(cell * 0.78))
    for cells, color, values in ((SHOWN_GIVENS, GIVEN, grid), (SHOWN_ANSWERS, FILLED, answer)):
        for r, c in cells:
            digit = values[r * 9 + c]
            assert digit, f"{r + 1}行{c + 1}列に数字がない"
            cx = o + c * cell + cell / 2
            cy = o + r * cell + cell / 2
            d.text((cx, cy), str(digit), font=font, fill=color, anchor="mm")

    thin = max(1, s // 256)
    thick = max(2, s // 64)
    for i in range(1, 9):
        if i % 3:
            p = o + i * cell
            d.line([(p, o), (p, o + board)], fill=THIN, width=thin)
            d.line([(o, p), (o + board, p)], fill=THIN, width=thin)
    for i in range(0, 10, 3):
        p = o + i * cell
        d.line([(p, o - thick // 2), (p, o + board + thick // 2)], fill=LINE, width=thick)
        d.line([(o - thick // 2, p), (o + board + thick // 2, p)], fill=LINE, width=thick)

    return img.resize((size, size), Image.LANCZOS)


def main():
    for size in SIZES:
        path = DOCS / f"icon-{size}.png"
        draw_icon(size).save(path, optimize=True)
        print("作成:", path.relative_to(ROOT))


if __name__ == "__main__":
    main()
