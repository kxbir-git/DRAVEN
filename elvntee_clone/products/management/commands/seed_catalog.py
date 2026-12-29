"""Management command to seed DRAVEN collections, products, and studio-lit local images."""
import math
import random
from pathlib import Path

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from products.models import Collection, Product


def _hex_to_rgb(h: str):
    h = h.lstrip("#")
    return tuple(int(h[i : i + 2], 16) for i in (0, 2, 4))


def _shade(rgb, factor: float):
    return tuple(max(0, min(255, int(c * factor))) for c in rgb)


def _create_studio_backdrop(width: int, height: int, base_hex: str, spot_hex: str | None = None) -> Image.Image:
    base = _hex_to_rgb(base_hex)
    spot = _hex_to_rgb(spot_hex) if spot_hex else _shade(base, 1.12)
    overlay = Image.new("RGB", (width, height), base)
    draw = ImageDraw.Draw(overlay)
    cx, cy = width // 2, int(height * 0.42)
    max_r = int(math.hypot(width, height) * 0.55)
    for step in range(14, 0, -1):
        t = 1 - (step / 14)
        r = int(max_r * (step / 14))
        col = tuple(int(base[i] + (spot[i] - base[i]) * (t * 0.85)) for i in range(3))
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)
    img = overlay.filter(ImageFilter.GaussianBlur(radius=36))

    rng = random.Random(42)
    px = img.load()
    for y in range(0, height, 2):
        for x in range(0, width, 2):
            delta = rng.randint(-4, 4)
            r0, g0, b0 = px[x, y]
            px[x, y] = (max(0, min(255, r0 + delta)), max(0, min(255, g0 + delta)), max(0, min(255, b0 + delta)))
    return img


def _generate_garment_png(path: Path, bg_hex: str, garment_hex: str, accent_hex: str, label: str, style: str = "tee", is_back: bool = False):
    path.parent.mkdir(parents=True, exist_ok=True)
    w, h = 800, 1000
    img = _create_studio_backdrop(w, h, bg_hex)
    g_rgb = _hex_to_rgb(garment_hex)
    a_rgb = _hex_to_rgb(accent_hex)
    g_dark = _shade(g_rgb, 0.78)
    g_light = _shade(g_rgb, 1.15) if sum(g_rgb) < 600 else _shade(g_rgb, 0.94)

    shadow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sdraw = ImageDraw.Draw(shadow)
    sdraw.ellipse([210, 815, 590, 870], fill=(0, 0, 0, 55))
    shadow = shadow.filter(ImageFilter.GaussianBlur(radius=18))
    img = Image.alpha_composite(img.convert("RGBA"), shadow)

    garment = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(garment)

    if style == "hoodie":
        body = [(220, 230), (310, 185), (490, 185), (580, 230), (675, 395), (595, 445), (550, 345), (550, 815), (250, 815), (250, 345), (205, 445), (125, 395)]
        draw.polygon(body, fill=g_rgb + (255,))
        draw.ellipse([325, 130, 475, 240], fill=g_dark + (255,))
        draw.ellipse([345, 148, 455, 228], fill=g_rgb + (255,))
        draw.rectangle([250, 785, 550, 815], fill=g_dark + (255,))
        if not is_back:
            draw.polygon([(310, 585), (490, 585), (510, 725), (290, 725)], fill=g_light + (255,), outline=g_dark + (255,), width=3)
    elif style == "sweatpants":
        legs = [(255, 170), (545, 170), (600, 835), (435, 835), (400, 445), (365, 835), (200, 835)]
        draw.polygon(legs, fill=g_rgb + (255,))
        draw.rectangle([255, 170, 545, 220], fill=g_dark + (255,))
        draw.line([(400, 220), (400, 445)], fill=g_dark + (255,), width=3)
        draw.line([(260, 220), (225, 825)], fill=g_light + (160,), width=4)
    else:
        body = [(205, 215), (315, 170), (485, 170), (595, 215), (690, 345), (595, 410), (555, 328), (555, 815), (245, 815), (245, 328), (205, 410), (110, 345)]
        draw.polygon(body, fill=g_rgb + (255,))
        draw.arc([332, 148, 468, 228], start=0, end=180, fill=g_dark + (255,), width=10)
        draw.line([(205, 215), (315, 170)], fill=g_dark + (180,), width=3)
        draw.line([(595, 215), (485, 170)], fill=g_dark + (180,), width=3)
        draw.line([(320, 240), (310, 790)], fill=g_light + (90,), width=12)
        draw.line([(480, 240), (490, 790)], fill=g_dark + (55,), width=12)

    gx1, gy1, gx2, gy2 = (295, 330, 505, 480) if is_back else (320, 310, 480, 410)
    draw.rounded_rectangle([gx1, gy1, gx2, gy2], radius=10, fill=a_rgb + (255,))
    text_col = (255, 255, 255, 255) if sum(a_rgb) < 550 else (26, 26, 26, 255)
    font = ImageFont.load_default()
    draw.text((gx1 + 22, gy1 + 26), "DRAVEN // 04", fill=text_col, font=font)
    draw.text((gx1 + 22, gy1 + 52), ("ARCHIVE BACK" if is_back else label[:14]).upper(), fill=text_col, font=font)

    if style != "sweatpants":
        draw.rectangle([490, 775, 535, 795], fill=(11, 66, 237, 255))

    Image.alpha_composite(img, garment).convert("RGB").save(path, format="PNG")


