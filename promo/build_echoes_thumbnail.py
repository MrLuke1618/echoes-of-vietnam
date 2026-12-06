"""
High-CTR 16:9 YouTube Thumbnail Suite Builder for Game #002: Echoes of Vietnam.

Generates:
  Variant A (AI Key-Art Master):
    - Echoes_of_Vietnam_Thumbnail_1920x1080.png
    - Echoes_of_Vietnam_Thumbnail_1280x720.jpg (< 2 MB YouTube-ready)

  Variant B (Authentic In-Game Art & Winged Hero Composite):
    - Echoes_of_Vietnam_InGame_Thumbnail_1920x1080.png
    - Echoes_of_Vietnam_InGame_Thumbnail_1280x720.jpg (< 2 MB YouTube-ready)
"""
from __future__ import annotations

import math
import os
import shutil
import subprocess
from PIL import (
    Image,
    ImageDraw,
    ImageEnhance,
    ImageFilter,
    ImageFont,
)

PROMO_DIR = r"E:\Playground Games Projects\games\002-echoes-of-vietnam\promo"
YOUTUBE_PUBLISH_DIR = r"E:\Playground Games Projects\games\002-echoes-of-vietnam\youtube_publish"
GAME_IMAGES_DIR = r"E:\Playground Games Projects\Echoes Of Vietnam project-files\assets\images"
RAW_VIDEO = r"E:\Playground Games Projects\Echoes Of Vietnam Raw Gameplay All Features Included.mp4"
DEVLOG_VIDEO = os.path.join(PROMO_DIR, "Echoes_of_Vietnam_Stickman_Devlog.mp4")
PLAYLIST_KEYART_SRC = r"C:\Users\Admin\.gemini\antigravity\brain\e6456b7b-9f24-4c6d-a742-6b20cba364b1\echoes_of_vietnam_yt_thumb_v2_1795404138335.jpg"
REF1_KEYART_SRC = r"C:\Users\Admin\.gemini\antigravity\brain\e6456b7b-9f24-4c6d-a742-6b20cba364b1\echoes_of_vietnam_yt_thumb_1795403137437.jpg"
KEYART_CLEAN = os.path.join(PROMO_DIR, "Echoes_of_Vietnam_KeyArt_Clean.png")
PLAYGROUND_LOGO = r"E:\Playground Games Projects\_templates\playground_logo_white.png"

FONT_BLACK = r"C:\Windows\Fonts\seguibl.ttf"
FONT_BOLD = r"C:\Windows\Fonts\segoeuib.ttf"
FONT_IMPACT = r"C:\Windows\Fonts\impact.ttf"
FONT_ARIAL_BOLD = r"C:\Windows\Fonts\arialbd.ttf"

W, H = 1920, 1080


def load_font(path: str, size: int) -> ImageFont.FreeTypeFont:
    for candidate in (path, FONT_BOLD, FONT_ARIAL_BOLD):
        if os.path.exists(candidate):
            return ImageFont.truetype(candidate, size)
    return ImageFont.load_default()


def cover_resize(img: Image.Image, target_w: int, target_h: int) -> Image.Image:
    scale = max(target_w / img.width, target_h / img.height)
    nw = int(round(img.width * scale))
    nh = int(round(img.height * scale))
    resized = img.resize((nw, nh), Image.Resampling.LANCZOS)
    left = (nw - target_w) // 2
    top = (nh - target_h) // 2
    return resized.crop((left, top, left + target_w, top + target_h))


