"""Plot_GuardDiagrams - flowcharts of the compared algorithms (PROGRESS §33), one PNG each:
GA / HGA (one figure, they differ in one step), guard V1, V2, V4. Labels in Vietnamese.
Facts follow the code: metade/alg/Alg_GA.py, Alg_HGA.py, Alg_PDE.py, Alg_MetaDE_Paper.py and
metade/scenario/Scenario_GuardVariants.py.

    python3 -m metade.scenario.Plot_GuardDiagrams
Writes results/15_guard_variants/figs_algorithms/{1_GA_HGA,2_V1,3_V2,4_V4}.png and
5_V1_flowchart.png (standard flowchart symbols, 25/11/2026).
"""

import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import to_rgba
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

from ..demo.common import RESULTS
from ..demo.Demo_SlideFigures import BW

OUT = os.path.join(RESULTS, "15_guard_variants", "figs_algorithms")
plt.rcParams.update({"font.family": "serif",
                     "font.serif": ["Times New Roman", "Nimbus Roman", "DejaVu Serif"]})
INK, MUTED, LINE = "#1F2933", "#52606D", "#9AA5B1"
LH = 0.40          # line height (data units) at the body font size
GAP = 0.42         # vertical gap between stacked boxes (room for the arrow)


def _h(text):
    return LH * len(text.split("\n")) + 0.38


def box(ax, x, ytop, w, text, color, fill=0.10, size=11):
    """Rounded box with its top edge at ytop; height from the line count. First line bold if the
    box has more than one line. Returns (ytop, ybottom)."""
    h = _h(text)
    ax.add_patch(FancyBboxPatch((x - w / 2, ytop - h), w, h, boxstyle="round,pad=0,rounding_size=0.12",
                                fc=to_rgba(color, fill), ec=color, lw=1.6))
    lines = text.split("\n")
    y = ytop - 0.19 - LH / 2
    for k, line in enumerate(lines):
        ax.text(x, y - k * LH, line, ha="center", va="center", fontsize=size + (0.5 if k == 0 and len(lines) > 1 else 0),
                fontweight="bold" if k == 0 and len(lines) > 1 else "normal", color=INK)
    return ytop, ytop - h


def arrow(ax, p, q, text=None, color=LINE):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=15, lw=1.6, color=color,
                                 shrinkA=1, shrinkB=1))
    if text:
        ax.text((p[0] + q[0]) / 2 + 0.15, (p[1] + q[1]) / 2, text, fontsize=10.5, color=MUTED,
                ha="left", va="center", style="italic")


class Stack:
    """Boxes stacked top-down in one column, joined by arrows."""

    def __init__(self, ax, x, y, w, color):
        self.ax, self.x, self.y, self.w, self.c, self.prev = ax, x, y, w, color, None

    def add(self, text, fill=0.10, size=11, label=None, gap=GAP):
        if self.prev is not None:
            self.y -= gap
            arrow(self.ax, (self.x, self.prev), (self.x, self.y), label)
        top, bot = box(self.ax, self.x, self.y, self.w, text, self.c, fill, size)
        self.prev, self.y = bot, bot
        return top, bot


def band(ax, ytop, ybot, label, color):
    ax.add_patch(FancyBboxPatch((0.1, ybot), 9.8, ytop - ybot, boxstyle="round,pad=0,rounding_size=0.15",
                                fc=to_rgba(color, 0.04), ec=to_rgba(color, 0.55), lw=1.0, ls="--"))
    ax.text(0.3, ytop - 0.12, label, fontsize=12.5, fontweight="bold", color=color, va="top")


def canvas(h, title, sub):
    f, ax = plt.subplots(figsize=(9.0, 0.8 * h))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, h)
    ax.axis("off")
    ax.text(5, h - 0.1, title, ha="center", va="top", fontsize=16, fontweight="bold", color=INK)
    ax.text(5, h - 0.68, sub, ha="center", va="top", fontsize=11.5, color=MUTED)
    return f, ax


def save(f, ax, ybot, name):
    ax.set_ylim(ybot - 0.1, ax.get_ylim()[1])
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, name)
    f.savefig(p, dpi=220, facecolor="white", bbox_inches="tight", pad_inches=0.15)
    plt.close(f)
    print("wrote", p)


