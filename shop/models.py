from django.db import models


class Property(models.Model):
    name = models.CharField(max_length=255)
    value = models.TextField(choices)


class Category(models.Model):
    name = models.CharField(max_length=128)
    parent = models.ForeignKey(Category, related_name="child_categories")


class Manufacturer(models.Model):
    name = models.CharField(max_length=255)


class Product(models.Model):
    name = models.CharField(max_length=255)
    article = models.IntegerField(unique=True)
    category = models.ForeignKey(Category, related_name="items")
    manufacturer = models.ForeignKey(Manufacturer)
    price = models.IntegerField()
    description = models.TextField()
    properties = models.ManyToManyField(Property, related_name="items")


class ProductImage(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="images")
    image = models.ImageField(upload_to='products/')


class Client(models.Model):
    first_name = models.CharField(max_length=128)
    last_name = models.CharField(max_length=128)
    phone = models.CharField(max_length=13)
    email = models.EmailField()


class Order(models.Model):
    items = models.ManyToManyField(Product, related_name="orders")
    client = models.ForeignKey(Client, related_name="orders")