def extract_video_frame(timestamp: float) -> Image.Image | None:
    tmp_path = os.path.join(PROMO_DIR, f"_thumb_tmp_{int(timestamp * 10)}.png")
    try:
        subprocess.run(
            ["ffmpeg", "-y", "-ss", f"{timestamp:.2f}", "-i", RAW_VIDEO, "-frames:v", "1", tmp_path],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        im = Image.open(tmp_path).convert("RGBA")
        im.load()
        return im
    except Exception:
        return None
    finally:
        if os.path.exists(tmp_path):
            try:
                os.remove(tmp_path)
            except OSError:
                pass


def add_left_emerald_scrim(base: Image.Image) -> Image.Image:
    """Apply a smooth dark-emerald gradient over the left third for bold text legibility."""
    scrim = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    px = scrim.load()
    # Smoothly taper alpha from x=0..960
    for x in range(960):
        t = x / 960.0
        # Stay dark across x=0..460, then fade out cleanly
        if t < 0.42:
            alpha = int(198 - 25 * (t / 0.42))
        else:
            fade = (t - 0.42) / 0.58
            alpha = int(173 * ((1.0 - fade) ** 1.7))
        for y in range(H):
            px[x, y] = (4, 18, 13, max(0, min(255, alpha)))
    # Subtle bottom edge darkening for CTA readability
    bot = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    b_draw = ImageDraw.Draw(bot)
    for y in range(780, H):
        a = int(115 * ((y - 780) / (H - 780)) ** 1.4)
        b_draw.line([(0, y), (980, y)], fill=(4, 16, 12, a))
    out = Image.alpha_composite(base.convert("RGBA"), scrim)
    return Image.alpha_composite(out, bot)


def draw_glow_text(
    canvas: Image.Image,
    xy: tuple[int, int],
    text: str,
    font: ImageFont.FreeTypeFont,
    fill: tuple[int, int, int, int],
    stroke_color: tuple[int, int, int, int] = (4, 15, 11, 255),
    stroke_width: int = 10,
    shadow_offset: tuple[int, int] = (6, 8),
    glow_color: tuple[int, int, int, int] | None = None,
    glow_radius: int = 16,
) -> None:
    if glow_color is not None:
        glow_layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow_layer)
        gd.text(xy, text, font=font, fill=glow_color, stroke_width=stroke_width + 4, stroke_fill=glow_color)
        glow_layer = glow_layer.filter(ImageFilter.GaussianBlur(radius=glow_radius))
        canvas.alpha_composite(glow_layer)

    shad_layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shad_layer)
    sx, sy = xy[0] + shadow_offset[0], xy[1] + shadow_offset[1]
    sd.text((sx, sy), text, font=font, fill=(0, 0, 0, 210), stroke_width=stroke_width, stroke_fill=(0, 0, 0, 220))
    shad_layer = shad_layer.filter(ImageFilter.GaussianBlur(radius=4))
    canvas.alpha_composite(shad_layer)

    draw = ImageDraw.Draw(canvas)
    draw.text(xy, text, font=font, fill=fill, stroke_width=stroke_width, stroke_fill=stroke_color)


def draw_pill(
    canvas: Image.Image,
    xy: tuple[int, int],
    text: str,
    font: ImageFont.FreeTypeFont,
    fill_rgb: tuple[int, int, int],
    border_rgb: tuple[int, int, int],
    text_rgb: tuple[int, int, int],
    pad_x: int = 28,
    pad_y: int = 14,
    radius: int = 24,
    border_w: int = 5,
    angle: float = 0.0,
) -> tuple[int, int, int, int]:
    """Render a shadowed rounded CTA pill (optionally tilted) onto canvas."""
    dummy = ImageDraw.Draw(canvas)
    bbox = dummy.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    pw, ph = tw + pad_x * 2, th + pad_y * 2 + 6
    margin = 24
    box_img = Image.new("RGBA", (pw + margin * 2, ph + margin * 2), (0, 0, 0, 0))

    # Drop shadow
    sh = Image.new("RGBA", box_img.size, (0, 0, 0, 0))
    sh_d = ImageDraw.Draw(sh)
    sh_d.rounded_rectangle(
        [margin + 6, margin + 8, margin + pw + 6, margin + ph + 8],
        radius=radius,
        fill=(0, 0, 0, 175),
    )
    sh = sh.filter(ImageFilter.GaussianBlur(radius=6))
    box_img.alpha_composite(sh)

    # Pill body
    bd = ImageDraw.Draw(box_img)
    bd.rounded_rectangle(
        [margin, margin, margin + pw, margin + ph],
        radius=radius,
        fill=(*fill_rgb, 248),
        outline=(*border_rgb, 255),
        width=border_w,
    )
    tx = margin + pad_x - bbox[0]
    ty = margin + pad_y - bbox[1] + 2
    bd.text((tx, ty), text, font=font, fill=(*text_rgb, 255))

    if abs(angle) > 0.01:
        box_img = box_img.rotate(angle, resample=Image.Resampling.BICUBIC, expand=True)

    px, py = xy
    canvas.alpha_composite(box_img, (px - margin, py - margin))
    return (px, py, px + pw, py + ph)