# ---------------------------------------------------------------------------------------
def fig_ga():
    c, ch = BW["GA"]["color"], BW["HGA"]["color"]
    f, ax = canvas(14, "GA và HGA (baseline GECCO '24 / TAES '25, cấu hình mặc định)",
                   "chạy thẳng trên kênh cần giải, không học gì trước  ·  8.500 calls mỗi kênh")
    s = Stack(ax, 4.75, 13.0, 8.3, c)
    s.add("Kênh h cần giải  ·  gene = [ x_sat | x_ap (bit 0/1) | p (công suất) ]")
    s.add("Khởi tạo quần thể 20 cá thể\nbit ngẫu nhiên 0/1, công suất ngẫu nhiên trong [0, 1]\n"
          "cá thể đầu = toàn 1 (nối mọi link, công suất tối đa)  ·  20 calls")
    loop_top = s.y - 0.35
    y0 = loop_top - 0.75
    arrow(ax, (4.75, s.y), (4.75, y0))
    t1 = "Lai ghép → 16 con\nchọn cha mẹ: tournament 3\nbit: lai 1 điểm / 2 điểm / đều\ncông suất: SBX"
    t2 = "Đột biến → 4 con\nGA: chọn cha bằng tournament 3\nHGA: cha = cá thể tốt nhất\nlật 2 % số bit; công suất: đột biến đa thức"
    _, b1 = box(ax, 2.6, y0, 4.0, t1, c)
    _, b2 = box(ax, 6.9, y0, 4.0, t2, ch, fill=0.18)
    yb = min(b1, b2) - 0.6
    arrow(ax, (2.6, b1), (3.6, yb))
    arrow(ax, (6.9, b2), (5.9, yb))
    s.prev, s.y = None, yb
    s.add("Đánh giá 20 con  ·  20 calls mỗi thế hệ")
    _, bsel = s.add("Chọn lọc (μ + λ)\ngộp 20 cá thể cũ + 20 con, giữ 20 cá thể tốt nhất\n(cá thể tốt nhất không bao giờ mất)")
    loop_bot = bsel - 0.3
    ax.add_patch(FancyBboxPatch((0.25, loop_bot), 9.65, loop_top - loop_bot, boxstyle="round,pad=0,rounding_size=0.15",
                                fc="none", ec=c, lw=1.2, ls="--"))
    ax.text(0.55, loop_top - 0.12, "lặp 424 thế hệ", fontsize=12, color=c, fontweight="bold", va="top")
    # loop back: right edge of the selection box -> up the margin -> right edge of the mutation box
    ysel = bsel + _h("x\nx\nx") / 2
    ymut = y0 - _h(t2) / 2
    xr, xm = 4.75 + 8.3 / 2, 9.3
    ax.plot([xr, xm, xm], [ysel, ysel, ymut], color=c, lw=1.6)
    arrow(ax, (xm, ymut), (6.9 + 2.0, ymut), color=c)
    ax.text(xm + 0.08, (ysel + ymut) / 2, "thế hệ\nsau", fontsize=10.5, color=MUTED, style="italic",
            va="center", ha="left")
    s.y = loop_bot - 0.05
    s.prev = bsel
    s.add("Trả về cá thể tốt nhất  ·  tổng 20 + 20 × 424 = 8.500 calls", gap=0.75)
    ax.text(4.75, s.y - 0.35, "GA và HGA chỉ khác một chỗ: cha của 4 con đột biến (ô sẫm bên phải).\n"
            "HGA luôn đột biến cá thể tốt nhất, tức là tìm kiếm cục bộ quanh nghiệm tốt nhất.",
            ha="center", va="top", fontsize=10.5, color=MUTED)
    save(f, ax, s.y - 1.3, "1_GA_HGA.png")


