from django.db import models

class User(models.Model):
    email      = models.TextField(unique=True)
    is_active  = models.BooleanField(default=True)
    created_at = models.DateTimeField()
    dept       = models.TextField(null=True)
    salary     = models.DecimalField(
        max_digits=10, decimal_places=2, null=True
    )

    class Meta:
        db_table = 'users'
        managed  = False   # tables already exist — don't touch them


class Order(models.Model):
    user       = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='orders'
    )
    total      = models.DecimalField(max_digits=10, decimal_places=2)
    status     = models.TextField(default='pending')
    created_at = models.DateTimeField()

    class Meta:
        db_table = 'orders'
        managed  = False


class Product(models.Model):
    name     = models.TextField()
    category = models.TextField()
    price    = models.DecimalField(max_digits=10, decimal_places=2)
    stock    = models.IntegerField(default=0)

    class Meta:
        db_table = 'products'
        managed  = False


class OrderItem(models.Model):
    order      = models.ForeignKey(
        Order, on_delete=models.CASCADE, related_name='items'
    )
    product    = models.ForeignKey(
        Product, on_delete=models.CASCADE, related_name='order_items'
    )
    quantity   = models.IntegerField()
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        db_table = 'order_items'
        managed  = False


class Category(models.Model):
    name   = models.TextField()
    parent = models.ForeignKey(
        'self',
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='children'
    )

    class Meta:
        db_table = 'categories'
        managed  = False
