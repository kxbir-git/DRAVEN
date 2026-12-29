"""Product catalog and collection models."""
from django.db import models
from django.urls import reverse
from django.utils.text import slugify

from core.models import TimeStampedModel


class Collection(TimeStampedModel):
    """Curated streetwear collection grouping products."""

    name = models.CharField(max_length=120, unique=True)
    slug = models.SlugField(max_length=140, unique=True, blank=True)
    description = models.TextField(blank=True)
    image = models.ImageField(upload_to="collections/", blank=True, null=True)
    is_featured = models.BooleanField(default=True)
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["display_order", "name"]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("products:collection_detail", kwargs={"slug": self.slug})

    def __str__(self):
        return self.name


class Product(TimeStampedModel):
    """Streetwear product item in the ELVN.TEE catalog."""

    class Category(models.TextChoices):
        TEES = "tees", "Oversized Tees"
        HOODIES = "hoodies", "Heavyweight Hoodies"
        SWEATPANTS = "sweatpants", "Sweatpants & Cargos"
        OUTERWEAR = "outerwear", "Outerwear"
        ACCESSORIES = "accessories", "Accessories"

    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220, unique=True, blank=True)
    description = models.TextField()
    fabric_care = models.TextField(
        blank=True,
        default="100% Combed Ring-Spun Cotton (240 GSM). Machine wash cold inside-out. Do not iron print.",
    )
    price = models.DecimalField(max_digits=10, decimal_places=2)
    original_price = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    category = models.CharField(max_length=32, choices=Category.choices, default=Category.TEES)
    sizes = models.JSONField(default=list, blank=True)
    colors = models.JSONField(default=list, blank=True)
    image = models.ImageField(upload_to="products/", blank=True, null=True)
    secondary_image = models.ImageField(upload_to="products/", blank=True, null=True)
    gallery_images = models.JSONField(default=list, blank=True)
    stock = models.PositiveIntegerField(default=25)
    is_active = models.BooleanField(default=True)
    is_new_arrival = models.BooleanField(default=False)
    is_best_seller = models.BooleanField(default=False)
    badge_text = models.CharField(max_length=32, blank=True)
    badge_color = models.CharField(max_length=16, default="#0B42ED", blank=True)
    collections = models.ManyToManyField(Collection, related_name="products", blank=True)

    class Meta:
        ordering = ["-created_at"]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        if not self.sizes:
            self.sizes = ["XS", "S", "M", "L", "XL", "XXL"]
        if not self.colors:
            self.colors = [{"name": "Jet Black", "hex": "#000000"}]
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("products:product_detail", kwargs={"slug": self.slug})

    @property
    def in_stock(self):
        return self.stock > 0

    @property
    def discount_percentage(self):
        if self.original_price and self.original_price > self.price:
            return int(round(((self.original_price - self.price) / self.original_price) * 100))
        return 0

    @property
    def color_options(self):
        """Normalize color entries to [{'name': ..., 'hex': ...}]."""
        normalized = []
        for c in self.colors or []:
            if isinstance(c, dict):
                normalized.append({"name": c.get("name", "Default"), "hex": c.get("hex", "#1A1A1A")})
            else:
                normalized.append({"name": str(c), "hex": "#1A1A1A"})
        return normalized

    @property
    def primary_image_url(self):
        if self.image:
            return self.image.url
        if self.gallery_images:
            return self.gallery_images[0]
        return "/static/images/placeholder-tee.svg"

    @property
    def secondary_image_url(self):
        if self.secondary_image:
            return self.secondary_image.url
        if self.gallery_images and len(self.gallery_images) > 1:
            return self.gallery_images[1]
        return self.primary_image_url

    @property
    def all_image_urls(self):
        urls = []
        if self.image:
            urls.append(self.image.url)
        if self.secondary_image:
            urls.append(self.secondary_image.url)
        for img in self.gallery_images or []:
            if img not in urls:
                urls.append(img)
        if not urls:
            urls.append("/static/images/placeholder-tee.svg")
        return urls

    def __str__(self):
        return self.title
