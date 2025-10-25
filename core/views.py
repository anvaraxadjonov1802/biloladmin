from django.shortcuts import render, redirect, get_object_or_404
from datetime import datetime, timedelta, date
from django.utils import timezone
from .models import *
from django.shortcuts import render, redirect
from django.utils import timezone
from .models import Firma, Transaction
from django.db.models import Sum, Count
from .forms import InvestorForm  # form yaratgan bo‘lishing kerak
from django.contrib.auth.decorators import login_required

def home(request):
    # Investorlar statistikasi
    total_investment = Investor.objects.aggregate(Sum('investment'))['investment__sum'] or 0
    active_investors = Investor.objects.filter(status='active').count()
    total_profit = Investor.objects.aggregate(Sum('total_value'))['total_value__sum'] or 0

    # Firmalar statistikasi
    total_firms = Firma.objects.count()
    total_debt = Firma.objects.aggregate(Sum('balance'))['balance__sum'] or 0

    # So‘nggi 5 investor va firma
    latest_investors = Investor.objects.order_by('-created_at')[:5]
    latest_firms = Firma.objects.order_by('-id')[:5]

    context = {
        'total_investment': total_investment,
        'active_investors': active_investors,
        'total_profit': total_profit,
        'total_firms': total_firms,
        'total_debt': total_debt,
        'latest_investors': latest_investors,
        'latest_firms': latest_firms,
        'today': date.today(),
    }

    return render(request, 'inventory/sections/home.html', context)


def firmalar(request):
    firms = Firma.objects.all()
    transactions = Transaction.objects.select_related('firm').order_by('-created_at')[:6]
    debts = []
    for i in firms:
        if i.balance != 0:
            debts.append(i)

    context = {
        "firms": firms,
        "recent_transactions": transactions,
        "debts": debts,
        "last_updated": timezone.now(),
        "now": timezone.now(),
    }
    return render(request, "inventory/sections/firmalar.html", context)


def add_firm(request):
    if request.method == "POST":
        Firma.objects.create(
            name=request.POST.get("name"),
            address=request.POST.get("address"),
            phone=request.POST.get("phone")
        )
    return redirect("firmalar")


def firm_list(request):
    firms = Firma.objects.all()
    context = {
        "firms": firms,
        "last_updated": timezone.now(),
        "now": timezone.now(),
    }
    return render(request, 'inventory/sections/firm_list.html', context)


def firm_detail(request, id):
    firm = get_object_or_404(Firma, pk=id)
    transactions = Transaction.objects.filter(firm=firm).order_by('-created_at')
    products = Product.objects.filter(company=firm).order_by('-created_at')
    purchase_price = 0
    sale_price = 0
    quantity = 0
    for i in products:
        purchase_price += i.purchase_price
        sale_price += i.sale_price
        quantity += i.quantity

    context = {
        "firm": firm,
        "transactions": transactions,
        'products': products,
        "purchase_price": purchase_price,
        "sale_price": sale_price,
        "quantity": quantity,
    }
    return render(request, "inventory/sections/firm_detail.html", context)


def add_transaction(request):
    if request.method == "POST":
        firm_id = request.POST.get("firm")
        firm = Firma.objects.get(pk=firm_id)
        amount = Decimal(request.POST.get("amount", 0))
        note = request.POST.get("note", "")

        # Yangi tranzaksiya (qarzni to‘lash / so‘ndirish)
        Transaction.objects.create(
            firm=firm,
            type="settle",
            amount=amount,
            note=note
        )

        # Firma balansini yangilash
        firm.save()

    return redirect("transactions_list")


def transaction_list(request):
    transactions = Transaction.objects.all().order_by('-created_at')
    firms = Firma.objects.all()
    context = {
        "transactions": transactions,
        "firms": firms,
    }
    return render(request, 'inventory/sections/transactions_list.html', context)


def debt_list(request):
    firms = Firma.objects.all()
    debts = []
    for i in firms:
        if i.balance != 0:
            debts.append(i)
    context = {
        "firms": firms,
        "debts": debts,
    }
    return render(request, 'inventory/sections/debt_list.html', context)


def product_list(request):
    products = Product.objects.select_related('company').all().order_by('-created_at')
    firms = Firma.objects.all()

    if request.method == "POST":
        name = request.POST.get('name')
        company_id = request.POST.get('company')
        purchase_price = Decimal(request.POST.get('purchase_price'))
        sale_price = Decimal(request.POST.get('sale_price'))
        quantity = Decimal(request.POST.get('quantity'))

        if all([name, company_id, purchase_price, sale_price, quantity]):
            company = Firma.objects.get(id=company_id)
            Product.objects.create(
                name=name,
                company=company,
                purchase_price=purchase_price,
                sale_price=sale_price,
                quantity=quantity,
            )
        return redirect('product_list')
    context = {
        'products': products,
        'firms': firms,
    }
    return render(request, 'inventory/sections/product_list.html', context)


def product_detail(request, id):
    product = get_object_or_404(Product, pk=id)
    total_cost = product.purchase_price * product.quantity
    return render(request, 'inventory/sections/produkt_detail.html', {
        'product': product,
        'total_cost': total_cost,
    })


def product_edit(request, id):
    product = get_object_or_404(Product, pk=id)
    if request.method == 'POST':
        # Faqat nom va sotish narxini yangilaymiz
        product.name = request.POST.get('name')
        product.sale_price = request.POST.get('sale_price')
        product.save()
    return redirect('product_detail', product.id)