def _generate_editorial_banner(path: Path, bg_hex: str, orb1_hex: str, orb2_hex: str, headline: str, sub: str, size=(1600, 900)):
    path.parent.mkdir(parents=True, exist_ok=True)
    w, h = size
    img = _create_studio_backdrop(w, h, bg_hex, orb1_hex)
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    draw.ellipse([int(w * 0.55), int(h * 0.08), int(w * 0.95), int(h * 0.85)], fill=_hex_to_rgb(orb1_hex) + (150,))
    draw.ellipse([int(w * 0.42), int(h * 0.38), int(w * 0.72), int(h * 0.95)], fill=_hex_to_rgb(orb2_hex) + (110,))
    overlay = overlay.filter(ImageFilter.GaussianBlur(radius=65))

    composed = Image.alpha_composite(img.convert("RGBA"), overlay)
    gdraw = ImageDraw.Draw(composed)
    for gx in range(80, w, 160):
        gdraw.line([(gx, 0), (gx, h)], fill=(255, 255, 255, 16), width=1)
    for gy in range(80, h, 160):
        gdraw.line([(0, gy), (w, gy)], fill=(255, 255, 255, 16), width=1)

    font = ImageFont.load_default()
    gdraw.text((80, h - 90), f"{headline}  |  {sub}", fill=(255, 255, 255, 180), font=font)
    composed.convert("RGB").save(path, format="PNG")