def draw_high_ctr_overlay(base: Image.Image) -> Image.Image:
    """Layer high-CTR YouTube gaming typography & contest badges on left third."""
    canvas = add_left_emerald_scrim(base)

    f_badge = load_font(FONT_BLACK, 33)
    f_title_top = load_font(FONT_BLACK, 108)
    f_title_big = load_font(FONT_BLACK, 152)
    f_hook = load_font(FONT_BLACK, 43)
    f_feat = load_font(FONT_BOLD, 37)
    f_cta = load_font(FONT_BLACK, 38)
    f_url = load_font(FONT_BOLD, 28)

    # 1. Top Contest Pill
    draw_pill(
        canvas,
        (60, 56),
        "GAME #2  |  $100K CHALLENGE",
        f_badge,
        fill_rgb=(175, 24, 98),     # Lotus Crimson-Plum
        border_rgb=(245, 158, 11),  # Amber Gold
        text_rgb=(255, 251, 235),
        pad_x=28,
        pad_y=12,
        radius=26,
        border_w=4,
    )

    # 2. Main Hero Title Stack
    draw_glow_text(
        canvas,
        (56, 156),
        "ECHOES OF",
        f_title_top,
        fill=(255, 251, 235, 255),
        stroke_color=(4, 15, 11, 255),
        stroke_width=11,
        glow_color=(52, 211, 153, 85),
        glow_radius=14,
    )
    draw_glow_text(
        canvas,
        (52, 266),
        "VIETNAM",
        f_title_big,
        fill=(252, 211, 77, 255),
        stroke_color=(8, 22, 16, 255),
        stroke_width=14,
        glow_color=(245, 158, 11, 145),
        glow_radius=20,
    )

    # 3. High-CTR Feature Hook Banner (subtle energetic tilt)
    draw_pill(
        canvas,
        (60, 474),
        "34 WORLDS & MINI-GAMES!",
        f_hook,
        fill_rgb=(6, 78, 59),       # Deep Jade Emerald
        border_rgb=(52, 211, 153),  # Jade Glow
        text_rgb=(255, 251, 235),
        pad_x=30,
        pad_y=16,
        radius=20,
        border_w=5,
        angle=2.0,
    )

    # 4. Crisp Feature Callouts (using simple diamond bullets + safe ASCII/Latin so zero missing glyphs)
    draw = ImageDraw.Draw(canvas)
    feat_items = [
        ("12 WINGED OUTFITS  +  HALOS", (254, 243, 199, 255), (245, 158, 11, 255)),
        ("15 SONGS  |  HUD-FREE PHOTO MODE", (167, 243, 208, 255), (52, 211, 153, 255)),
    ]
    fy = 616
    for label, text_rgba, dot_rgba in feat_items:
        cx, cy = 76, fy + 24
        draw.polygon([(cx, cy - 11), (cx + 11, cy), (cx, cy + 11), (cx - 11, cy)], fill=dot_rgba, outline=(4, 15, 11, 255))
        draw_glow_text(
            canvas,
            (102, fy),
            label,
            f_feat,
            fill=text_rgba,
            stroke_color=(4, 15, 11, 255),
            stroke_width=7,
            shadow_offset=(4, 5),
        )
        fy += 60

    # 5. Community Vote & Play Free CTA Pill + Direct Link
    draw_pill(
        canvas,
        (60, 822),
        "VOTE BY DEC 6  |  PLAY FREE",
        f_cta,
        fill_rgb=(245, 158, 11),    # Amber Gold
        border_rgb=(255, 251, 235), # Warm Ivory Trim
        text_rgb=(6, 21, 18),
        pad_x=30,
        pad_y=15,
        radius=28,
        border_w=4,
    )

    draw_glow_text(
        canvas,
        (68, 932),
        "playground.google/g/GcJTxO",
        f_url,
        fill=(110, 231, 183, 255),
        stroke_color=(4, 15, 11, 255),
        stroke_width=6,
        shadow_offset=(3, 4),
    )
    return canvas


