from django.urls import path
from . import views

urlpatterns = [
    path('home/', views.home, name='home'),
    path('firmalar/', views.firmalar, name='firmalar'),
    path('firm_list/', views.firm_list, name='firm_list'),
    path('firm_detail/<int:id>/', views.firm_detail, name='firm_detail'),
    path('add_firma/', views.add_firm, name='add_firm'),
    path('add_transaction/', views.add_transaction, name='add_transaction'),
    path('transactions_list/', views.transaction_list, name='transactions_list'),
    path('debt_list/', views.debt_list, name='debt_list'),
    path('product_list/', views.product_list, name='product_list'),
    path('product_detail/<int:id>/', views.product_detail, name='product_detail'),
    path('product/<int:id>/edit/', views.product_edit, name='product_edit'),
    path('investor/', views.investor_list, name='investor'),
    path('investors/<int:pk>/update_status/', views.update_investor_status, name='update_investor_status'),
    path('investors/<int:pk>/delete/', views.delete_investor, name='delete_investor'),

    path('customers/new/', views.customer_create, name='customer_create'),
    path('customers/overview/', views.customer_list_overview, name='customer_list_overview'),
    # bosh sahifa (2 ta jadval)
    path('customers/', views.all_customers, name='customer_list'),  # barcha mijozlar
    path('transactions/', views.all_transactions, name='all_transactions'),  # barcha tranzaksiyalar
    path('customers/<int:id>/', views.customer_detail, name='customer_detail'),

]
