from django.contrib import admin
from .models import Firma, Product, Transaction, Customer, CustomerTransaction, Sale

@admin.register(Firma)
class FirmaAdmin(admin.ModelAdmin):
    list_display = ("name", "address", "phone", "balance")
    search_fields = ("name", "address", "phone")
    list_filter = ("balance",)
    ordering = ("name",)
    list_per_page = 20

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'company', 'purchase_price', 'sale_price', 'quantity', 'created_at')
    list_filter = ('company',)
    search_fields = ('name',)


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ("firm", "type", "amount", "created_at", "note_display")
    list_filter = ("type", "created_at", "firm")
    search_fields = ("firm__name", "note")
    ordering = ("-created_at",)
    list_per_page = 30

    def note_display(self, obj):
        return (obj.note[:40] + "...") if obj.note and len(obj.note) > 40 else obj.note
    note_display.short_description = "Izoh"


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ('name', 'phone', 'balance', 'address')
    search_fields = ('name', 'phone')
    list_filter = ('balance',)
    ordering = ('name',)
    readonly_fields = ('balance',)

    fieldsets = (
        ("Asosiy ma'lumotlar", {
            'fields': ('name', 'phone', 'address')
        }),
        ("Hisob holati", {
            'fields': ('balance',),
            'classes': ('collapse',)
        }),
    )

    def get_queryset(self, request):
        """Qarzdorlikni tartiblash"""
        qs = super().get_queryset(request)
        return qs.order_by('-balance')


@admin.register(CustomerTransaction)
class CustomerTransactionAdmin(admin.ModelAdmin):
    list_display = ('customer', 'amount', 'created_at', 'note')
    list_filter = ('customer', 'created_at')
    search_fields = ('customer__name', 'note')
    date_hierarchy = 'created_at'
    ordering = ('-created_at',)

    fieldsets = (
        (None, {
            'fields': ('customer', 'amount', 'note')
        }),
        ('Qo‘shimcha ma’lumot', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
    readonly_fields = ('created_at',)

    def save_model(self, request, obj, form, change):
        """
        Admin orqali yangi tranzaksiya yaratilsa — balansni avtomatik yangilaydi.
        """
        is_new = not change
        if is_new:
            if obj.transaction_type == 'payment':
                obj.customer.balance -= obj.amount
            elif obj.transaction_type == 'debt':
                obj.customer.balance += obj.amount
            obj.customer.save()
        super().save_model(request, obj, form, change)


@admin.register(Sale)
class SaleAdmin(admin.ModelAdmin):
    list_display = ('customer', 'product', 'quantity', 'payment_type', 'total_price', 'created_at')
    list_filter = ('payment_type', 'created_at')
    search_fields = ('customer__name', 'product__name')
    date_hierarchy = 'created_at'
    readonly_fields = ('total_price', 'created_at')
