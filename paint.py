#!/usr/bin/env python3
"""Procedural broadsheet painter for Friday 4 December 2026.

Draws a dense 1024x1024 digest: masthead, day-in-numbers, UTC timeline,
three hero cards, ten small cards, a pinned world map, numbered briefs
and a date-check strip. Every illustrated scene is rendered on its own
layer and pasted into its card rectangle, so no shape can stray outside
its card. Deterministic: fixed seed, fixed palette, fixed layout.
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFont

INK = (24, 28, 38)
NAVY = (13, 34, 56)
NAVY_DEEP = (9, 24, 42)
PAPER = (247, 243, 233)
CARD = (255, 253, 247)
RED = (178, 34, 34)
RED_DARK = (140, 24, 24)
GOLD = (201, 148, 39)
TEAL = (10, 107, 107)
GREEN = (22, 122, 62)
BLUE = (31, 90, 166)
ORANGE = (214, 110, 24)
GREY = (92, 96, 104)
LINE = (205, 198, 182)

SERIF_PATHS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
    "/usr/share/fonts/truetype/noto/NotoSerif-Bold.ttf",
]
SANS_PATHS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
]
SANS_BOLD_PATHS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
]


def pick_font_path(candidates):
    chosen_path = candidates[0]
    for candidate_path in candidates:
        if os.path.exists(candidate_path):
            chosen_path = candidate_path
            break
    return chosen_path


def load_font(candidates, size_px):
    return ImageFont.truetype(pick_font_path(candidates), size_px)


def serif(size_px):
    return load_font(SERIF_PATHS, size_px)


def sans(size_px):
    return load_font(SANS_PATHS, size_px)


def sans_bold(size_px):
    return load_font(SANS_BOLD_PATHS, size_px)


def wrap_lines(draw_ctx, text_value, font_obj, max_width):
    wrapped = []
    current_line = ""
    for word_token in text_value.split():
        trial_line = word_token
        if current_line:
            trial_line = current_line + " " + word_token
        trial_width = draw_ctx.textlength(trial_line, font=font_obj)
        if trial_width <= max_width:
            current_line = trial_line
        if trial_width > max_width:
            if current_line:
                wrapped.append(current_line)
            current_line = word_token
    if current_line:
        wrapped.append(current_line)
    return wrapped


def draw_wrapped(draw_ctx, xy_pos, text_value, font_obj, fill_rgb, max_width, line_step, max_lines):
    lines_out = wrap_lines(draw_ctx, text_value, font_obj, max_width)
    shown_lines = lines_out[:max_lines]
    line_index = 0
    for line_text in shown_lines:
        draw_ctx.text((xy_pos[0], xy_pos[1] + line_index * line_step), line_text, font=font_obj, fill=fill_rgb)
        line_index += 1
    return xy_pos[1] + len(shown_lines) * line_step


def gradient_layer(width_px, height_px, top_rgb, bottom_rgb):
    layer_img = Image.new("RGB", (width_px, height_px), top_rgb)
    layer_draw = ImageDraw.Draw(layer_img)
    for row_y in range(height_px):
        blend_t = row_y / max(1, height_px - 1)
        row_rgb = tuple(int(top_rgb[ch] + (bottom_rgb[ch] - top_rgb[ch]) * blend_t) for ch in range(3))
        layer_draw.line([(0, row_y), (width_px, row_y)], fill=row_rgb)
    return layer_img


def speckle(draw_ctx, box_rect, seed_value, dot_count, dot_rgb, dot_radius):
    rng_obj = random.Random(seed_value)
    for dot_index in range(dot_count):
        dot_x = rng_obj.uniform(box_rect[0], box_rect[2])
        dot_y = rng_obj.uniform(box_rect[1], box_rect[3])
        draw_ctx.ellipse([dot_x, dot_y, dot_x + dot_radius, dot_y + dot_radius], fill=dot_rgb)


def scene_kyiv(width_px, height_px):
    img = gradient_layer(width_px, height_px, (24, 34, 62), (64, 74, 104))
    dr = ImageDraw.Draw(img)
    speckle(dr, (0, 0, width_px, height_px // 2), 41, 90, (210, 218, 235), 1.6)
    rng_obj = random.Random(7)
    building_x = 6
    while building_x < width_px - 30:
        building_w = rng_obj.randint(34, 58)
        building_h = rng_obj.randint(38, height_px - 18)
        dr.rectangle([building_x, height_px - building_h, building_x + building_w, height_px], fill=(18, 24, 40))
        for win_y in range(height_px - building_h + 7, height_px - 8, 11):
            for win_x in range(building_x + 5, building_x + building_w - 6, 11):
                if rng_obj.random() < 0.62:
                    dr.rectangle([win_x, win_y, win_x + 5, win_y + 6], fill=(246, 196, 92))
        building_x += building_w + 5
    dr.rectangle([14, 12, 74, 24], fill=(39, 112, 184))
    dr.rectangle([14, 24, 74, 36], fill=(240, 198, 64))
    dr.line([(14, 10), (14, 52)], fill=(230, 230, 230), width=3)
    candle_base = height_px - 8
    for candle_i in range(13):
        candle_x = width_px - 150 + candle_i * 11
        dr.rectangle([candle_x, candle_base - 16, candle_x + 5, candle_base], fill=(245, 240, 225))
        dr.ellipse([candle_x, candle_base - 23, candle_x + 5, candle_base - 15], fill=(250, 176, 60))
    return img


def scene_rbi_chart(width_px, height_px):
    img = gradient_layer(width_px, height_px, (252, 246, 228), (243, 231, 199))
    dr = ImageDraw.Draw(img)
    dr.polygon([(14, 30), (76, 8), (138, 30)], fill=(30, 92, 60))
    for pillar_i in range(4):
        pillar_x = 24 + pillar_i * 28
        dr.rectangle([pillar_x, 34, pillar_x + 12, 74], fill=(30, 92, 60))
    dr.rectangle([14, 74, 138, 82], fill=(30, 92, 60))
    chart_x0 = width_px - 176
    chart_y0 = 16
    chart_x1 = width_px - 16
    chart_y1 = height_px - 18
    for grid_i in range(5):
        grid_y = chart_y0 + grid_i * (chart_y1 - chart_y0) // 4
        dr.line([(chart_x0, grid_y), (chart_x1, grid_y)], fill=(214, 202, 170), width=1)
    rate_points = [(4.75, "4.75"), (5.00, "5.00"), (5.25, "5.25"), (5.50, "5.50"), (6.00, "6.00")]
    bar_slot = (chart_x1 - chart_x0) / len(rate_points)
    for bar_i, rate_pair in enumerate(rate_points):
        bar_h = (rate_pair[0] - 4.2) / 2.1 * (chart_y1 - chart_y0)
        bar_x = chart_x0 + bar_i * bar_slot + 4
        bar_rgb = (120, 160, 130)
        if bar_i == len(rate_points) - 1:
            bar_rgb = RED
        dr.rectangle([bar_x, chart_y1 - bar_h, bar_x + bar_slot - 9, chart_y1], fill=bar_rgb)
        dr.text((bar_x - 2, chart_y1 - bar_h - 13), rate_pair[1], font=sans_bold(10), fill=INK)
    dr.line([(chart_x0, chart_y1), (chart_x1, chart_y1)], fill=INK, width=2)
    dr.text((chart_x0, 2), "REPO RATE %", font=sans_bold(10), fill=RED_DARK)
    return img


def scene_hormuz(width_px, height_px):
    img = gradient_layer(width_px, height_px, (250, 190, 120), (238, 138, 84))
    dr = ImageDraw.Draw(img)
    dr.ellipse([width_px - 74, 10, width_px - 34, 50], fill=(252, 214, 120))
    dr.rectangle([0, height_px - 34, width_px, height_px], fill=(18, 62, 96))
    for wave_i in range(7):
        wave_y = height_px - 30 + wave_i * 4
        wave_pts = [(x_pt, wave_y + 3 * math.sin((x_pt + wave_i * 17) / 22.0)) for x_pt in range(0, width_px, 8)]
        dr.line(wave_pts, fill=(90, 150, 190), width=2)
    hull_y = height_px - 46
    dr.polygon([(40, hull_y), (width_px - 60, hull_y), (width_px - 92, hull_y + 22), (72, hull_y + 22)], fill=(26, 30, 40))
    dr.rectangle([70, hull_y - 20, 150, hull_y], fill=(150, 52, 40))
    dr.rectangle([156, hull_y - 20, 226, hull_y], fill=(36, 96, 84))
    dr.rectangle([232, hull_y - 16, 292, hull_y], fill=(52, 74, 120))
    dr.rectangle([width_px - 118, hull_y - 34, width_px - 88, hull_y], fill=(238, 236, 228))
    flame_x = 196
    dr.polygon([(flame_x, hull_y - 20), (flame_x + 10, hull_y - 44), (flame_x + 20, hull_y - 20)], fill=(246, 140, 36))
    dr.polygon([(flame_x + 5, hull_y - 20), (flame_x + 10, hull_y - 34), (flame_x + 15, hull_y - 20)], fill=(252, 210, 90))
    mine_cx = width_px - 52
    mine_cy = height_px - 16
    dr.ellipse([mine_cx - 9, mine_cy - 9, mine_cx + 9, mine_cy + 9], fill=(16, 18, 24))
    for spike_i in range(8):
        spike_ang = spike_i * math.pi / 4
        dr.line([(mine_cx, mine_cy), (mine_cx + 15 * math.cos(spike_ang), mine_cy + 15 * math.sin(spike_ang))], fill=(16, 18, 24), width=3)
    return img


def scene_train(width_px, height_px):
    img = gradient_layer(width_px, height_px, (252, 214, 150), (240, 170, 110))
    dr = ImageDraw.Draw(img)
    dr.ellipse([width_px - 52, 6, width_px - 20, 38], fill=(252, 226, 140))
    dr.polygon([(0, height_px - 20), (70, 14), (150, height_px - 20)], fill=(74, 110, 74))
    dr.polygon([(110, height_px - 20), (190, 20), (width_px, height_px - 20)], fill=(56, 94, 62))
    dr.rectangle([0, height_px - 20, width_px, height_px], fill=(70, 66, 58))
    train_y = height_px - 42
    dr.rounded_rectangle([14, train_y, width_px - 14, train_y + 24], radius=6, fill=(24, 84, 52))
    dr.rectangle([14, train_y + 16, width_px - 14, train_y + 20], fill=(196, 44, 44))
    for win_i in range(9):
        win_x = 24 + win_i * 20
        dr.rectangle([win_x, train_y + 5, win_x + 13, train_y + 14], fill=(250, 226, 160))
    for wheel_i in range(8):
        wheel_x = 26 + wheel_i * 24
        dr.ellipse([wheel_x, train_y + 22, wheel_x + 9, train_y + 31], fill=(20, 20, 24))
    return img


def scene_payrolls(width_px, height_px):
    img = gradient_layer(width_px, height_px, (244, 248, 252), (224, 234, 246))
    dr = ImageDraw.Draw(img)
    base_y = height_px - 16
    dr.line([(12, base_y), (width_px - 12, base_y)], fill=INK, width=2)
    month_bars = [("SEP", 3, BLUE), ("OCT", 144, BLUE), ("NOV", -6, RED), ("EXP", 90, (150, 160, 175))]
    bar_slot = (width_px - 30) / len(month_bars)
    for bar_i, bar_pair in enumerate(month_bars):
        bar_h = abs(bar_pair[1]) / 160.0 * (height_px - 34)
        bar_x = 16 + bar_i * bar_slot
        top_y = base_y - bar_h
        if bar_pair[1] < 0:
            top_y = base_y
            dr.rectangle([bar_x, base_y, bar_x + bar_slot - 14, base_y + 7], fill=bar_pair[2])
        if bar_pair[1] >= 0:
            dr.rectangle([bar_x, top_y, bar_x + bar_slot - 14, base_y], fill=bar_pair[2])
        dr.text((bar_x + 2, height_px - 13), bar_pair[0], font=sans_bold(8), fill=INK)
        if bar_pair[0] in ("OCT", "NOV"):
            value_text = ("+" if bar_pair[1] > 0 else "") + str(bar_pair[1]) + "K"
            dr.text((bar_x, 3), value_text, font=sans_bold(10), fill=INK)
    return img


def scene_bitcoin(width_px, height_px):
    img = gradient_layer(width_px, height_px, (30, 28, 44), (58, 44, 66))
    dr = ImageDraw.Draw(img)
    speckle(dr, (0, 0, width_px, height_px), 99, 70, (120, 110, 150), 1.4)
    coin_cx = 42
    coin_cy = height_px // 2
    dr.ellipse([coin_cx - 26, coin_cy - 26, coin_cx + 26, coin_cy + 26], fill=(242, 169, 0), outline=(196, 128, 0), width=4)
    dr.text((coin_cx - 9, coin_cy - 15), "B", font=serif(30), fill=(90, 56, 0))
    price_pts = [(84, 12), (108, 16), (128, 10), (146, 24), (164, 30), (180, 42)]
    scaled_pts = [(px, py * height_px // 58) for px, py in price_pts]
    dr.line(scaled_pts, fill=(246, 92, 80), width=4)
    for pt_x, pt_y in scaled_pts:
        dr.ellipse([pt_x - 3, pt_y - 3, pt_x + 3, pt_y + 3], fill=(255, 210, 190))
    dr.polygon([(180, scaled_pts[-1][1]), (166, scaled_pts[-1][1] - 2), (174, scaled_pts[-1][1] - 12)], fill=(246, 92, 80))
    return img


def scene_strike(width_px, height_px):
    img = gradient_layer(width_px, height_px, (238, 240, 244), (214, 220, 228))
    dr = ImageDraw.Draw(img)
    dr.rectangle([0, 0, width_px // 3, height_px], fill=(0, 140, 69))
    dr.rectangle([width_px // 3, 0, 2 * width_px // 3, height_px], fill=(250, 250, 246))
    dr.rectangle([2 * width_px // 3, 0, width_px, height_px], fill=(206, 43, 55))
    dr.rounded_rectangle([width_px // 2 - 52, 14, width_px // 2 + 52, 40], radius=8, fill=(196, 34, 44))
    for win_i in range(5):
        win_x = width_px // 2 - 44 + win_i * 19
        dr.rectangle([win_x, 19, win_x + 13, 30], fill=(235, 242, 248))
    dr.line([(8, height_px - 10), (width_px - 8, height_px - 10)], fill=(60, 60, 66), width=4)
    dr.line([(20, height_px - 18), (width_px - 30, 8)], fill=(30, 30, 36), width=5)
    dr.ellipse([width_px - 44, 2, width_px - 24, 22], fill=(250, 250, 246), outline=RED, width=4)
    dr.line([(width_px - 40, 6), (width_px - 28, 18)], fill=RED, width=4)
    return img


def scene_heat(width_px, height_px):
    img = gradient_layer(width_px, height_px, (252, 170, 84), (214, 84, 44))
    dr = ImageDraw.Draw(img)
    dr.ellipse([16, 8, 58, 50], fill=(252, 224, 130))
    rng_obj = random.Random(31)
    tower_x = 8
    while tower_x < width_px - 22:
        tower_w = rng_obj.randint(20, 34)
        tower_h = rng_obj.randint(20, height_px - 22)
        dr.rectangle([tower_x, height_px - tower_h, tower_x + tower_w, height_px], fill=(96, 44, 40))
        tower_x += tower_w + 4
    thermo_x = width_px - 34
    dr.rounded_rectangle([thermo_x, 6, thermo_x + 12, height_px - 18], radius=6, fill=(250, 246, 238))
    dr.rectangle([thermo_x + 3, 14, thermo_x + 9, height_px - 16], fill=RED)
    dr.ellipse([thermo_x - 4, height_px - 24, thermo_x + 16, height_px - 4], fill=RED)
    return img


def scene_court(width_px, height_px):
    img = gradient_layer(width_px, height_px, (246, 240, 224), (232, 220, 192))
    dr = ImageDraw.Draw(img)
    dr.polygon([(18, 24), (width_px // 2, 6), (width_px - 18, 24)], fill=(120, 96, 62))
    for pillar_i in range(5):
        pillar_x = 30 + pillar_i * 36
        dr.rectangle([pillar_x, 28, pillar_x + 12, height_px - 16], fill=(150, 124, 84))
    dr.rectangle([18, height_px - 16, width_px - 18, height_px - 8], fill=(120, 96, 62))
    gavel_cx = width_px - 44
    dr.line([(gavel_cx - 18, 34), (gavel_cx + 12, 12)], fill=(92, 58, 30), width=6)
    dr.rounded_rectangle([gavel_cx + 2, 4, gavel_cx + 30, 18], radius=4, fill=(120, 76, 40))
    dr.rectangle([width_px - 66, height_px - 12, width_px - 22, height_px - 6], fill=(92, 58, 30))
    return img


def scene_missile(width_px, height_px):
    img = gradient_layer(width_px, height_px, (16, 26, 52), (44, 58, 92))
    dr = ImageDraw.Draw(img)
    speckle(dr, (0, 0, width_px, height_px), 55, 80, (220, 228, 245), 1.5)
    dr.ellipse([width_px - 46, 6, width_px - 18, 34], fill=(244, 238, 210))
    dr.arc([24, 8, 170, 96], start=200, end=340, fill=(120, 200, 160), width=3)
    dr.arc([44, 18, 150, 86], start=200, end=340, fill=(90, 170, 200), width=2)
    dr.line([(30, height_px - 8), (118, 22)], fill=(250, 190, 90), width=3)
    dr.line([(118, 22), (150, 34)], fill=(246, 110, 70), width=3)
    burst_cx = 132
    burst_cy = 28
    for ray_i in range(10):
        ray_ang = ray_i * math.pi / 5
        dr.line([(burst_cx, burst_cy), (burst_cx + 17 * math.cos(ray_ang), burst_cy + 17 * math.sin(ray_ang))], fill=(252, 196, 80), width=3)
    dr.ellipse([burst_cx - 6, burst_cy - 6, burst_cx + 6, burst_cy + 6], fill=(255, 236, 170))
    dr.rectangle([0, height_px - 14, width_px, height_px], fill=(24, 32, 52))
    return img


def scene_kospi(width_px, height_px):
    img = gradient_layer(width_px, height_px, (248, 248, 244), (232, 236, 240))
    dr = ImageDraw.Draw(img)
    for grid_i in range(4):
        grid_y = 10 + grid_i * 13
        dr.line([(10, grid_y), (width_px - 10, grid_y)], fill=(214, 220, 228), width=1)
    line_pts = [(12, 44), (44, 34), (76, 20), (108, 10), (138, 16), (166, 34), (188, 48)]
    scaled_pts = [(px, py * height_px // 58) for px, py in line_pts]
    dr.line(scaled_pts, fill=BLUE, width=4)
    dr.line(scaled_pts[3:], fill=RED, width=4)
    dr.text((96, 4), "+21%", font=sans_bold(11), fill=GREEN)
    dr.text((width_px - 46, height_px - 18), "-5.0%", font=sans_bold(12), fill=RED)
    return img


def scene_papua(width_px, height_px):
    img = gradient_layer(width_px, height_px, (196, 224, 240), (150, 196, 224))
    dr = ImageDraw.Draw(img)
    dr.polygon([(0, height_px), (56, 12), (118, height_px)], fill=(52, 104, 66))
    dr.polygon([(76, height_px), (140, 20), (width_px, height_px)], fill=(38, 86, 54))
    dr.polygon([(46, 26), (56, 12), (66, 26), (58, 22), (52, 28)], fill=(250, 250, 248))
    for house_i in range(6):
        house_x = 18 + house_i * 30
        house_y = height_px - 20 - (house_i % 3) * 5
        dr.rectangle([house_x, house_y, house_x + 18, house_y + 12], fill=(150, 96, 54))
        dr.polygon([(house_x - 2, house_y), (house_x + 9, house_y - 9), (house_x + 20, house_y)], fill=(104, 62, 34))
    dr.ellipse([width_px - 40, 8, width_px - 14, 34], fill=(252, 226, 140))
    return img


def scene_chess(width_px, height_px):
    img = Image.new("RGB", (width_px, height_px), (240, 226, 198))
    dr = ImageDraw.Draw(img)
    cell_w = width_px // 8
    cell_h = height_px // 4
    for row_i in range(4):
        for col_i in range(8):
            if (row_i + col_i) % 2 == 1:
                dr.rectangle([col_i * cell_w, row_i * cell_h, (col_i + 1) * cell_w, (row_i + 1) * cell_h], fill=(120, 84, 52))
    pawn_cx = 52
    dr.ellipse([pawn_cx - 11, 8, pawn_cx + 11, 30], fill=(28, 28, 34))
    dr.polygon([(pawn_cx - 14, height_px - 8), (pawn_cx - 6, 28), (pawn_cx + 6, 28), (pawn_cx + 14, height_px - 8)], fill=(28, 28, 34))
    king_cx = width_px - 52
    dr.ellipse([king_cx - 12, 10, king_cx + 12, 34], fill=(252, 250, 244), outline=(90, 70, 50), width=2)
    dr.polygon([(king_cx - 15, height_px - 8), (king_cx - 6, 32), (king_cx + 6, 32), (king_cx + 15, height_px - 8)], fill=(252, 250, 244), outline=(90, 70, 50))
    dr.line([(king_cx, 2), (king_cx, 12)], fill=(90, 70, 50), width=3)
    dr.line([(king_cx - 5, 7), (king_cx + 5, 7)], fill=(90, 70, 50), width=3)
    return img


SCENE_FUNCS = [
    scene_kyiv, scene_rbi_chart, scene_hormuz, scene_train, scene_payrolls,
    scene_bitcoin, scene_strike, scene_heat, scene_court, scene_missile,
    scene_kospi, scene_papua, scene_chess,
]

HERO_CARDS = [
    ("UKRAINE · WAR", "Kyiv holds a day of mourning for 13 killed",
     "Flags half-mast, events cancelled, after strikes on 2-3 Dec killed 13, four at an Obolon mall.",
     "WHY IT MATTERS Air-defence gaps leave cities exposed.",
     "Kyiv City Admin. · Reuters", "CONFIRMED", GREEN, "13 MOURNED"),
    ("INDIA · ECONOMY", "India surprises with a half-point rate hike",
     "Repo rate lifted to 6.00% from 5.50% Friday; inflation sits above the 6% ceiling.",
     "WHY IT MATTERS Loans cost more for 1.4 billion people.",
     "RBI · Reuters · Hindu BusinessLine", "OFFICIAL", BLUE, "+50 BP"),
    ("IRAN · STRAIT OF HORMUZ", "Iran says more tankers hit sea mines",
     "IRGC claimed Friday a tanker caught fire on a naval mine during a covert exit; none named.",
     "WHY IT MATTERS A fifth of world oil sails through Hormuz.",
     "IRGC via Al Jazeera · Reuters", "CLAIM", ORANGE, "UNVERIFIED"),
]

SMALL_CARDS = [
    ("N. KOREA · DIPLOMACY", "Kim back home by train at dawn",
     "Returns from his first state visit to China; ties at a 'new higher stage'.",
     "KCNA · Reuters", "OFFICIAL", BLUE, "DAWN RETURN"),
    ("UNITED STATES · JOBS", "US payrolls shrink by 6,000",
     "November jobs fell vs +90,000 expected; jobless rate 4.0%.",
     "BLS · Reuters", "OFFICIAL", BLUE, "-6,000"),
    ("CRYPTO · MARKETS", "Bitcoin slides to $51,835",
     "Down 3.5% Friday morning, a two-year low, on AI encryption fears.",
     "Reuters · CoinDesk", "CONFIRMED", GREEN, "2-YR LOW"),
    ("ITALY · LABOUR", "24-hour strike stops trains",
     "Unions walk out nationwide; rail, flights and schools hit.",
     "Reuters · ANSA", "CONFIRMED", GREEN, "24H STRIKE"),
    ("AUSTRALIA · WEATHER", "Sydney bakes at 41.7°C",
     "First big heatwave; total fire bans in force across NSW.",
     "BoM · Reuters", "OFFICIAL", BLUE, "41.7°C"),
    ("PHILIPPINES · POLITICS", "Sara Duterte takes the stand",
     "The vice-president testifies on day five of her impeachment trial.",
     "Philstar · Nikkei", "CONFIRMED", GREEN, "DAY 5"),
    ("SAUDI ARABIA · YEMEN", "Saudis down Houthi missile",
     "Intercepted over Riyadh for a second night; four hurt, coalition says.",
     "SPA · Gulf News", "OFFICIAL", BLUE, "01:04 UTC"),
    ("S. KOREA · MARKETS", "Kospi soars, then tumbles",
     "Up 21% from its November low, the index closes down 5.0% Friday.",
     "KRX · Yonhap", "CONFIRMED", GREEN, "-5.0%"),
    ("INDONESIA · PAPUA", "Papua toll rises to 62",
     "Police said Friday 62 dead and 69 injured after days of unrest.",
     "AP · Polri", "OFFICIAL", BLUE, "62 DEAD"),
    ("SWITZERLAND · CHESS", "Sindarov holds Gukesh in Game 9",
     "Game 9 drawn in Geneva; the challenger still leads the title match.",
     "FIDE · BNN", "CONFIRMED", GREEN, "GAME 9"),
]

BRIEFS = [
    ("MERCOSUR", "Leaders meet in Montevideo; Milei-Lula feud runs on", "Reuters"),
    ("UGANDA", "Kampala bids farewell to singer Chameleone", "Monitor"),
    ("AUSTRALIA", "Court rules Woolworths discounts misled shoppers", "ABC"),
    ("EUROPE", "Extreme weather to cost Europe €112bn in 2026", "Guardian"),
    ("US JUSTICE", "Ex-NSA chief Bolton faces sentencing", "DOJ"),
    ("NIGERIA", "Boko Haram attack kills nine travellers", "Reuters"),
    ("S. KOREA", "Yoon drone-case term cut to 23 years on appeal", "Yonhap"),
    ("RUSSIA", "Sarov blast kills five, reported Friday; no radiation leak", "AP"),
    ("CANADA", "Jobs rise 24,000; jobless rate 6.4%", "StatCan"),
    ("TAIWAN / US", "TSMC adds $100bn US investment pledge", "Reuters"),
    ("MADAGASCAR", "Warrant issued for ex-president Rajoelina", "Reuters"),
    ("TUNISIA", "Boat sinks off coast; 23 migrants dead", "Reuters"),
    ("PAKISTAN", "Militants seize hostages near Reko Diq mine", "Reuters"),
    ("SOMALIA", "Cholera cases hit yearly high, WHO warns", "WHO"),
    ("GAMBIA", "Vote eve: Barrow seeks a third term", "Reuters"),
    ("S. AFRICA", "Storm warnings issued for eight provinces", "SAWS"),
    ("FAITH", "Hanukkah's first candle is lit at sundown", "AP"),
    ("SPACE", "Falcon 9 radar-satellite launch window opens", "SpaceX"),
    ("US TECH", "AI stocks slide as OpenAI revenue trails goal by ~20%", "WSJ"),
]

NUMBER_STRIP = [
    ("13", "mourned in Kyiv"),
    ("6.00%", "India repo, +0.50 pt"),
    ("-6,000", "US payrolls, November"),
    ("$51,835", "Bitcoin, Friday morning"),
    ("41.7°C", "Sydney Airport peak"),
    ("62", "Papua toll reported Fri"),
]

MAP_PINS = [
    (196, 46), (238, 88), (216, 72), (272, 50), (52, 60), (72, 48), (176, 58),
    (286, 128), (260, 94), (212, 84), (264, 64), (284, 108), (166, 42),
]

CONTINENT_SHAPES = [
    [(10, 52), (30, 34), (58, 26), (88, 30), (104, 44), (96, 58), (82, 62), (76, 76),
     (62, 88), (52, 78), (38, 82), (26, 70), (12, 66)],
    [(64, 96), (84, 90), (100, 104), (102, 124), (90, 152), (78, 166), (70, 140), (60, 114)],
    [(148, 44), (162, 32), (184, 28), (202, 38), (206, 52), (192, 62), (178, 58),
     (170, 70), (158, 64), (146, 56)],
    [(156, 76), (182, 70), (206, 76), (214, 96), (204, 124), (190, 148), (176, 140),
     (164, 116), (154, 94)],
    [(204, 36), (236, 24), (272, 26), (300, 42), (298, 62), (282, 72), (274, 88),
     (258, 82), (248, 98), (236, 104), (228, 86), (212, 78), (202, 56)],
    [(250, 118), (276, 108), (302, 114), (306, 134), (288, 148), (262, 144), (250, 132)],
]

CONTINENT_LABELS = [
    (34, 16, "N. AMERICA"), (44, 150, "S. AMERICA"), (152, 16, "EUROPE"),
    (168, 156, "AFRICA"), (244, 12, "ASIA"), (262, 156, "OCEANIA"),
]


def draw_badge(draw_ctx, right_x, top_y, badge_text, badge_rgb):
    badge_font = sans_bold(9)
    badge_w = int(draw_ctx.textlength(badge_text, font=badge_font)) + 14
    draw_ctx.rounded_rectangle([right_x - badge_w, top_y, right_x, top_y + 16], radius=3, fill=badge_rgb)
    draw_ctx.text((right_x - badge_w + 7, top_y + 3), badge_text, font=badge_font, fill=(255, 255, 255))


def draw_pin(draw_ctx, pin_xy, pin_number):
    pin_x, pin_y = pin_xy
    draw_ctx.ellipse([pin_x - 10, pin_y - 10, pin_x + 10, pin_y + 10], fill=RED, outline=(255, 255, 255), width=2)
    pin_font = sans_bold(11)
    pin_text = str(pin_number)
    pin_w = draw_ctx.textlength(pin_text, font=pin_font)
    draw_ctx.text((pin_x - pin_w / 2, pin_y - 7), pin_text, font=pin_font, fill=(255, 255, 255))


def render_page():
    page = Image.new("RGB", (1024, 1024), PAPER)
    dr = ImageDraw.Draw(page)
    dr.rectangle([0, 0, 1024, 88], fill=NAVY)
    dr.rectangle([0, 88, 1024, 92], fill=RED)
    dr.text((16, 8), "THE WORLD IN ONE DAY", font=sans_bold(15), fill=(232, 196, 110))
    dr.text((1010, 10), "32 SOURCED STORIES · 13 DRAWN SCENES · ALL 6 CONTINENTS · ALL TIMES UTC",
            font=sans_bold(11), fill=(210, 220, 235), anchor="ra")
    dr.text((14, 26), "Friday 4 December 2026", font=serif(46), fill=(255, 255, 255))
    dr.text((16, 97), "Kyiv mourns its 13  ·  India hikes half a point  ·  Hormuz mine claim  ·  Kim home at dawn  ·  US payrolls -6,000",
            font=serif(15), fill=RED_DARK)
    strip_y = 118
    dr.rectangle([0, strip_y, 1024, strip_y + 42], fill=(255, 253, 247))
    dr.line([(0, strip_y + 42), (1024, strip_y + 42)], fill=LINE, width=2)
    dr.text((16, strip_y + 5), "FRIDAY", font=sans_bold(13), fill=RED)
    dr.text((16, strip_y + 21), "IN NUMBERS", font=sans_bold(13), fill=RED)
    number_x = 118
    for number_pair in NUMBER_STRIP:
        dr.line([(number_x - 10, strip_y + 6), (number_x - 10, strip_y + 36)], fill=LINE, width=2)
        dr.text((number_x, strip_y + 3), number_pair[0], font=serif(24), fill=NAVY)
        dr.text((number_x, strip_y + 30), number_pair[1], font=sans(10), fill=GREY)
        number_x += 152
    timeline_y = 162
    dr.rectangle([0, timeline_y, 1024, timeline_y + 20], fill=TEAL)
    dr.text((16, timeline_y + 4),
            "THE DAY IN UTC   00:00 Kyiv mourning  ·  dawn Kim home  ·  04:30 RBI hike  ·  13:30 US payrolls -6,000  ·  14:00 Chess Game 9  ·  sundown Hanukkah",
            font=sans_bold(11), fill=(255, 255, 255))
    hero_y = 188
    hero_w = 328
    hero_h = 208
    for hero_i, hero_card in enumerate(HERO_CARDS):
        card_x = 14 + hero_i * (hero_w + 6)
        dr.rounded_rectangle([card_x, hero_y, card_x + hero_w, hero_y + hero_h], radius=6, fill=CARD, outline=LINE, width=2)
        scene_img = SCENE_FUNCS[hero_i](hero_w - 4, 72)
        page.paste(scene_img, (card_x + 2, hero_y + 2))
        dr = ImageDraw.Draw(page)
        draw_pin(dr, (card_x + 20, hero_y + 20), hero_i + 1)
        chip_font = sans_bold(10)
        chip_w = int(dr.textlength(hero_card[7], font=chip_font)) + 14
        dr.rectangle([card_x + hero_w - chip_w - 8, hero_y + 50, card_x + hero_w - 8, hero_y + 68], fill=RED)
        dr.text((card_x + hero_w - chip_w - 1, hero_y + 53), hero_card[7], font=chip_font, fill=(255, 255, 255))
        text_x = card_x + 12
        dr.text((text_x, hero_y + 78), hero_card[0], font=sans_bold(11), fill=RED)
        next_y = draw_wrapped(dr, (text_x, hero_y + 92), hero_card[1], serif(21), INK, hero_w - 24, 24, 2)
        next_y = draw_wrapped(dr, (text_x, next_y + 2), hero_card[2], sans(11), (52, 56, 66), hero_w - 24, 14, 2)
        dr.line([(text_x, hero_y + hero_h - 34), (text_x, hero_y + hero_h - 12)], fill=RED, width=3)
        draw_wrapped(dr, (text_x + 8, hero_y + hero_h - 35), hero_card[3], sans(10), (52, 56, 66), hero_w - 34, 12, 2)
        dr.text((text_x, hero_y + hero_h - 13), hero_card[4], font=sans(9), fill=GREY)
        draw_badge(dr, card_x + hero_w - 10, hero_y + hero_h - 18, hero_card[5], hero_card[6])
    small_w = 196
    small_h = 146
    for small_i, small_card in enumerate(SMALL_CARDS):
        row_i = small_i // 5
        col_i = small_i % 5
        card_x = 14 + col_i * (small_w + 6)
        card_y = 402 + row_i * (small_h + 6)
        dr.rounded_rectangle([card_x, card_y, card_x + small_w, card_y + small_h], radius=6, fill=CARD, outline=LINE, width=2)
        scene_img = SCENE_FUNCS[3 + small_i](small_w - 4, 50)
        page.paste(scene_img, (card_x + 2, card_y + 2))
        dr = ImageDraw.Draw(page)
        draw_pin(dr, (card_x + 16, card_y + 16), small_i + 4)
        chip_font = sans_bold(9)
        chip_w = int(dr.textlength(small_card[6], font=chip_font)) + 12
        dr.rectangle([card_x + small_w - chip_w - 6, card_y + 32, card_x + small_w - 6, card_y + 48], fill=RED)
        dr.text((card_x + small_w - chip_w, card_y + 35), small_card[6], font=chip_font, fill=(255, 255, 255))
        text_x = card_x + 9
        dr.text((text_x, card_y + 54), small_card[0], font=sans_bold(9), fill=RED)
        next_y = draw_wrapped(dr, (text_x, card_y + 66), small_card[1], serif(15), INK, small_w - 18, 17, 2)
        draw_wrapped(dr, (text_x, next_y + 1), small_card[2], sans(10), (52, 56, 66), small_w - 18, 12, 2)
        dr.text((text_x, card_y + small_h - 14), small_card[3], font=sans(8), fill=GREY)
        draw_badge(dr, card_x + small_w - 8, card_y + small_h - 19, small_card[4], small_card[5])
    map_y = 706
    map_h = 216
    dr.rounded_rectangle([14, map_y, 344, map_y + map_h], radius=6, fill=(238, 244, 248), outline=LINE, width=2)
    dr.text((24, map_y + 8), "WHERE IT HAPPENED", font=sans_bold(12), fill=NAVY)
    dr.text((334, map_y + 8), "PINS 1-13", font=sans_bold(10), fill=GREY, anchor="ra")
    for shape_pts in CONTINENT_SHAPES:
        shifted_pts = [(x_pt + 18, y_pt + map_y + 30) for x_pt, y_pt in shape_pts]
        dr.polygon(shifted_pts, fill=(196, 186, 152), outline=(160, 148, 112))
    for label_item in CONTINENT_LABELS:
        dr.text((label_item[0] + 18, label_item[1] + map_y + 24), label_item[2], font=sans_bold(8), fill=(120, 130, 140))
    for pin_i, pin_pos in enumerate(MAP_PINS):
        draw_pin(dr, (pin_pos[0] + 18, pin_pos[1] + map_y + 30), pin_i + 1)
    dr.text((24, map_y + map_h - 18), "Pins match stories 1-13 · all 6 continents", font=sans(10), fill=GREY)
    brief_x = 356
    dr.rounded_rectangle([brief_x, map_y, 1010, map_y + map_h], radius=6, fill=CARD, outline=LINE, width=2)
    dr.text((brief_x + 12, map_y + 8), "ALSO ON FRIDAY 4 DECEMBER", font=sans_bold(13), fill=NAVY)
    dr.text((1000, map_y + 8), "19 MORE · ALL DATED 4 DEC", font=sans_bold(10), fill=GREY, anchor="ra")
    brief_cols = [BRIEFS[:10], BRIEFS[10:]]
    for col_i, col_briefs in enumerate(brief_cols):
        col_x = brief_x + 12 + col_i * 330
        for brief_i, brief_item in enumerate(col_briefs):
            brief_y = map_y + 32 + brief_i * 18
            brief_number = 14 + col_i * 10 + brief_i
            dr.text((col_x, brief_y), str(brief_number), font=sans_bold(11), fill=RED)
            dr.text((col_x + 26, brief_y), brief_item[0], font=sans_bold(9), fill=NAVY)
            tag_w = dr.textlength(brief_item[0], font=sans_bold(9))
            brief_text = brief_item[1]
            avail_w = 318 - 30 - tag_w
            while dr.textlength(brief_text, font=sans(9)) > avail_w and len(brief_text) > 12:
                brief_text = brief_text[:-2]
            dr.text((col_x + 30 + tag_w, brief_y), brief_text, font=sans(9), fill=INK)
    date_y = 928
    dr.rectangle([0, date_y, 1024, date_y + 34], fill=RED_DARK)
    dr.text((16, date_y + 4), "DATE CHECK — NOT 4 DECEMBER, SO LEFT OUT", font=sans_bold(12), fill=(255, 255, 255))
    dr.text((16, date_y + 19),
            "Huang Senate hearing (3 Dec) · India 850-seat vote (3 Dec) · Nepal 3,915 declared dead (3 Dec) · Europa Clipper flyby (3 Dec) · France hottest year (3 Dec)",
            font=sans(11), fill=(255, 226, 210))
    dr.rectangle([0, 962, 1024, 1024], fill=NAVY_DEEP)
    dr.text((16, 970),
            "Every story above happened, or was first reported, on Friday 4 December 2026 (any time zone). Scenes are drawn editorial illustrations, not photographs.",
            font=sans(11), fill=(226, 232, 242))
    dr.text((16, 990),
            "CONFIRMED 2+ outlets   ·   OFFICIAL government / agency / court   ·   CLAIM one side, unverified   ·   Sources named on every card",
            font=sans_bold(11), fill=(232, 196, 110))
    grain_rng = random.Random(20261204)
    grain_layer = Image.new("RGB", (1024, 1024), (128, 128, 128))
    grain_pixels = grain_layer.load()
    for grain_y in range(1024):
        for grain_x in range(1024):
            grain_val = 128 + grain_rng.randint(-3, 3)
            grain_pixels[grain_x, grain_y] = (grain_val, grain_val, grain_val)
    page = Image.blend(page, Image.composite(page, grain_layer, Image.new("L", (1024, 1024), 24)), 0.10)
    return page


def main_entry():
    output_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    rendered_page = render_page()
    rendered_page.save(output_path, format="PNG", compress_level=9)
    print("wrote " + output_path + " " + str(os.path.getsize(output_path)) + " bytes")


if __name__ == "__main__":
    main_entry()
