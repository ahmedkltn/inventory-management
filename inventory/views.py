from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse_lazy
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView, TemplateView
from django.contrib import messages
from django.db.models import Sum, F

from .models import Product, Supplier, Category, PurchaseOrder, SaleOrder, Customer
from .forms import ProductForm, PurchaseItemFormSet, SaleItemFormSet

class DashboardView(TemplateView):
    template_name = "inventory/dashboard.html"
    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["products_count"] = Product.objects.count()
        ctx["total_stock"] = Product.objects.aggregate(total=Sum("stock"))["total"] or 0
        ctx["low_stock"] = Product.objects.filter(stock__lte=F("reorder_level"))
        ctx["recent_purchases"] = PurchaseOrder.objects.order_by("-created_at")[:5]
        ctx["recent_sales"] = SaleOrder.objects.order_by("-created_at")[:5]
        return ctx

class ProductListView(ListView):
    model = Product
    template_name = "inventory/product_list.html"
    paginate_by = 20

class ProductDetailView(DetailView):
    model = Product
    template_name = "inventory/product_detail.html"

class ProductCreateView(CreateView):
    model = Product
    form_class = ProductForm
    template_name = "inventory/form.html"
    success_url = reverse_lazy("inventory:product_list")

class ProductUpdateView(UpdateView):
    model = Product
    form_class = ProductForm
    template_name = "inventory/form.html"
    success_url = reverse_lazy("inventory:product_list")

class ProductDeleteView(DeleteView):
    model = Product
    template_name = "inventory/confirm_delete.html"
    success_url = reverse_lazy("inventory:product_list")

class SupplierListView(ListView):
    model = Supplier
    template_name = "inventory/supplier_list.html"

class SupplierCreateView(CreateView):
    model = Supplier
    fields = ["name","email","phone"]
    template_name = "inventory/form.html"
    success_url = reverse_lazy("inventory:supplier_list")

class SupplierUpdateView(UpdateView):
    model = Supplier
    fields = ["name","email","phone"]
    template_name = "inventory/form.html"
    success_url = reverse_lazy("inventory:supplier_list")

class SupplierDeleteView(DeleteView):
    model = Supplier
    template_name = "inventory/confirm_delete.html"
    success_url = reverse_lazy("inventory:supplier_list")

class CategoryListView(ListView):
    model = Category
    template_name = "inventory/category_list.html"

class CategoryCreateView(CreateView):
    model = Category
    fields = ["name"]
    template_name = "inventory/form.html"
    success_url = reverse_lazy("inventory:category_list")

class CategoryUpdateView(UpdateView):
    model = Category
    fields = ["name"]
    template_name = "inventory/form.html"
    success_url = reverse_lazy("inventory:category_list")

class CategoryDeleteView(DeleteView):
    model = Category
    template_name = "inventory/confirm_delete.html"
    success_url = reverse_lazy("inventory:category_list")

class PurchaseListView(ListView):
    model = PurchaseOrder
    template_name = "inventory/purchase_list.html"
    ordering = ["-created_at"]

def purchase_create(request):
    po = PurchaseOrder()
    if request.method == "POST":
        po.supplier_id = request.POST.get("supplier")
        po.save()
        formset = PurchaseItemFormSet(request.POST, instance=po)
        if formset.is_valid():
            formset.save()
            messages.success(request, "Purchase order created.")
            return redirect("inventory:purchase_update", pk=po.pk)
    else:
        formset = PurchaseItemFormSet(instance=po)
    suppliers = Supplier.objects.all()
    return render(request, "inventory/purchase_form.html", {"po": po, "formset": formset, "suppliers": suppliers})

def purchase_update(request, pk):
    po = get_object_or_404(PurchaseOrder, pk=pk)
    if request.method == "POST":
        po.supplier_id = request.POST.get("supplier")
        po.status = request.POST.get("status", po.status)
        po.save()
        formset = PurchaseItemFormSet(request.POST, instance=po)
        if formset.is_valid():
            formset.save()
            messages.success(request, "Purchase order updated.")
            return redirect("inventory:purchase_update", pk=pk)
    else:
        formset = PurchaseItemFormSet(instance=po)
    suppliers = Supplier.objects.all()
    return render(request, "inventory/purchase_form.html", {"po": po, "formset": formset, "suppliers": suppliers})

class SaleListView(ListView):
    model = SaleOrder
    template_name = "inventory/sale_list.html"
    ordering = ["-created_at"]

def sale_create(request):
    so = SaleOrder()
    if request.method == "POST":
        so.customer_id = request.POST.get("customer")
        so.save()
        formset = SaleItemFormSet(request.POST, instance=so)
        if formset.is_valid():
            formset.save()
            messages.success(request, "Sale order created.")
            return redirect("inventory:sale_update", pk=so.pk)
    else:
        formset = SaleItemFormSet(instance=so)
    customers = Customer.objects.all()
    return render(request, "inventory/sale_form.html", {"so": so, "formset": formset, "customers": customers})

def sale_update(request, pk):
    so = get_object_or_404(SaleOrder, pk=pk)
    if request.method == "POST":
        so.customer_id = request.POST.get("customer")
        so.status = request.POST.get("status", so.status)
        so.save()
        formset = SaleItemFormSet(request.POST, instance=so)
        if formset.is_valid():
            formset.save()
            messages.success(request, "Sale order updated.")
            return redirect("inventory:sale_update", pk=pk)
    else:
        formset = SaleItemFormSet(instance=so)
    customers = Customer.objects.all()
    return render(request, "inventory/sale_form.html", {"so": so, "formset": formset, "customers": customers})