def _offline(ax, c, top, pool, scoring, keep):
    s = Stack(ax, 5, top - 0.65, 9.2, c)
    s.add("5 kênh nguồn h1 … h5  (seed 8000–8004, không phải kênh cần giải)")
    s.add("Bước 1. MetaDE gốc trên từng kênh nguồn (giữ nguyên bài báo)\n"
          "Evolver DE tiến hoá 12 θ = [F, CR, bl, br, dn, cs] trong 20 vòng\n"
          "mỗi θ được chấm bằng DE 60 thế hệ  ·  5 × 365.040 = 1.825.200 calls", size=10.5)
    s.add(pool, fill=0.22)
    s.add("Bước 2. Chấm điểm ở đúng độ dài dùng thật\n"
          "mỗi θ ứng viên chạy DE 300 thế hệ trên cả 5 kênh nguồn\n" + scoring + "\n"
          "xếp hạng θ trên từng kênh, lấy thứ hạng trung bình", size=10.5)
    _, bot = s.add(keep, fill=0.32)
    band(ax, top, bot - 0.25, "OFFLINE  ·  làm 1 lần cho mỗi cấu hình (M AP, K user)", c)
    return bot - 0.25


def _single(name, title, sub, pool, scoring, fname):
    c = BW[name]["color"]
    f, ax = canvas(16, title, sub)
    ob = _offline(ax, c, 14.9, pool, scoring, "Bước 3. Giữ θ #1 (thứ hạng trung bình tốt nhất)")
    on_top = ob - 0.85
    s = Stack(ax, 5, on_top - 0.65, 9.2, c)
    arrow(ax, (5, ob + 0.25), (5, s.y), "θ #1 đã chọn sẵn")
    s.add("Kênh mới h  (không đua, không thử θ nào khác)")
    s.add("DE (PDE) với θ #1, quần thể 20, 300 thế hệ\n"
          "đột biến v = x_bl + F (x_br − x_bl + Σ (x_r1 − x_r2)), lai ghép kiểu cs với CR, chọn lọc 1–1\n"
          "20 + 20 × 300 = 6.020 calls", size=10.5)
    _, bot = s.add("Trả về nghiệm tốt nhất (phân bổ link + công suất)")
    band(ax, on_top, bot - 0.25, "ONLINE  ·  mỗi kênh mới cần giải", c)
    save(f, ax, bot - 0.3, fname)


def fig_v1():
    _single("V1", "Guard V1 — chọn θ trong thư viện, không đua",
            "thay cuộc đua 30 thế hệ của guard cũ bằng phép chọn offline  ·  6.020 calls mỗi kênh",
            "Thư viện = 5 θ* (θ tốt nhất của mỗi lần Evolver)  →  5 ứng viên",
            "5 θ × 5 kênh = 25 lần chạy  ·  +150.500 calls", "2_V1.png")


def fig_v2():
    _single("V2", "Guard V2 — chọn θ trong cả quần thể Evolver",
            "như V1 nhưng nhiều ứng viên hơn  ·  6.020 calls mỗi kênh",
            "Pool = 5 θ* + 5 × 12 θ của quần thể cuối Evolver, bỏ trùng  →  khoảng 60 ứng viên",
            "khoảng 60 θ × 5 kênh = khoảng 300 lần chạy  ·  khoảng +1,8 triệu calls", "3_V2.png")


def fig_v4():
    c = BW["V4"]["color"]
    f, ax = canvas(18, "Guard V4 — 2 θ đầu, giữ θ tốt hơn ở thế hệ 150",
                   "offline như V2, online giữ thêm một θ dự phòng  ·  9.040 calls mỗi kênh")
    ob = _offline(ax, c, 16.9, "Pool = 5 θ* + 5 × 12 θ của quần thể cuối Evolver, bỏ trùng  →  khoảng 60 ứng viên",
                  "khoảng 60 θ × 5 kênh = khoảng 300 lần chạy  ·  khoảng +1,8 triệu calls",
                  "Bước 3. Giữ θ #1 và θ #2")
    on_top = ob - 0.85
    s = Stack(ax, 5, on_top - 0.65, 9.2, c)
    arrow(ax, (5, ob + 0.25), (5, s.y), "θ #1, θ #2")
    _, bk = s.add("Kênh mới h")
    y0 = bk - 0.6
    _, b1 = box(ax, 2.75, y0, 4.3, "DE với θ #1\nthế hệ 1 → 150", c)
    _, b2 = box(ax, 7.25, y0, 4.3, "DE với θ #2\nthế hệ 1 → 150", c)
    arrow(ax, (4.2, bk), (2.75, y0))
    arrow(ax, (5.8, bk), (7.25, y0))
    yc = b1 - 0.6
    arrow(ax, (2.75, b1), (4.0, yc))
    arrow(ax, (7.25, b2), (6.0, yc))
    s.prev, s.y = None, yc
    s.add("Ở thế hệ 150: so best-so-far, giữ θ tốt hơn, bỏ θ kia\n2 × 20 × 151 = 6.040 calls", fill=0.22)
    s.add("θ được giữ chạy tiếp thế hệ 151 → 300\n+ 20 × 150 = 3.000 calls")
    _, bot = s.add("Trả về nghiệm tốt nhất của cả hai nhánh  ·  tổng 9.040 calls")
    band(ax, on_top, bot - 0.25, "ONLINE  ·  mỗi kênh mới cần giải", c)
    save(f, ax, bot - 0.3, "4_V4.png")


