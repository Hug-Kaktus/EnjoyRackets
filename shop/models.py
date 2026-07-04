from django.db import models
from django.urls import reverse
from parler.models import TranslatableModel, TranslatedFields


class Manufacturer(models.Model):
    name = models.CharField(max_length=255)
    image = models.ImageField(upload_to='manufacturers/')


class Category(TranslatableModel):
    translations = TranslatedFields(
        name=models.CharField(max_length=128),
    )

    slug = models.SlugField(unique=True)
    parent = models.ForeignKey(
        "self",
        null=True,
        blank=True,
        on_delete=models.CASCADE,
        related_name="child_categories",
    )
    image = models.ImageField(upload_to="categories/")

    def get_absolute_url(self):
        return reverse("category", kwargs={"slug": self.slug})


class Product(TranslatableModel):
    translations = TranslatedFields(
        name=models.CharField(max_length=255),
        description=models.TextField(),
    )
    slug = models.SlugField(unique=True)
    article = models.IntegerField(unique=True)
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name="items")
    manufacturer = models.ForeignKey(Manufacturer, on_delete=models.CASCADE, related_name="products")
    price = models.IntegerField()
    sale = models.IntegerField()
    fake_sale = models.IntegerField()
    available = models.BooleanField(default=True)
    image = models.ImageField(upload_to='products/')

    def get_absolute_url(self):
        return reverse("category", kwargs={"slug": self.slug})


class Property(TranslatableModel):
    translations = TranslatedFields(
        name=models.CharField(max_length=255)
    )


class PropertyValue(TranslatableModel):
    translations = TranslatedFields(
        name=models.CharField(max_length=128)
    )
    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name="values")


class ProductProperty(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="properties")
    value = models.ForeignKey(PropertyValue, on_delete=models.CASCADE)


class ProductImage(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="images")
    image = models.ImageField(upload_to='products/')


class Client(models.Model):
    class Language(models.TextChoices):
        UK = "uk", "uk"
        EN = "en", "en"

    first_name = models.CharField(max_length=128)
    last_name = models.CharField(max_length=128)
    language = models.CharField(choices=Language.choices, default=Language.UK, max_length=2)
    phone = models.CharField(max_length=13)
    email = models.EmailField()
    watchlist = models.ManyToManyField(Product)
    # default_np_office = models.CharField(max_length=255)


class Order(models.Model):
    class OrderStatus(models.TextChoices):
        ACCEPTED = "accepted", "Accepted"
        COMPLETED = "completed", "Completed"
        CANCELLED = "cancelled", "Cancelled"

    items = models.ManyToManyField(Product, related_name="orders")
    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name="orders")
    status = models.CharField(choices=OrderStatus.choices, default=OrderStatus.ACCEPTED)
    paid = models.BooleanField()
    shippment = models.CharField(max_length=255)
    date_of_placement = models.DateTimeField()
    date_of_completion = models.DateTimeField()


class Review(models.Model):
    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name="reviews")
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="reviews")
    stars = models.IntegerField()
    content = models.TextField()
    created_at = models.DateTimeField()