class Command(BaseCommand):
    help = "Seed DRAVEN collections, products, local studio images, and demo admin user."

    def handle(self, *args, **options):
        static_img_dir = Path(settings.BASE_DIR) / "static" / "images"
        media_prod_dir = Path(settings.MEDIA_ROOT) / "products"

        _generate_editorial_banner(static_img_dir / "hero-banner.png", "#0E0E10", "#0B42ED", "#A8D8EA", "DRAVEN DROP 04", "CONCRETE CULTURE")
        _generate_editorial_banner(static_img_dir / "brand-story.png", "#141418", "#0B42ED", "#FF6B35", "240-420 GSM", "COMBED COTTON", size=(1200, 900))
        _generate_editorial_banner(static_img_dir / "lookbook-1.png", "#18181B", "#0B42ED", "#87CEEB", "LOOK 01", "COBALT PUFF TEE + WIDE FLEECE", size=(1000, 1200))
        _generate_editorial_banner(static_img_dir / "lookbook-2.png", "#111113", "#FF6B35", "#0B42ED", "LOOK 02", "420 GSM SKYLINE HOODIE + CARGOS", size=(1000, 1200))

        collections_data = [
            ("Drop 04: Concrete", "drop-04-concrete", "Limited heavyweight capsule inspired by urban brutalism.", 1),
            ("Heavyweight Tees", "heavyweight-tees", "240 GSM drop-shoulder boxy tees with puff prints.", 2),
            ("Essential Hoodies", "essential-hoodies", "420 GSM French terry hoodies built for structure.", 3),
            ("Street Bottoms", "street-bottoms", "Relaxed cargos and heavyweight fleece sweatpants.", 4),
        ]
        col_map = {}
        for name, slug, desc, order in collections_data:
            col, _ = Collection.objects.update_or_create(
                slug=slug,
                defaults={"name": name, "description": desc, "is_featured": True, "display_order": order},
            )
            col_map[slug] = col

        products_data = [
            {
                "title": "DRAVEN Cobalt Puff Oversized Tee",
                "slug": "elvn-cobalt-puff-oversized-tee",
                "description": "Boxy drop-shoulder tee in 240 GSM combed cotton featuring high-density electric blue puff print across the chest and back.",
                "price": 1799,
                "original_price": 2299,
                "category": "tees",
                "colors": [{"name": "Off-White", "hex": "#FAF9F6"}, {"name": "Jet Black", "hex": "#000000"}],
                "bg": "#EAEAEA",
                "garment": "#FAF9F6",
                "accent": "#0B42ED",
                "style": "tee",
                "is_new_arrival": True,
                "is_best_seller": True,
                "badge_text": "DROP 04",
                "badge_color": "#0B42ED",
                "stock": 32,
                "cols": ["drop-04-concrete", "heavyweight-tees"],
            },
            {
                "title": "Concrete Acid-Wash Heavy Tee",
                "slug": "concrete-acid-wash-heavy-tee",
                "description": "Enzyme-washed charcoal 260 GSM tee with distressed neck ribbing and tonal back graphic.",
                "price": 1899,
                "original_price": None,
                "category": "tees",
                "colors": [{"name": "Jet Black", "hex": "#1A1A1A"}, {"name": "Ice Blue", "hex": "#A8D8EA"}],
                "bg": "#E5E5E5",
                "garment": "#1F1F23",
                "accent": "#A8D8EA",
                "style": "tee",
                "is_new_arrival": True,
                "is_best_seller": False,
                "badge_text": "NEW",
                "badge_color": "#0B42ED",
                "stock": 24,
                "cols": ["drop-04-concrete", "heavyweight-tees"],
            },
            {
                "title": "Solar Flare Graphic Boxy Tee",
                "slug": "solar-flare-graphic-boxy-tee",
                "description": "Statement streetwear tee with vibrant orange back artwork on ultra-soft 240 GSM jersey.",
                "price": 1599,
                "original_price": 1999,
                "category": "tees",
                "colors": [{"name": "Off-White", "hex": "#FAF9F6"}, {"name": "Orange", "hex": "#FF6B35"}],
                "bg": "#ECECEC",
                "garment": "#18181B",
                "accent": "#FF6B35",
                "style": "tee",
                "is_new_arrival": True,
                "is_best_seller": True,
                "badge_text": "BEST SELLER",
                "badge_color": "#FF6B35",
                "stock": 18,
                "cols": ["heavyweight-tees"],
            },
            {
                "title": "Skyline 420 GSM Heavy Hoodie",
                "slug": "skyline-420-gsm-heavy-hoodie",
                "description": "Double-lined hood, no-drawstring minimalist collar, and 420 GSM loop-back French terry.",
                "price": 3499,
                "original_price": 4199,
                "category": "hoodies",
                "colors": [{"name": "Jet Black", "hex": "#000000"}, {"name": "Cobalt Blue", "hex": "#0B42ED"}],
                "bg": "#E8E8E8",
                "garment": "#1A1A1E",
                "accent": "#0B42ED",
                "style": "hoodie",
                "is_new_arrival": True,
                "is_best_seller": True,
                "badge_text": "420 GSM",
                "badge_color": "#0B42ED",
                "stock": 15,
                "cols": ["drop-04-concrete", "essential-hoodies"],
            },
            {
                "title": "Ice Drift Zip-Through Hoodie",
                "slug": "ice-drift-zip-through-hoodie",
                "description": "Cropped boxy zip hoodie in ice blue wash with heavy-gauge metal zipper and kangaroo pockets.",
                "price": 3699,
                "original_price": None,
                "category": "hoodies",
                "colors": [{"name": "Ice Blue", "hex": "#A8D8EA"}, {"name": "Sky Blue", "hex": "#87CEEB"}],
                "bg": "#EAEAEA",
                "garment": "#A8D8EA",
                "accent": "#0B42ED",
                "style": "hoodie",
                "is_new_arrival": True,
                "is_best_seller": False,
                "badge_text": "LIMITED",
                "badge_color": "#1A1A1A",
                "stock": 8,
                "cols": ["essential-hoodies"],
            },
            {
                "title": "Studio Fleece Wide Sweatpants",
                "slug": "studio-fleece-wide-sweatpants",
                "description": "Open-hem wide-leg sweatpants in 380 GSM fleece with concealed drawcord and tonal embroidery.",
                "price": 2699,
                "original_price": 3199,
                "category": "sweatpants",
                "colors": [{"name": "Jet Black", "hex": "#000000"}, {"name": "Off-White", "hex": "#FAF9F6"}],
                "bg": "#EBEBEB",
                "garment": "#1A1A1A",
                "accent": "#FF6B35",
                "style": "sweatpants",
                "is_new_arrival": False,
                "is_best_seller": True,
                "badge_text": "RESTOCKED",
                "badge_color": "#10B981",
                "stock": 22,
                "cols": ["street-bottoms"],
            },
            {
                "title": "Utility Cargo Track Pants",
                "slug": "utility-cargo-track-pants",
                "description": "Relaxed-fit ripstop & fleece hybrid cargos with articulated knees and ankle bungee toggles.",
                "price": 2999,
                "original_price": None,
                "category": "sweatpants",
                "colors": [{"name": "Jet Black", "hex": "#1A1A1A"}, {"name": "Sky Blue", "hex": "#87CEEB"}],
                "bg": "#E6E6E6",
                "garment": "#2A2A2E",
                "accent": "#87CEEB",
                "style": "sweatpants",
                "is_new_arrival": True,
                "is_best_seller": True,
                "badge_text": "NEW",
                "badge_color": "#0B42ED",
                "stock": 19,
                "cols": ["drop-04-concrete", "street-bottoms"],
            },
            {
                "title": "DRAVEN Essential Core Tee",
                "slug": "elvn-essential-core-tee",
                "description": "Clean everyday 240 GSM oversized blank with subtle woven DRAVEN hem tab.",
                "price": 1299,
                "original_price": 1499,
                "category": "tees",
                "colors": [{"name": "Off-White", "hex": "#FAF9F6"}, {"name": "Jet Black", "hex": "#000000"}, {"name": "Sky Blue", "hex": "#87CEEB"}],
                "bg": "#EDEDED",
                "garment": "#0B42ED",
                "accent": "#FAF9F6",
                "style": "tee",
                "is_new_arrival": False,
                "is_best_seller": True,
                "badge_text": "CORE",
                "badge_color": "#1A1A1A",
                "stock": 40,
                "cols": ["heavyweight-tees"],
            },
        ]

        for p_data in products_data:
            primary_rel = f"products/{p_data['slug']}-1.png"
            secondary_rel = f"products/{p_data['slug']}-2.png"
            _generate_garment_png(media_prod_dir / f"{p_data['slug']}-1.png", p_data["bg"], p_data["garment"], p_data["accent"], p_data["title"], p_data["style"], is_back=False)
            _generate_garment_png(media_prod_dir / f"{p_data['slug']}-2.png", "#DFDFDF", p_data["garment"], p_data["accent"], p_data["title"], p_data["style"], is_back=True)

            product, _ = Product.objects.update_or_create(
                slug=p_data["slug"],
                defaults={
                    "title": p_data["title"],
                    "description": p_data["description"],
                    "price": p_data["price"],
                    "original_price": p_data["original_price"],
                    "category": p_data["category"],
                    "sizes": ["XS", "S", "M", "L", "XL", "XXL"],
                    "colors": p_data["colors"],
                    "image": primary_rel,
                    "secondary_image": secondary_rel,
                    "stock": p_data["stock"],
                    "is_active": True,
                    "is_new_arrival": p_data["is_new_arrival"],
                    "is_best_seller": p_data["is_best_seller"],
                    "badge_text": p_data["badge_text"],
                    "badge_color": p_data["badge_color"],
                },
            )
            product.collections.set([col_map[c] for c in p_data["cols"]])

        User = get_user_model()
        if not User.objects.filter(username="admin").exists():
            User.objects.create_superuser("admin", "admin@draven.in", "admin123")
            self.stdout.write(self.style.SUCCESS("Created superuser: admin / admin123"))

        self.stdout.write(self.style.SUCCESS(f"Seeded {len(collections_data)} collections and {len(products_data)} products."))