# ---- standard flowchart of V1 (25/11/2026) ------------------------------------------------
from matplotlib.patches import Ellipse, Polygon, Rectangle  # noqa: E402


def _fc_text(ax, x, y, text, size=10.5):
    ax.text(x, y, text, ha="center", va="center", fontsize=size, color=INK, linespacing=1.3)


def fc_term(ax, x, y, text, c, w=3.6, h=0.62):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle=f"round,pad=0,rounding_size={h / 2}",
                                fc=to_rgba(c, 0.25), ec=c, lw=1.6))
    _fc_text(ax, x, y, text, 11)
    return y + h / 2, y - h / 2


def fc_io(ax, x, y, text, c, w=4.4, h=None):
    h = h or _h(text) - 0.1
    k = 0.25
    ax.add_patch(Polygon([(x - w / 2 + k, y + h / 2), (x + w / 2 + k, y + h / 2), (x + w / 2 - k, y - h / 2),
                          (x - w / 2 - k, y - h / 2)], closed=True, fc=to_rgba(c, 0.08), ec=c, lw=1.6))
    _fc_text(ax, x, y, text)
    return y + h / 2, y - h / 2


def fc_proc(ax, x, y, text, c, w=4.4, sub=False):
    h = _h(text) - 0.1
    ax.add_patch(Rectangle((x - w / 2, y - h / 2), w, h, fc=to_rgba(c, 0.10), ec=c, lw=1.6))
    if sub:                                       # predefined process: double side bars
        for dx in (0.18, w - 0.18):
            ax.plot([x - w / 2 + dx] * 2, [y - h / 2, y + h / 2], color=c, lw=1.3)
    _fc_text(ax, x, y, text)
    return y + h / 2, y - h / 2


def fc_dec(ax, x, y, text, c, w=3.2, h=1.15):
    ax.add_patch(Polygon([(x, y + h / 2), (x + w / 2, y), (x, y - h / 2), (x - w / 2, y)], closed=True,
                         fc=to_rgba(c, 0.18), ec=c, lw=1.6))
    _fc_text(ax, x, y, text, 10.5)
    return y + h / 2, y - h / 2


def _line(ax, pts, label=None, at=0, c=LINE, arrow_end=True):
    xs, ys = zip(*pts)
    ax.plot(xs[:-1] + (xs[-1],), ys, color=c, lw=1.5)
    if arrow_end:
        arrow(ax, pts[-2], pts[-1], color=c)
    if label:
        (x0, y0), (x1, y1) = pts[at], pts[at + 1]
        ax.text((x0 + x1) / 2 + 0.08, (y0 + y1) / 2 + 0.12, label, fontsize=10, color=MUTED, style="italic")


def _yes(ax, x, y, text="có"):
    ax.text(x, y + 0.14, text, fontsize=10, color=MUTED, style="italic", ha="left", va="bottom")


def _no(ax, x, y, text="không"):
    ax.text(x + 0.1, y - 0.08, text, fontsize=10, color=MUTED, style="italic", ha="left", va="top")


