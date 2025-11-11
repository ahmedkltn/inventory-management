from django.db import models
from django.utils import timezone
from django.urls import reverse
from django.db.models.signals import post_save
from django.dispatch import receiver

class TimeStamped(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True

class Category(TimeStamped):
    name = models.CharField(max_length=120, unique=True)

    def __str__(self):
        return self.name

class Supplier(TimeStamped):
    name = models.CharField(max_length=150, unique=True)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=40, blank=True)

    def __str__(self):
        return self.name

class Customer(TimeStamped):
    name = models.CharField(max_length=150)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=40, blank=True)
    address = models.TextField(blank=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name

class Product(TimeStamped):
    name = models.CharField(max_length=150)
    sku = models.CharField(max_length=40, unique=True)
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="products")
    supplier = models.ForeignKey(
        Supplier, on_delete=models.SET_NULL, null=True, blank=True, related_name="products"
    )
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    stock = models.IntegerField(default=0)
    reorder_level = models.IntegerField(default=10)
    is_active = models.BooleanField(default=True)

    class Meta:
        unique_together = [("name", "sku")]
        ordering = ["name"]

    def __str__(self):
        return f"{self.sku} — {self.name}"

    def is_low(self):
        return self.stock <= self.reorder_level

    def get_absolute_url(self):
        return reverse("inventory:product_detail", args=[self.pk])

class PurchaseOrder(TimeStamped):
    DRAFT, CONFIRMED = "DRAFT", "CONFIRMED"
    STATUS_CHOICES = [(DRAFT, "Draft"), (CONFIRMED, "Confirmed")]

    supplier = models.ForeignKey(Supplier, on_delete=models.PROTECT, related_name="purchase_orders")
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=DRAFT)
    ordered_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"PO#{self.pk} - {self.supplier} - {self.status}"

    def total_cost(self):
        return sum(i.subtotal() for i in self.items.all())

class PurchaseItem(models.Model):
    order = models.ForeignKey(PurchaseOrder, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField()
    unit_cost = models.DecimalField(max_digits=10, decimal_places=2)

    def subtotal(self):
        return self.unit_cost * self.quantity

class SaleOrder(TimeStamped):
    DRAFT, CONFIRMED = "DRAFT", "CONFIRMED"
    STATUS_CHOICES = [(DRAFT, "Draft"), (CONFIRMED, "Confirmed")]

    customer = models.ForeignKey(Customer, on_delete=models.PROTECT, related_name="orders")
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=DRAFT)
    sold_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"SO#{self.pk} - {self.customer} - {self.status}"

    def total_price(self):
        return sum(i.subtotal() for i in self.items.all())

class SaleItem(models.Model):
    order = models.ForeignKey(SaleOrder, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField()
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)

    def subtotal(self):
        return self.unit_price * self.quantity

class StockMovement(TimeStamped):
    IN, OUT = "IN", "OUT"
    MOVEMENT_CHOICES = [(IN, "In"), (OUT, "Out")]

    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="movements")
    quantity = models.IntegerField()
    movement_type = models.CharField(max_length=3, choices=MOVEMENT_CHOICES)
    reference = models.CharField(max_length=100, blank=True)

    def __str__(self):
        return f"{self.movement_type} {self.quantity} {self.product}"



def apply_movements_for_po(po: PurchaseOrder):
    for it in po.items.select_related("product"):
        StockMovement.objects.create(
            product=it.product,
            quantity=it.quantity,
            movement_type=StockMovement.IN,
            reference=f"PO#{po.pk}",
        )
        it.product.stock = models.F("stock") + it.quantity
        it.product.save(update_fields=["stock"])

def apply_movements_for_so(so: SaleOrder):
    for it in so.items.select_related("product"):
        StockMovement.objects.create(
            product=it.product,
            quantity=it.quantity,
            movement_type=StockMovement.OUT,
            reference=f"SO#{so.pk}",
        )
        it.product.stock = models.F("stock") - it.quantity
        it.product.save(update_fields=["stock"])

@receiver(post_save, sender=PurchaseOrder)
def purchase_confirmed(sender, instance: PurchaseOrder, created, **kwargs):
    if instance.status == PurchaseOrder.CONFIRMED and not created:
        apply_movements_for_po(instance)

@receiver(post_save, sender=SaleOrder)
def sale_confirmed(sender, instance: SaleOrder, created, **kwargs):
    if instance.status == SaleOrder.CONFIRMED and not created:
        apply_movements_for_so(instance)