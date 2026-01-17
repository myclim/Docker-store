from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models
from django.urls import reverse
from django.utils.text import slugify
from django.core.exceptions import ValidationError

from user.models import User


class Category(models.Model):
    name = models.CharField(max_length=150, unique=True, verbose_name="Name")
    slug = models.SlugField(max_length=200, blank=True, unique=True, verbose_name="URL")

    class Meta:
        db_table = "category"
        verbose_name = "Category"
        verbose_name_plural = "Categories"
        ordering = ["name"]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Product(models.Model):
    name = models.CharField(max_length=300, unique=True, verbose_name="Name")
    slug = models.SlugField(max_length=350, blank=True, unique=True, verbose_name="URL")
    user = models.ForeignKey(
        to=User, on_delete=models.CASCADE, related_name="products", verbose_name="User"
    )

    category = models.ForeignKey(
        to=Category,
        on_delete=models.CASCADE,
        related_name="products",
        verbose_name="Category",
    )

    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        verbose_name="Price",
    )
    discount = models.PositiveIntegerField(
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(99)],
        verbose_name="Discount (%)",
    )
    quantity = models.PositiveIntegerField(default=0, verbose_name="Quantity")
    description = models.TextField(blank=True, null=True, verbose_name="Description")
    is_active = models.BooleanField(default=True, verbose_name="Active")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Created at")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Updated at")

    class Meta:
        db_table = "product"
        verbose_name = "Product"
        verbose_name_plural = "Products"
        ordering = ["-created_at", "name"]
        indexes = [
            models.Index(fields=["slug"]),
            models.Index(fields=["price"]),
        ]

    def __str__(self):
        return f"{self.category.name}-{self.name}"

    def get_absolute_url(self):
        return reverse("product:detail", kwargs={"slug": self.slug})

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)

        if self.quantity <= 0:
            self.is_active = False

        super().save(*args, **kwargs)

    def clean(self):
        if self.price < 0:
            raise ValidationError({"price": "Цена не может быть отрицательной"})

        if self.discount >= 90:
            raise ValidationError({"discount": "Скидка не может превышать 90%"})

    @property
    def main_image(self):
        try:
            return self.images.get(is_main=True)
        except:
            return self.images.first()

    @property
    def get_price(self):
        return round(self.price - (self.price / 100 * self.discount), 2)

    @property
    def is_stock(self):
        return self.quantity > 0

    @property
    def is_available(self):
        return self.is_active and self.is_stock


class ProductImage(models.Model):
    product = models.ForeignKey(
        to=Product,
        on_delete=models.CASCADE,
        related_name="images",
        verbose_name="Product",
    )

    image = models.ImageField(
        upload_to="products/images/", blank=True, null=True, verbose_name="Image"
    )
    is_main = models.BooleanField(default=False, verbose_name="Main image")

    class Meta:
        verbose_name = "Изображение товара"
        verbose_name_plural = "Изображения товаров"

    def __str__(self):
        return f"Изображение для {self.product.name}"

    def clean(self):
        if not self.pk:
            if self.product.images.count() >= 5:
                raise ValidationError(
                    {"image": "Максимальное количество изображений - 5"}
                )

        if self.is_main:
            other_main_images = self.product.images.filter(is_main=True).exclude(
                pk=self.pk
            )

            if other_main_images.exists():
                other_main_images.update(is_main=False)

    def save(self, *args, **kwargs):
        if not self.pk and not self.product.images.exists() and not self.is_main:
            self.is_main = True

        self.clean()
        super().save(*args, **kwargs)


class FavoriteModel(models.Model):
    user = models.ForeignKey(
        to=User, on_delete=models.CASCADE, related_name="favorites", verbose_name="user"
    )
    product = models.ForeignKey(
        to=Product,
        on_delete=models.CASCADE,
        related_name="favorites",
        verbose_name="favorite",
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["user", "product"], name="unique_user_product_favorite"
            )
        ]

    def __str__(self):
        return f"{self.user.username} - {self.product.name}"