def draw_halo_and_wings(canvas: Image.Image, cx: int, halo_cy: int, wing_cy: int) -> Image.Image:
    """Paint radiant Sacred Halo rings & curved layered Spirit Wings behind the hero."""
    fx = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(fx)

    # Outer glowing golden aura behind shoulders & hat
    for r, a in [(320, 32), (240, 52), (165, 76)]:
        d.ellipse([cx - r, wing_cy - r, cx + r, wing_cy + r], fill=(245, 180, 50, a))

    # Concentric Sacred Back-Halo rings centered behind Nón Lá hat
    d.ellipse([cx - 195, halo_cy - 195, cx + 195, halo_cy + 195], outline=(252, 211, 77, 220), width=7)
    d.ellipse([cx - 165, halo_cy - 165, cx + 165, halo_cy + 165], outline=(52, 211, 153, 190), width=4)
    for deg in range(0, 360, 24):
        rad = math.radians(deg)
        x1 = cx + int(165 * math.cos(rad))
        y1 = halo_cy + int(165 * math.sin(rad))
        x2 = cx + int(208 * math.cos(rad))
        y2 = halo_cy + int(208 * math.sin(rad))
        d.line([(x1, y1), (x2, y2)], fill=(254, 243, 199, 215), width=4)

    # Tier III Curved Feathered Spirit Wings (multi-plume radial fan behind shoulders)
    feather_specs = [
        # (reach_x, lift_y, width_deg, fill_rgba, rim_rgba)
        (360, -140, 34, (251, 191, 36, 130), (254, 243, 199, 220)),
        (335, -70,  30, (245, 158, 11, 145), (254, 243, 199, 230)),
        (300, 10,   28, (52, 211, 153, 135), (167, 243, 208, 225)),
        (250, 85,   26, (16, 185, 129, 125), (252, 211, 77, 210)),
        (195, 145,  24, (251, 191, 36, 115), (254, 243, 199, 190)),
    ]
    for side in (-1, 1):
        sx = cx + side * 26
        sy = wing_cy
        for reach_x, lift_y, tip_spread, fill_c, rim_c in feather_specs:
            tx = cx + side * reach_x
            ty = sy + lift_y
            mx = cx + side * int(reach_x * 0.56)
            my = sy + int(lift_y * 0.65) - 22
            plume = [
                (sx, sy),
                (mx, my - tip_spread // 2),
                (tx, ty),
                (mx - side * 12, my + tip_spread),
                (sx + side * 10, sy + 24),
            ]
            d.polygon(plume, fill=fill_c, outline=rim_c)

    fx = fx.filter(ImageFilter.GaussianBlur(radius=2.0))
    return Image.alpha_composite(canvas, fx)


def make_tilted_preview_card(frame: Image.Image, crop_box: tuple[int, int, int, int], width: int, angle: float) -> Image.Image:
    cropped = frame.crop(crop_box)
    h = int(round(width * (cropped.height / cropped.width)))
    card = cropped.resize((width, h), Image.Resampling.LANCZOS)

    pad = 22
    wrapped = Image.new("RGBA", (width + pad * 2, h + pad * 2), (0, 0, 0, 0))
    sh = Image.new("RGBA", wrapped.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([pad + 6, pad + 8, pad + width + 6, pad + h + 8], radius=18, fill=(0, 0, 0, 195))
    sh = sh.filter(ImageFilter.GaussianBlur(radius=7))
    wrapped.alpha_composite(sh)

    # Rounded mask clip
    mask = Image.new("L", (width, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, width, h], radius=14, fill=255)
    card_rgba = card.convert("RGBA")
    card_rgba.putalpha(mask)
    wrapped.paste(card_rgba, (pad, pad), card_rgba)
    ImageDraw.Draw(wrapped).rounded_rectangle([pad, pad, pad + width, pad + h], radius=14, outline=(245, 158, 11, 255), width=5)

    return wrapped.rotate(angle, resample=Image.Resampling.BICUBIC, expand=True)


def save_outputs(canvas_rgba: Image.Image, png_name: str, jpg_name: str) -> tuple[str, str]:
    png_path = os.path.join(PROMO_DIR, png_name)
    jpg_path = os.path.join(PROMO_DIR, jpg_name)
    canvas_rgba.convert("RGB").save(png_path, optimize=True)
    yt = canvas_rgba.convert("RGB").resize((1280, 720), Image.Resampling.LANCZOS)
    yt.save(jpg_path, format="JPEG", quality=95, optimize=True, progressive=True)
    print(f"[OK] Saved {png_path} ({os.path.getsize(png_path)//1024} KB)")
    print(f"[OK] Saved {jpg_path} ({os.path.getsize(jpg_path)//1024} KB)")
    return png_path, jpg_path


def _composite_playground_logo(canvas: Image.Image) -> Image.Image:
    """Composite the pixel-matched white Playground scanline wordmark at top-left."""
    top_scrim = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    px = top_scrim.load()
    for y in range(280):
        vy = 1.0 - (y / 280.0)
        for x in range(980):
            vx = 1.0 - (x / 980.0)
            a = int(68 * (vx ** 1.3) * (vy ** 1.2))
            if a > 0:
                px[x, y] = (3, 10, 8, a)
    out = Image.alpha_composite(canvas.convert("RGBA"), top_scrim)

    if os.path.exists(PLAYGROUND_LOGO):
        logo = Image.open(PLAYGROUND_LOGO).convert("RGBA")
        logo_1080 = logo.resize((int(round(logo.width * 1.5)), int(round(logo.height * 1.5))), Image.Resampling.LANCZOS)
        alpha = logo_1080.getchannel("A")
        shad = Image.new("RGBA", logo_1080.size, (0, 0, 0, 0))
        shad_fill = Image.new("RGBA", logo_1080.size, (0, 0, 0, 170))
        shad.paste(shad_fill, (0, 0), alpha)
        shad = shad.filter(ImageFilter.GaussianBlur(radius=4.5))
        lx, ly = 69, 82
        out.alpha_composite(shad, (lx + 4, ly + 5))
        out.alpha_composite(logo_1080, (lx, ly))
    return out


def _draw_sculpted_3d_line(
    canvas: Image.Image,
    xy: tuple[int, int],
    text: str,
    font: ImageFont.FreeTypeFont,
    top_rgb: tuple[int, int, int],
    mid_rgb: tuple[int, int, int],
    bot_rgb: tuple[int, int, int],
    rim_rgb: tuple[int, int, int],
    rim_width: int = 5,
    extrude_depth: int = 6,
) -> None:
    """Render tall 3D beveled metallic gradient display text matching playlist branding."""
    x0, y0 = xy
    tmp = ImageDraw.Draw(canvas)
    bbox = tmp.textbbox((x0, y0), text, font=font)
    pad = 40
    rx0, ry0 = max(0, bbox[0] - pad), max(0, bbox[1] - pad)
    rx1, ry1 = min(W, bbox[2] + pad + extrude_depth), min(H, bbox[3] + pad + extrude_depth)
    bw, bh = rx1 - rx0, ry1 - ry0
    lx, ly = x0 - rx0, y0 - ry0

    # Soft outer shadow
    shad = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    ImageDraw.Draw(shad).text(
        (lx + extrude_depth + 5, ly + extrude_depth + 7),
        text,
        font=font,
        fill=(0, 0, 0, 210),
        stroke_width=rim_width + 2,
        stroke_fill=(0, 0, 0, 220),
    )
    shad = shad.filter(ImageFilter.GaussianBlur(radius=6.0))
    canvas.alpha_composite(shad, (rx0, ry0))

    # 3D extruded metallic-dark bevel steps
    ext_layer = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    ed = ImageDraw.Draw(ext_layer)
    for step in range(extrude_depth, 0, -1):
        ed.text(
            (lx + step, ly + step),
            text,
            font=font,
            fill=(38, 18, 8, 255),
            stroke_width=rim_width,
            stroke_fill=(24, 12, 6, 255),
        )
    # Metallic outer rim highlight
    ed.text((lx, ly), text, font=font, fill=rim_rgb, stroke_width=rim_width, stroke_fill=rim_rgb)
    canvas.alpha_composite(ext_layer, (rx0, ry0))

    # Vertical 3-stop gradient inside glyph face
    mask = Image.new("L", (bw, bh), 0)
    ImageDraw.Draw(mask).text((lx, ly), text, font=font, fill=255)
    grad = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    gpx = grad.load()
    gy0 = max(0, (bbox[1] - ry0))
    gy1 = max(gy0 + 1, (bbox[3] - ry0))
    span = float(gy1 - gy0)
    for y in range(bh):
        t = max(0.0, min(1.0, (y - gy0) / span))
        if t < 0.5:
            u = t / 0.5
            r = int(top_rgb[0] + (mid_rgb[0] - top_rgb[0]) * u)
            g = int(top_rgb[1] + (mid_rgb[1] - top_rgb[1]) * u)
            b = int(top_rgb[2] + (mid_rgb[2] - top_rgb[2]) * u)
        else:
            u = (t - 0.5) / 0.5
            r = int(mid_rgb[0] + (bot_rgb[0] - mid_rgb[0]) * u)
            g = int(mid_rgb[1] + (bot_rgb[1] - mid_rgb[1]) * u)
            b = int(mid_rgb[2] + (bot_rgb[2] - mid_rgb[2]) * u)
        for x in range(bw):
            gpx[x, y] = (r, g, b, 255)
    face = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    face.paste(grad, (0, 0), mask)
    canvas.alpha_composite(face, (rx0, ry0))


def draw_playlist_style_overlay(base: Image.Image) -> Image.Image:
    """Apply Game #1's playlist branding (Playground logo + bottom-left 2-line 3D sculpted title)."""
    canvas = add_left_emerald_scrim(base)
    canvas = _composite_playground_logo(canvas)

    f_l1 = load_font(FONT_IMPACT, 196)
    f_l2 = load_font(FONT_IMPACT, 152)

    _draw_sculpted_3d_line(
        canvas,
        (64, 565),
        "ECHOES",
        f_l1,
        top_rgb=(254, 230, 138),
        mid_rgb=(234, 108, 28),
        bot_rgb=(153, 27, 27),
        rim_rgb=(245, 200, 110),
        rim_width=5,
        extrude_depth=6,
    )
    _draw_sculpted_3d_line(
        canvas,
        (64, 775),
        "OF VIETNAM",
        f_l2,
        top_rgb=(254, 230, 138),
        mid_rgb=(234, 108, 28),
        bot_rgb=(153, 27, 27),
        rim_rgb=(245, 200, 110),
        rim_width=4,
        extrude_depth=5,
    )
    return canvas


def build_variant_a() -> None:
    src_path = PLAYLIST_KEYART_SRC if os.path.exists(PLAYLIST_KEYART_SRC) else KEYART_CLEAN
    base = cover_resize(Image.open(src_path).convert("RGBA"), W, H)
    base = ImageEnhance.Sharpness(base).enhance(1.06)
    base = ImageEnhance.Contrast(base).enhance(1.03)
    base.save(KEYART_CLEAN, optimize=True)
    print(f"[OK] Saved clean playlist key-art base -> {KEYART_CLEAN} ({base.size})")

    canvas = _composite_playground_logo(base)

    _, jpg_path = save_outputs(
        canvas,
        "Echoes_of_Vietnam_Thumbnail_1920x1080.png",
        "Echoes_of_Vietnam_Thumbnail_1280x720.jpg",
    )

    # Stage final Devlog video + unified full-robe 1280x720 JPG into youtube_publish/
    os.makedirs(YOUTUBE_PUBLISH_DIR, exist_ok=True)
    pub_thumb = os.path.join(YOUTUBE_PUBLISH_DIR, os.path.basename(jpg_path))
    shutil.copy2(jpg_path, pub_thumb)
    print(f"[OK] Staged thumbnail -> {pub_thumb}")
    if os.path.exists(DEVLOG_VIDEO):
        pub_vid = os.path.join(YOUTUBE_PUBLISH_DIR, os.path.basename(DEVLOG_VIDEO))
        shutil.copy2(DEVLOG_VIDEO, pub_vid)
        print(f"[OK] Staged video -> {pub_vid}")


def _compose_ingame_hero_scene(include_ui_cards: bool = True) -> Image.Image:
    """Build the authentic game-asset scene showing 100% of the Celestial Gold hero's hat and robe."""
    sky_bg = cover_resize(Image.open(os.path.join(GAME_IMAGES_DIR, "bg_imperial_starlight_summit.png")).convert("RGBA"), W, H)
    lake_bg = cover_resize(Image.open(os.path.join(GAME_IMAGES_DIR, "bg_hoan_kiem_golden_lake.png")).convert("RGBA"), W, H)

    blend_mask = Image.new("L", (W, H), 0)
    mpx = blend_mask.load()
    for y in range(H):
        if y < 380:
            a = 0
        elif y > 690:
            a = 215
        else:
            a = int(215 * ((y - 380) / 310.0))
        for x in range(W):
            mpx[x, y] = a
    bg = Image.composite(lake_bg, sky_bg, blend_mask)
    bg = ImageEnhance.Contrast(bg).enhance(1.10)
    bg = ImageEnhance.Color(bg).enhance(1.12)

    hero_cx = 1485
    bg = draw_halo_and_wings(bg, hero_cx, halo_cy=310, wing_cy=445)

    # Tilted gameplay preview cards placed behind & cleanly left of the full hero silhouette
    if include_ui_cards:
        f_map = extract_video_frame(53.0)
        f_outfit = extract_video_frame(82.0)
        if f_map is not None:
            map_card = make_tilted_preview_card(f_map, (443, 278, 1478, 802), width=400, angle=3.5)
            bg.alpha_composite(map_card, (800, 485))
        if f_outfit is not None:
            outfit_card = make_tilted_preview_card(f_outfit, (443, 278, 1478, 802), width=390, angle=-4.0)
            bg.alpha_composite(outfit_card, (855, 700))

    # Corner props placed before hero so zero pixels cover the full robe or hat
    butterfly = Image.open(os.path.join(GAME_IMAGES_DIR, "prop_vietnamese_lotus_butterfly.png")).convert("RGBA")
    bf_s = butterfly.resize((265, int(round(265 * (butterfly.height / butterfly.width)))), Image.Resampling.LANCZOS)
    bg.alpha_composite(bf_s, (1635, 815))

    lantern = Image.open(os.path.join(GAME_IMAGES_DIR, "prop_vietnamese_silk_lantern.png")).convert("RGBA")
    lantern_s = lantern.resize((160, int(round(160 * (lantern.height / lantern.width)))), Image.Resampling.LANCZOS)
    bg.alpha_composite(lantern_s, (1725, 75))

    # Full solo standing hero portrait from celestial_gold sprite sheet (x=153..562, y=167..768)
    spr = Image.open(os.path.join(GAME_IMAGES_DIR, "hero_outfit_celestial_gold.png")).convert("RGBA")
    hero_cell = spr.crop((145, 160, 575, 768))
    hero_bbox = hero_cell.getbbox()
    if hero_bbox:
        hero_cell = hero_cell.crop(hero_bbox)
    target_hh = 720
    target_hw = int(round(target_hh * (hero_cell.width / hero_cell.height)))
    hero_scaled = hero_cell.resize((target_hw, target_hh), Image.Resampling.LANCZOS)
    bg.alpha_composite(hero_scaled, (hero_cx - target_hw // 2, 195))
    return bg


def build_variant_b() -> None:
    scene = _compose_ingame_hero_scene(include_ui_cards=True)
    composed = draw_high_ctr_overlay(scene)
    save_outputs(composed, "Echoes_of_Vietnam_InGame_Thumbnail_1920x1080.png", "Echoes_of_Vietnam_InGame_Thumbnail_1280x720.jpg")


def build_variant_b_playlist() -> None:
    """Hybrid Exact-Sprite Edition: Image 1 left world + 2-line 3D ECHOES/OF VIETNAM title + exact game sprite on right."""
    scene = _compose_ingame_hero_scene(include_ui_cards=False)
    left_src_path = PLAYLIST_KEYART_SRC if os.path.exists(PLAYLIST_KEYART_SRC) else None
    if left_src_path:
        left_art = cover_resize(Image.open(left_src_path).convert("RGBA"), W, H)
        # Smooth horizontal feather from x=860..1060 so Image 1's Ha Long world & 2-line title blend seamlessly into the game sprite scene
        mask = Image.new("L", (W, H), 0)
        mpx = mask.load()
        for x in range(1060):
            if x <= 860:
                a = 255
            else:
                a = int(round(255 * (1.0 - (x - 860) / 200.0)))
            for y in range(H):
                mpx[x, y] = a
        blended = Image.composite(left_art, scene, mask)
        composed = _composite_playground_logo(blended)
    else:
        composed = draw_playlist_style_overlay(scene)

    save_outputs(
        composed,
        "Echoes_of_Vietnam_Playlist_InGame_Thumbnail_1920x1080.png",
        "Echoes_of_Vietnam_Playlist_InGame_Thumbnail_1280x720.jpg",
    )


if __name__ == "__main__":
    build_variant_a()
    build_variant_b()
    build_variant_b_playlist()
