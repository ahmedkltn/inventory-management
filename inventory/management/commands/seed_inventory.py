from django.core.management.base import BaseCommand
from inventory.models import Category, Supplier, Customer, Product, PurchaseOrder, PurchaseItem, SaleOrder, SaleItem

class Command(BaseCommand):
    help = "Seed dummy data for inventory"

    def handle(self, *args, **kwargs):
        cat1, _ = Category.objects.get_or_create(name="Electronics")
        cat2, _ = Category.objects.get_or_create(name="Accessories")
        cat3, _ = Category.objects.get_or_create(name="Home Appliances")

        sup1, _ = Supplier.objects.get_or_create(name="Mytek", defaults={"email": "contact@mytek.tn", "phone": "70123456"})
        sup2, _ = Supplier.objects.get_or_create(name="Tekstore", defaults={"email": "info@tekstore.com", "phone": "71222333"})
        sup3, _ = Supplier.objects.get_or_create(name="Géant", defaults={"email": "geant@supply.com"})

        cust1, _ = Customer.objects.get_or_create(name="Ahmed Klabi", defaults={"email": "ahmed@example.com", "phone": "20111222"})
        cust2, _ = Customer.objects.get_or_create(name="Mariem Ben Salah", defaults={"email": "mariem@example.com"})
        cust3, _ = Customer.objects.get_or_create(name="Company X SARL", defaults={"phone": "71123456"})

        p1, _ = Product.objects.get_or_create(
            sku="CAB-001",
            defaults={"name":"USB-C Cable 1m","category":cat2,"supplier":sup1,"unit_price":9.9,"stock":50,"reorder_level":10}
        )
        p2, _ = Product.objects.get_or_create(
            sku="MOU-101",
            defaults={"name":"Wireless Mouse","category":cat1,"supplier":sup2,"unit_price":29.9,"stock":20,"reorder_level":5}
        )
        p3, _ = Product.objects.get_or_create(
            sku="SPK-210",
            defaults={"name":"Bluetooth Speaker","category":cat1,"supplier":sup1,"unit_price":99.9,"stock":12,"reorder_level":3}
        )
        p4, _ = Product.objects.get_or_create(
            sku="KET-550",
            defaults={"name":"Electric Kettle","category":cat3,"supplier":sup3,"unit_price":49.9,"stock":6,"reorder_level":2}
        )

        po1 = PurchaseOrder.objects.create(supplier=sup1, status="DRAFT")
        PurchaseItem.objects.create(order=po1, product=p1, quantity=40, unit_cost=7.5)
        PurchaseItem.objects.create(order=po1, product=p2, quantity=10, unit_cost=22.0)
        po1.status = "CONFIRMED"; po1.save()

        po2 = PurchaseOrder.objects.create(supplier=sup2, status="DRAFT")
        PurchaseItem.objects.create(order=po2, product=p3, quantity=25, unit_cost=75.0)
        po2.status = "CONFIRMED"; po2.save()

        so1 = SaleOrder.objects.create(customer=cust1, status="DRAFT")
        SaleItem.objects.create(order=so1, product=p1, quantity=3, unit_price=11.9)
        SaleItem.objects.create(order=so1, product=p2, quantity=1, unit_price=34.0)
        so1.status = "CONFIRMED"; so1.save()

        so2 = SaleOrder.objects.create(customer=cust3, status="DRAFT")
        SaleItem.objects.create(order=so2, product=p3, quantity=2, unit_price=129.9)
        so2.status = "CONFIRMED"; so2.save()

        self.stdout.write(self.style.SUCCESS("Seed complete."))