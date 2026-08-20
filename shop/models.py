import os
from io import BytesIO
from django.core.files.base import ContentFile
from PIL import Image

from django.db import models
from django.urls import reverse
from django.utils.translation import get_language, gettext_lazy as _
from parler.models import TranslatableModel, TranslatedFields


class Manufacturer(models.Model):
    name = models.CharField(max_length=255, verbose_name=_("Name"))
    image = models.ImageField(upload_to='manufacturers/', verbose_name=_("Image"))

    class Meta:
        verbose_name = _("Manufacturer")
        verbose_name_plural = _("Manufacturers")

    def __str__(self):
        return self.name


class Category(TranslatableModel):
    translations = TranslatedFields(
        name=models.CharField(max_length=128, verbose_name=_("Name")),
    )

    parent = models.ForeignKey(
        "self",
        null=True,
        blank=True,
        on_delete=models.CASCADE,
        related_name="child_categories",
        verbose_name=(_("Parent"))
    )
    image = models.ImageField(upload_to="categories/", verbose_name=_("Image"))
    slug = models.SlugField(unique=True)
    sorting_order = models.PositiveIntegerField(default=0, verbose_name=_("Sorting order"))

    class Meta:
        verbose_name = _("Category")
        verbose_name_plural = _("Categories")

    def __str__(self):
        return " > ".join(self.get_path())

    def save(self, *args, **kwargs):
        is_new_file = self.pk is None

        if self.pk:
            orig = Category.objects.get(pk=self.pk)
            if orig.image != self.image:
                is_new_file = True

        if is_new_file and self.image:
            img = Image.open(self.image)

            if img.mode not in ("RGB", "RGBA"):
                img = img.convert("RGB")

            base_name = os.path.splitext(
                os.path.basename(self.image.name)
            )[0]

            avif_io = BytesIO()
            img.save(avif_io, format="AVIF", quality=65)

            self.image.file = ContentFile(avif_io.getvalue())
            self.image.name = f"{base_name}.avif"

        super().save(*args, **kwargs)

    def get_path(self):
        if self.parent:
            return self.parent.get_path() + [self.get_name()]
        return [self.get_name()]

    def get_name(self):
        return self.safe_translation_getter("name", any_language=True) or self.slug

    def get_absolute_url(self):
        category_path = ""
        current_parent = self.parent
        parents_list = []
        while current_parent:
            parents_list.append(current_parent)
            current_parent = current_parent.parent

        for p in parents_list[::-1]:
            category_path += '/' + p.slug
        category_path += '/' + self.slug

        return reverse("category", kwargs={"category_path": category_path[1:]})


class Product(TranslatableModel):
    translations = TranslatedFields(
        name=models.CharField(max_length=255, verbose_name=_("Name")),
        description=models.TextField(verbose_name=_("Description")),
    )
    article = models.CharField(max_length=16, unique=True, verbose_name=_("Article"))
    category = models.ForeignKey(Category,
                                 on_delete=models.CASCADE,
                                 related_name="items",
                                 verbose_name=_("Category"))
    manufacturer = models.ForeignKey(Manufacturer,
                                     on_delete=models.CASCADE,
                                     related_name="products",
                                     verbose_name=_("Manufacturer"))
    price = models.IntegerField(verbose_name=_("Price"))
    discount = models.PositiveIntegerField(default=0, verbose_name=_("Discount"))
    fake_discount = models.PositiveIntegerField(default=0, verbose_name=_("Fake discount"))
    available = models.BooleanField(default=True, verbose_name=_("Available"))
    slug = models.SlugField(unique=True)
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("Created at"))

    class Meta:
        verbose_name = _("Product")
        verbose_name_plural = _("Products")

    def __str__(self):
        return self.safe_translation_getter("name", any_language=True) or self.slug

    def get_absolute_url(self):
        category_path = ""
        current_parent = self.category
        parents_list = []
        while current_parent:
            parents_list.append(current_parent)
            current_parent = current_parent.parent

        for p in parents_list[::-1]:
            category_path += '/' + p.slug
        category_path += '/' + self.slug
        return reverse("product", kwargs={"category_path": category_path[1:], "slug": self.slug})


class Property(TranslatableModel):
    translations = TranslatedFields(
        name=models.CharField(max_length=255, verbose_name=_("Name"))
    )

    class Meta:
        verbose_name = _("Property")
        verbose_name_plural = _("Properties")

    def __str__(self):
        return self.safe_translation_getter("name", any_language=True)


class PropertyValue(TranslatableModel):
    translations = TranslatedFields(
        name=models.CharField(max_length=128, verbose_name=_("Name"))
    )
    property = models.ForeignKey(Property,
                                 on_delete=models.CASCADE,
                                 related_name="values",
                                 verbose_name=_("Property"))

    class Meta:
        verbose_name = _("Property Value")
        verbose_name_plural = _("Property Values")

    def __str__(self):
        return self.property.safe_translation_getter("name", any_language=True) + ': ' +\
               self.safe_translation_getter("name", any_language=True)


class ProductProperty(models.Model):
    product = models.ForeignKey(Product,
                                on_delete=models.CASCADE,
                                related_name="properties",
                                verbose_name=_("Product"))
    value = models.ForeignKey(PropertyValue,
                              on_delete=models.CASCADE,
                              verbose_name=_("Value"))

    class Meta:
        verbose_name = _("Product Property")
        verbose_name_plural = _("Product Properties")

    def __str__(self):
        language = get_language() or "en"
        return self.product.safe_translation_getter("name", language_code=language) +\
            ': ' + self.value.property.safe_translation_getter("name", language_code=language) +\
            ' = ' + self.value.safe_translation_getter("name", language_code=language)


