from decimal import Decimal
from django.db import models
from django.utils import timezone


class Firma(models.Model):
    name = models.CharField(max_length=200)
    address = models.CharField(max_length=300, blank=True, null=True)
    phone = models.CharField(max_length=20, blank=True, null=True)
    balance = models.DecimalField(max_digits=12, decimal_places=2, default=0)  # bizning qarzimiz

    def __str__(self):
        return self.name


class Transaction(models.Model):
    TRANSACTION_TYPES = [
        ('payment', 'To‘lov (qarzni so‘ndirish)'),
    ]

    firm = models.ForeignKey('Firma', on_delete=models.CASCADE, related_name="transactions")
    type = models.CharField(max_length=20, choices=TRANSACTION_TYPES, default='payment')
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    note = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(default=timezone.now)

    def save(self, *args, **kwargs):
        """Yangi to‘lov bo‘lsa — qarzni kamaytirish"""
        is_new = self.pk is None  # yangi yozuvmi?
        super().save(*args, **kwargs)
        if is_new:
            # Decimal tipda hisoblash
            self.firm.balance = (self.firm.balance or Decimal('0')) + Decimal(self.amount)
            self.firm.save()

    def __str__(self):
        return f"{self.firm.name} - To‘lov: {self.amount} so‘m"


class Product(models.Model):
    """Mahsulotlar modeli"""
    name = models.CharField(max_length=255, verbose_name="Mahsulot nomi")
    company = models.ForeignKey(
        Firma,
        on_delete=models.CASCADE,
        related_name="products",
        verbose_name="Firma"
    )
    purchase_price = models.DecimalField(max_digits=12, decimal_places=2, verbose_name="Xarid narxi")
    sale_price = models.DecimalField(max_digits=12, decimal_places=2, verbose_name="Sotish narxi" )
    quantity = models.PositiveIntegerField(verbose_name="Miqdor")
    created_at = models.DateField(auto_now_add=True, verbose_name="Sana")

    class Meta:
        verbose_name = "Mahsulot"
        verbose_name_plural = "Mahsulotlar"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name} ({self.company.name})"

    def save(self, *args, **kwargs):
        """Yangi mahsulot qo‘shilganda — firmaga qarzni yozish"""
        is_new = self.pk is None  # yangi mahsulotmi?
        super().save(*args, **kwargs)
        if is_new:
            total_cost = self.purchase_price * self.quantity
            self.company.balance = (self.company.balance or Decimal('0')) - total_cost
            self.company.save()
            
            
class Customer(models.Model):
    name = models.CharField(max_length=150, verbose_name="Mijoz ismi")
    phone = models.CharField(max_length=20, blank=True, null=True)
    address = models.CharField(max_length=255, blank=True, null=True)
    balance = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name="Qarzdorlik (so‘m)")

    def __str__(self):
        return f"{self.name}"


class CustomerTransaction(models.Model):
    """Mijoz to‘lovlari (qarzni so‘ndirish)"""
    PAYMENT_TYPES = [
        ('cash', 'Naqd'),
        ('debt', 'Qarzga'),
    ]
    payment_type = models.CharField(max_length=10, choices=PAYMENT_TYPES, default='debt')
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='transactions')
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    note = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(default=timezone.now)

    def save(self, *args, **kwargs):
        is_new = self.pk is None
        super().save(*args, **kwargs)
        if is_new:
            if self.payment_type == 'cash':
                self.customer.save()
            else:
                self.customer.balance -= Decimal(self.amount)
                self.customer.save()


    def __str__(self):
        return f"{self.customer.name} — {self.amount} so‘m (to‘lov)"


class Sale(models.Model):
    PAYMENT_TYPES = [
        ('cash', 'Naqd'),
        ('debt', 'Qarzga'),
    ]

    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='sales')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='sales')
    quantity = models.PositiveIntegerField()
    payment_type = models.CharField(max_length=10, choices=PAYMENT_TYPES, default='cash')
    total_price = models.DecimalField(max_digits=12, decimal_places=2, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        is_new = self.pk is None
        self.total_price = self.product.sale_price * self.quantity
        super().save(*args, **kwargs)
        if is_new:
            # Mahsulot kamayadi
            if self.product.quantity < self.quantity:
                raise ValueError("Mahsulot miqdori yetarli emas!")
            self.product.quantity -= self.quantity
            self.product.save()

            # Agar qarzga bo‘lsa
            if self.payment_type == 'debt':
                self.customer.balance += Decimal(self.total_price)
                self.customer.save()

            else:
                # Naqd to‘lov bo‘lsa — tranzaksiya yoziladi (qarz kamayadi)
                CustomerTransaction.objects.create(
                    customer=self.customer,
                    amount=self.total_price,
                    payment_type = self.payment_type,
                    note=f"Naqd to‘lov orqali {self.product.name} sotib oldi"
                )

    def __str__(self):
        return f"{self.customer.name} — {self.product.name} ({self.quantity} dona)"



class Investor(models.Model):
    STATUS_CHOICES = [
        ('active', 'Faol'),
        ('inactive', 'To‘xtatilgan'),
    ]

    name = models.CharField(
        max_length=150,
        verbose_name="Investor ismi"
    )
    investment = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        verbose_name="Sarmoya summasi (so‘m)"
    )
    profit_percent = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name="Foyda foizi (%)"
    )
    total_value = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        verbose_name="Umumiy qiymat (so‘m)"
    )
    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default='active',
        verbose_name="Holati"
    )
    created_at = models.DateField(
        auto_now_add=True,
        verbose_name="Qo‘shilgan sana"
    )

    class Meta:
        verbose_name = "Investor"
        verbose_name_plural = "Investorlar"
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} — {self.investment:,.0f} so‘m"

    def save(self, *args, **kwargs):
        """Foyda foizidan kelib chiqib umumiy qiymatni avtomatik hisoblaydi"""
        if self.profit_percent:
            self.total_value = self.investment * (1 + self.profit_percent / 100)
        else:
            self.total_value = self.investment
        super().save(*args, **kwargs)