def fig_v1_flowchart():
    """Standard flowchart of V1. Symbols: terminator, I/O parallelogram, process, predefined
    process (double side bars), decision diamond. Facts from Alg_PDE.run_pde (async 1-1
    selection, tf >= f) and Scenario_GuardVariants (mean-rank choice, tie -> higher mean)."""
    c = BW["V1"]["color"]
    W = 13.6
    f, ax = plt.subplots(figsize=(W, 15.0))
    ax.set_xlim(0, W)
    ax.set_ylim(0, 19.4)
    ax.axis("off")
    ax.text(W / 2, 19.3, "Lưu đồ thuật toán Guard V1", ha="center", va="top", fontsize=17, fontweight="bold",
            color=INK)
    ax.text(W / 2, 18.75, "trái: offline, 1 lần cho mỗi cấu hình (M AP, K user)   ·   phải: online, mỗi kênh "
            "mới, 6.020 calls   ·   θ_V1 = θ do bước offline chọn", ha="center", va="top", fontsize=11.5,
            color=MUTED)
    G = 0.42

    # ---- offline column --------------------------------------------------------------------
    X = 3.1

    def down(b, t, x=None):
        arrow(ax, (x or X, b), (x or X, t))

    t, b = fc_term(ax, X, 17.45, "Bắt đầu", c)
    t2, b2 = fc_io(ax, X, b - G - 0.42, "Vào: 5 kênh nguồn h1 … h5\n(seed 8000–8004)", c)
    down(b, t2)
    t3, b3 = fc_proc(ax, X, b2 - G - 0.25, "s ← 1", c, w=2.0)
    down(b2, t3)
    t4, b4 = fc_proc(ax, X, b3 - G - 0.65, "MetaDE gốc trên kênh h_s\n(Evolver DE tiến hoá θ, 20 vòng,\n"
                     "executor DE 60 thế hệ, power-up)\n→ θ*_s   ·   365.040 calls", c, sub=True)
    down(b3, t4)
    t5, b5 = fc_dec(ax, X, b4 - G - 0.55, "s < 5 ?", c, w=2.2, h=1.0)
    down(b4, t5)
    ym = (t5 + b5) / 2
    fc_proc(ax, 5.75, ym, "s ← s + 1", c, w=1.3)
    _line(ax, [(X + 1.1, ym), (5.1, ym)])
    _yes(ax, X + 1.15, ym)
    _line(ax, [(5.75, ym + 0.27), (5.75, (t4 + b4) / 2), (X + 2.2, (t4 + b4) / 2)])
    t6, b6 = fc_proc(ax, X, b5 - G - 0.3, "Thư viện L = { θ*_1, …, θ*_5 }", c)
    down(b5, t6)
    _no(ax, X, b5)
    t7, b7 = fc_proc(ax, X, b6 - G - 0.85, "Với mỗi θ thuộc L và mỗi kênh h_s:\nchạy DE(θ, h_s) 300 thế hệ\n"
                     "v(θ, s) = sum-rate cuối\n25 lần chạy  ·  150.500 calls", c, sub=True)
    down(b6, t7)
    t8, b8 = fc_proc(ax, X, b7 - G - 0.45, "Trên từng kênh s: xếp hạng θ theo v(θ, s)\n"
                     "R(θ) = thứ hạng trung bình trên 5 kênh", c)
    down(b7, t8)
    t9, b9 = fc_proc(ax, X, b8 - G - 0.45, "θ_V1 = θ có R(θ) nhỏ nhất\n(hoà: lấy v trung bình lớn hơn)", c)
    down(b8, t9)
    t10, b10 = fc_io(ax, X, b9 - G - 0.42, "Ra: lưu θ_V1 = [F, CR, bl, br, dn, cs]\ncho cấu hình (M, K)", c)
    down(b9, t10)
    t11, b11 = fc_term(ax, X, b10 - G - 0.31, "Kết thúc offline", c)
    down(b10, t11)
    bot_l = b11
    y_out, x_out = (t10 + b10) / 2, X + 2.2         # right edge of the offline output box

    # ---- online column ---------------------------------------------------------------------
    X = 10.0
    t, b = fc_term(ax, X, 17.45, "Bắt đầu", c)
    t2, b2 = fc_io(ax, X, b - G - 0.42, "Vào: kênh mới h; θ_V1 đã lưu của cấu hình (M, K)\n"
                   "gene = vector trong [0, 1]^D,  D = K (M + 2)", c, w=5.4)
    down(b, t2)
    # offline -> online: θ_V1 goes up the gap between the two blocks into the online input
    lane = 6.775
    _line(ax, [(x_out, y_out), (lane, y_out), (lane, (t2 + b2) / 2), (X - 2.7, (t2 + b2) / 2)], c=c)
    ax.text(lane - 0.1, (y_out + (t2 + b2) / 2) / 2, "θ_V1 đã lưu (dùng lại cho mọi kênh mới)", rotation=90,
            fontsize=10.5, color=c, style="italic", ha="right", va="center")
    t3, b3 = fc_proc(ax, X, b2 - G - 0.45, "Khởi tạo 20 cá thể ngẫu nhiên, đánh giá f\n20 calls  ·  g ← 1", c, w=5.0)
    down(b2, t3)
    t4, b4 = fc_proc(ax, X, b3 - G - 0.25, "i ← 1", c, w=2.0)
    down(b3, t4)
    t5, b5 = fc_proc(ax, X, b4 - G - 0.85, "Đột biến: v = x_bl + F (x_br − x_bl + Σ_{j=1..dn} (x_r1 − x_r2))\n"
                     "bl, br: rand / best / pbest / current\n"
                     "Lai ghép kiểu cs (bin / exp / arith) với CR → u_i\nĐánh giá f(u_i)   ·   1 call", c, w=5.7)
    down(b4, t5)
    t6, b6 = fc_dec(ax, X, b5 - G - 0.6, "f(u_i) ≥ f(x_i) ?", c, w=3.0, h=1.0)
    down(b5, t6)
    y6 = (t6 + b6) / 2
    fc_proc(ax, 12.5, y6, "x_i ← u_i", c, w=1.3)
    _line(ax, [(X + 1.5, y6), (11.85, y6)])
    _yes(ax, X + 1.52, y6)
    t7, b7 = fc_dec(ax, X, b6 - G - 0.8, "i < 20 ?", c, w=2.2, h=1.0)
    down(b6, t7)
    _no(ax, X, b6)
    y7 = (t7 + b7) / 2
    _line(ax, [(12.5, y6 - 0.27), (12.5, y7), (X + 1.1, y7)])
    fc_proc(ax, 7.75, y7, "i ← i + 1", c, w=1.3)
    _line(ax, [(X - 1.1, y7), (8.4, y7)])
    _yes(ax, X - 1.05 - 0.45, y7)
    _line(ax, [(7.75, y7 + 0.27), (7.75, (t5 + b5) / 2), (X - 2.85, (t5 + b5) / 2)])
    t8, b8 = fc_dec(ax, X, b7 - G - 0.8, "g < 300 ?", c, w=2.4, h=1.0)
    down(b7, t8)
    _no(ax, X, b7)
    y8 = (t8 + b8) / 2
    fc_proc(ax, 12.3, y8, "g ← g + 1", c, w=1.3)
    _line(ax, [(X + 1.2, y8), (11.65, y8)])
    _yes(ax, X + 1.25, y8)
    xr = 13.32                                  # outer return lane, clear of the x_i box
    _line(ax, [(12.95, y8), (xr, y8), (xr, (t4 + b4) / 2), (X + 1.0, (t4 + b4) / 2)])
    t9, b9 = fc_io(ax, X, b8 - G - 0.75, "Ra: cá thể tốt nhất → giải mã ngưỡng\n"
                   "gán link vệ tinh / AP + công suất\n20 + 20 × 300 = 6.020 calls", c, w=5.0)
    down(b8, t9)
    _no(ax, X, b8)
    t10, b10 = fc_term(ax, X, b9 - G - 0.31, "Kết thúc", c)
    down(b9, t10)
    bot = min(bot_l, b10) - 0.35
    for x0, w, lab in ((0.15, 6.55, "OFFLINE"), (6.85, 6.6, "ONLINE")):
        ax.add_patch(FancyBboxPatch((x0, bot), w, 18.3 - bot, boxstyle="round,pad=0,rounding_size=0.15",
                                    fc=to_rgba(c, 0.03), ec=to_rgba(c, 0.5), lw=1.0, ls="--", zorder=0))
        ax.text(x0 + 0.2, 18.15, lab, fontsize=12.5, fontweight="bold", color=c, va="top")
    ax.set_ylim(bot - 0.1, 19.4)
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, "5_V1_flowchart.png")
    f.savefig(p, dpi=220, facecolor="white", bbox_inches="tight", pad_inches=0.15)
    plt.close(f)
    print("wrote", p)


def run():
    fig_v1_flowchart()
    fig_ga()
    fig_v1()
    fig_v2()
    fig_v4()


if __name__ == "__main__":
    run()