def customer_create(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        phone = request.POST.get('phone')
        address = request.POST.get('address')
        Customer.objects.create(name=name, phone=phone, address=address)
        return redirect('customer_list')
    return render(request, 'inventory/sections/customer_create.html')


def customer_list(request):
    customers = Customer.objects.all().order_by('name')
    return render(request, 'inventory/sections/customer_list.html', {'customers': customers})


def customer_detail(request, id):
    customer = get_object_or_404(Customer, id=id)
    products = Product.objects.all()
    sales = customer.sales.all().order_by('-created_at')
    transactions = customer.transactions.all().order_by('-created_at')

    if request.method == 'POST':
        if 'sale_submit' in request.POST:
            product_id = request.POST.get('product')
            quantity = int(request.POST.get('quantity'))
            payment_type = request.POST.get('payment_type')
            product = Product.objects.get(id=product_id)
            Sale.objects.create(customer=customer, product=product, quantity=quantity, payment_type=payment_type)
            return redirect('customer_detail', id=customer.id)

        elif 'transaction_submit' in request.POST:
            amount = request.POST.get('amount')
            note = request.POST.get('note')
            CustomerTransaction.objects.create(customer=customer, amount=amount, note=note)
            return redirect('customer_detail', id=customer.id)

    return render(request, 'inventory/sections/customer_detail.html', {
        'customer': customer,
        'products': products,
        'sales': sales,
        'transactions': transactions,
    })


def customer_list_overview(request):
    """
    Bosh sahifa: 2 ta jadval
      - oxirgi 10 ta mijoz
      - oxirgi 10 ta tranzaksiya (sale yoki payment) — unified list
    """
    # Oxirgi 10 ta mijoz
    recent_customers = Customer.objects.all().order_by('-id')[:10]

    # Tranzaksiyalarni birlashtirish:
    # Sale va CustomerTransaction dan unified ro'yxat yasaymiz.
    # Har bir element dict ko'rinishida: { 'id','kind','amount','customer','created_at' }
    recent_sales = Sale.objects.select_related('customer', 'product').order_by('-created_at')[:10]
    recent_payments = CustomerTransaction.objects.select_related('customer').order_by('-created_at')[:10]

    unified = []
    for s in recent_sales:
        unified.append({
            'pk': s.pk,
            'kind': 'sale',
            'title': f"Sotuv — {s.product.name}",
            'amount': s.total_price,
            'customer': s.customer,
            'created_at': s.created_at,
        })
    for p in recent_payments:
        unified.append({
            'pk': p.pk,
            'kind': 'payment',
            'title': "To'lov",
            'amount': p.amount,
            'customer': p.customer,
            'created_at': p.created_at,
        })

    # combinedni sanaga qarab sort qilib oxirgi 10tasini olamiz
    unified_sorted = sorted(unified, key=lambda x: x['created_at'], reverse=True)[:10]

    context = {
        'recent_customers': recent_customers,
        'recent_transactions': unified_sorted,
    }
    return render(request, 'inventory/sections/customer_list_overview.html', context)


def all_customers(request):
    customers = Customer.objects.all().order_by('-id')
    return render(request, 'inventory/sections/customer_list.html', {'customers': customers})


def all_transactions(request):
    kind = request.GET.get('kind')
    payment_type = request.GET.get('payment_type')
    search = request.GET.get('search', '').strip()

    sales = Sale.objects.select_related('customer', 'product')
    payments = CustomerTransaction.objects.select_related('customer')

    if kind == 'sale':
        payments = payments.none()
    elif kind == 'payment':
        sales = sales.none()

    unified = []
    for s in sales:
        unified.append({
            'pk': s.pk,
            'kind': 'sale',
            'title': f"{s.product.name} — {s.quantity} dona",
            'amount': s.total_price,
            'customer': s.customer,
            'payment_type': s.payment_type,
            'created_at': s.created_at,
        })
    for p in payments:
        unified.append({
            'pk': p.pk,
            'kind': 'payment',
            'title': p.note or "Qarz so‘ndirish",
            'amount': p.amount,
            'customer': p.customer,
            'payment_type': p.payment_type,
            'created_at': p.created_at,
        })

    unified = sorted(unified, key=lambda x: x['created_at'], reverse=True)

    if payment_type:
        unified = [u for u in unified if u.get('payment_type') == payment_type]
    if search:
        unified = [u for u in unified if search.lower() in u['customer'].name.lower()]

    return render(request, 'inventory/sections/all_transactions.html', {'transactions': unified, 'now': timezone.now()})


def investor_list(request):
    investors = Investor.objects.all()
    total_investment = sum(i.investment for i in investors)
    form = InvestorForm(request.POST or None)

    if request.method == 'POST' and 'name' in request.POST:
        if form.is_valid():
            form.save()
            return redirect('investor')

    return render(request, 'inventory/sections/investorlar.html', {
        'investors': investors,
        'form': form,
        'total_investment': total_investment,
    })


def update_investor_status(request, pk):
    investor = get_object_or_404(Investor, pk=pk)
    if request.method == 'POST':
        investor.status = request.POST.get('status')
        investor.save()
    return redirect('investor')


def delete_investor(request, pk):
    investor = get_object_or_404(Investor, pk=pk)
    if request.method == 'POST':
        investor.delete()
    return redirect('investor')