class ProductImage(models.Model):
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name="images",
        verbose_name=_("Product")
    )
    image = models.ImageField(upload_to="products/", verbose_name=_("Image"))
    order = models.PositiveIntegerField(default=0, verbose_name=_("Order"))

    def save(self, *args, **kwargs):
        is_new_file = self.pk is None

        if self.pk:
            orig = ProductImage.objects.get(pk=self.pk)
            if orig.image != self.image:
                is_new_file = True

        if is_new_file and self.image:
            img = Image.open(self.image)

            if img.mode not in ("RGB", "RGBA"):
                img = img.convert("RGB")

            base_name = os.path.splitext(
                os.path.basename(self.image.name)
            )[0]

            avif_io = BytesIO()
            img.save(avif_io, format="AVIF", quality=65)

            self.image.file = ContentFile(avif_io.getvalue())
            self.image.name = f"{base_name}.avif"

        super().save(*args, **kwargs)

    def __str__(self):
        return self.product.name + " #" + str(self.order)

    class Meta:
        verbose_name = _("Product Image")
        verbose_name_plural = _("Product Images")
        ordering = ["order"]
        constraints = [
            models.UniqueConstraint(
                fields=["product", "order"],
                name="unique_product_image_order",
            )
        ]


class Option(TranslatableModel):
    translations = TranslatedFields(
        name=models.CharField(max_length=255, verbose_name=_("Name"))
    )

    def __str__(self):
        return self.safe_translation_getter("name", any_language=True)

    class Meta:
        verbose_name = _("Option")
        verbose_name_plural = _("Options")


class OptionValue(TranslatableModel):
    translations = TranslatedFields(
        name=models.CharField(max_length=128, unique=True, verbose_name=_("Name"))
    )
    option = models.ForeignKey(Option,
                               on_delete=models.CASCADE,
                               related_name="values",
                               verbose_name=_("Option"))
    color = models.CharField(max_length=18, null=True, blank=True, verbose_name=_("Color"))

    def __str__(self):
        return self.option.safe_translation_getter("name", any_language=True) + ': ' +\
               self.safe_translation_getter("name", any_language=True)

    class Meta:
        verbose_name = _("Option Value")
        verbose_name_plural = _("Option Values")


class ProductOption(models.Model):
    product = models.ForeignKey(Product,
                                on_delete=models.CASCADE,
                                related_name="options",
                                verbose_name=_("Product"))
    value = models.ForeignKey(OptionValue,
                              on_delete=models.CASCADE,
                              verbose_name=_("Value"))
    is_available = models.BooleanField(default=True, verbose_name=_("Available"))
    associated_image = models.ForeignKey(
        ProductImage,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="option_associations",
        verbose_name=_("Associated image")
    )

    def __str__(self):
        return self.product.safe_translation_getter("name", any_language=True) +\
               ' ' + self.value.safe_translation_getter("name", any_language=True)

    class Meta:
        verbose_name = _("Product Option")
        verbose_name_plural = _("Product Options")
        constraints = [
            models.UniqueConstraint(
                fields=["product", "value"],
                name="unique_product_option_value",
            )
        ]


class Client(models.Model):
    class Language(models.TextChoices):
        UK = "uk", "uk"
        EN = "en", "en"

    first_name = models.CharField(max_length=128, verbose_name=_("First name"))
    last_name = models.CharField(max_length=128, verbose_name=(_("Last name")))
    language = models.CharField(choices=Language.choices, default=Language.UK, max_length=2, verbose_name=_("Language"))
    phone = models.CharField(max_length=13, verbose_name=_("Phone"))
    email = models.EmailField(verbose_name=_("Email"))
    watchlist = models.ManyToManyField(Product, verbose_name=_("Watchlist"))
    # default_nova_poshta_office = models.CharField(max_length=255, verbose_name=_("Default Nova Poshta office"))

    def __str__(self):
        return self.first_name + " " + self.last_name

    class Meta:
        verbose_name = _("Client")
        verbose_name_plural = _("Clients")


class Order(models.Model):
    class OrderStatus(models.TextChoices):
        ACCEPTED = "accepted", _("Accepted")
        COMPLETED = "completed", _("Completed")
        CANCELLED = "cancelled", _("Cancelled")

    items = models.ManyToManyField(Product,
                                   related_name="orders",
                                   verbose_name=_("Items"))
    client = models.ForeignKey(Client,
                               on_delete=models.CASCADE,
                               related_name="orders",
                               verbose_name=_("Client"))
    status = models.CharField(choices=OrderStatus.choices,
                              default=OrderStatus.ACCEPTED,
                              verbose_name=_("Status"))
    paid = models.BooleanField(verbose_name=_("Paid"))
    shipment = models.CharField(max_length=255, verbose_name=_("Shipment"))
    date_of_placement = models.DateTimeField(verbose_name=_("Date of placement"))
    date_of_completion = models.DateTimeField(verbose_name=_("Date of completion"))

    class Meta:
        verbose_name = _("Order")
        verbose_name_plural = _("Orders")


class Review(models.Model):
    client = models.ForeignKey(Client,
                               on_delete=models.CASCADE,
                               related_name="reviews",
                               verbose_name=_("Client"))
    product = models.ForeignKey(Product,
                                on_delete=models.CASCADE,
                                related_name="reviews",
                                verbose_name=_("Product"))
    stars = models.PositiveIntegerField(verbose_name=_("Stars"))
    content = models.TextField(verbose_name=_("Content"))
    created_at = models.DateTimeField(verbose_name=_("Created at"))

    def __str__(self):
        return self.client.first_name + " " + self.client.last_name +\
                " about " + self.product.name + " at " + self.created_at

    class Meta:
        verbose_name = _("Review")
        verbose_name_plural = _("Reviews")
