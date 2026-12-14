
from django.shortcuts import render, redirect
from django.contrib import messages
from django.db import transaction
from django.db.models import Q, F
from .models import Category, Product, StockMovement


def dashboard(request):
    products = Product.objects.select_related('category').all()

    q = request.GET.get('q', '')
    category = request.GET.get('category', '')
    low = request.GET.get('low_stock')

    if q:
        products = products.filter(Q(name__icontains=q) | Q(sku__icontains=q))
    if category:
        products = products.filter(category_id=category)
    if low == '1':
        products = products.filter(current_stock__lte=F('reorder_level'))

    return render(request, 'inventory/dashboard.html', {
        'products': products,
        'categories': Category.objects.all(),
        'keyword': q,
        'selected_category': category,
        'low_stock': low,
    })


def add_product(request):
    if request.method == 'POST':
        price = request.POST.get('unit_price')

        if float(price) <= 0:
            messages.error(request, 'Price must be greater than zero.')
            return redirect('add_product')

        Product.objects.create(
            sku=request.POST.get('sku'),
            name=request.POST.get('name'),
            category_id=request.POST.get('category'),
            unit_price=price,
            reorder_level=request.POST.get('reorder_level')
        )
        messages.success(request, 'Product added successfully!')
        return redirect('dashboard')

    return render(request, 'inventory/product_form.html', {
        'categories': Category.objects.all()
    })


def add_movement(request):
    if request.method == 'POST':
        pid = request.POST.get('product')
        mtype = request.POST.get('movement_type')
        qty = int(request.POST.get('quantity'))

        if qty < 1 or mtype not in ['IN', 'OUT']:
            messages.error(request, 'Invalid movement details.')
            return redirect('add_movement')

        with transaction.atomic():
            query = Product.objects.filter(id=pid)

            if mtype == 'OUT':
                query = query.filter(current_stock__gte=qty)

            updated = query.update(
                current_stock=F('current_stock') + (qty if mtype == 'IN' else -qty)
            )

            if not updated:
                messages.error(request, 'Insufficient stock or invalid product.')
                return redirect('add_movement')

            StockMovement.objects.create(
                product_id=pid,
                movement_type=mtype,
                quantity=qty,
                reference_note=request.POST.get('reference_note', '')
            )

        messages.success(request, 'Movement recorded successfully!')
        return redirect('dashboard')

    return render(request, 'inventory/movement_form.html', {
        'products': Product.objects.all()
    })


def movement_history(request):
    movements = StockMovement.objects.select_related('product').order_by('-created_at')
    mtype = request.GET.get('type', '')

    if mtype in ['IN', 'OUT']:
        movements = movements.filter(movement_type=mtype)

    return render(request, 'inventory/movement_history.html', {
        'movements': movements,
        'selected_type': mtype
    })
