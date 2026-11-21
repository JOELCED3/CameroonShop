from decimal import Decimal
from django.db import transaction
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, logout
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.db.models import Q

from .models import (
    Product,
 Category,
 ProductVariant,
 Order,
 OrderItem,
)



def product_list(request, category_slug=None):
    products = Product.objects.filter(
        is_active=True
    ).select_related("category").prefetch_related("variants")

    categories = Category.objects.filter(is_active=True)

    search_query = request.GET.get("q", "").strip()

    if search_query:
        products = products.filter(
            Q(name__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(category__name__icontains=search_query)
        )

    selected_category = None

    if category_slug:
        selected_category = get_object_or_404(
            Category,
            slug=category_slug,
            is_active=True
        )
        products = products.filter(category=selected_category)

    context = {
        "products": products,
        "categories": categories,
        "selected_category": selected_category,
        "search_query": search_query,
    }

    return render(request, "store/product_list.html", context)


def product_detail(request, slug):
    product = get_object_or_404(
        Product.objects.prefetch_related("variants"),
        slug=slug,
        is_active=True
    )

    return render(
        request,
        "store/product_detail.html",
        {"product": product}
    )

def cart_add(request):
    if request.method != "POST":
        return redirect("product_list")

    variant_id = request.POST.get("variant_id")

    try:
        quantity = int(request.POST.get("quantity", 1))
    except (TypeError, ValueError):
        messages.error(request, "Quantité invalide.")
        return redirect("product_list")

    if quantity < 1:
        messages.error(request, "La quantité doit être supérieure à zéro.")
        return redirect("product_list")

    variant = get_object_or_404(
        ProductVariant,
        id=variant_id,
        product__is_active=True
    )

    cart = request.session.get("cart", {})
    key = str(variant.id)

    new_quantity = cart.get(key, 0) + quantity

    if new_quantity > variant.stock:
        messages.error(
            request,
            f"Stock insuffisant. Il reste {variant.stock} article(s)."
        )
        return redirect("product_detail", slug=variant.product.slug)

    cart[key] = new_quantity
    request.session["cart"] = cart

    messages.success(request, "Produit ajouté au panier !")

    return redirect("cart_detail")


def cart_detail(request):
    cart = request.session.get("cart", {})
    cart_items = []
    total = 0

    for variant_id, quantity in cart.items():
        variant = ProductVariant.objects.select_related(
            "product"
        ).filter(
            id=variant_id,
            product__is_active=True
        ).first()

        if variant is None:
            continue

        subtotal = variant.product.price * quantity

        cart_items.append({
            "variant": variant,
            "quantity": quantity,
            "subtotal": subtotal,
        })

        total += subtotal

    return render(request, "store/cart.html", {
        "cart_items": cart_items,
        "total": total,
    })


def cart_update(request, variant_id):
    if request.method != "POST":
        return redirect("cart_detail")

    cart = request.session.get("cart", {})

    try:
        quantity = int(request.POST.get("quantity", 1))
    except (TypeError, ValueError):
        messages.error(request, "Quantité invalide.")
        return redirect("cart_detail")

    key = str(variant_id)

    variant = get_object_or_404(
        ProductVariant,
        id=variant_id,
        product__is_active=True
    )

    if quantity < 1:
        cart.pop(key, None)
    elif quantity > variant.stock:
        messages.error(
            request,
            f"Stock insuffisant. Stock disponible : {variant.stock}."
        )
    else:
        cart[key] = quantity
        messages.success(request, "Panier mis à jour.")

    request.session["cart"] = cart

    return redirect("cart_detail")


def cart_remove(request, variant_id):
    if request.method != "POST":
        return redirect("cart_detail")

    cart = request.session.get("cart", {})
    cart.pop(str(variant_id), None)

    request.session["cart"] = cart

    messages.success(request, "Produit retiré du panier.")

    return redirect("cart_detail")

def register(request):
    if request.user.is_authenticated:
        return redirect("product_list")

    if request.method == "POST":
        form = UserCreationForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)

            messages.success(
                request,
                "Bienvenue sur CameroonShop ! Ton compte a été créé."
            )

            return redirect("product_list")

    else:
        form = UserCreationForm()

    return render(request, "store/register.html", {
        "form": form
    })


def user_login(request):
    if request.user.is_authenticated:
        return redirect("product_list")

    if request.method == "POST":
        form = AuthenticationForm(
            request,
            data=request.POST
        )

        if form.is_valid():
            user = form.get_user()
            login(request, user)

            messages.success(
                request,
                "Connexion réussie. Bienvenue !"
            )

            return redirect("product_list")

    else:
        form = AuthenticationForm()

    return render(request, "store/login.html", {
        "form": form
    })


def user_logout(request):
    if request.method == "POST":
        logout(request)
        messages.success(
            request,
            "Tu as été déconnecté avec succès."
        )

    return redirect("product_list")

@login_required
def checkout(request):
    cart = request.session.get("cart", {})

    if not cart:
        messages.error(request, "Ton panier est vide.")
        return redirect("cart_detail")

    if request.method == "POST":
        phone = request.POST.get("phone", "").strip()
        city = request.POST.get("city", "").strip()
        address = request.POST.get("delivery_address", "").strip()
        notes = request.POST.get("notes", "").strip()

        if not phone or not city or not address:
            messages.error(
                request,
                "Remplis le téléphone, la ville et l'adresse."
            )
            return redirect("checkout")

        try:
            with transaction.atomic():
                order_lines = []
                total = Decimal("0.00")

                # Verrouiller et vérifier chaque variante.
                for variant_id, quantity in cart.items():
                    try:
                        quantity = int(quantity)
                    except (TypeError, ValueError):
                        raise ValueError("Quantité invalide dans le panier.")

                    if quantity < 1:
                        raise ValueError("Quantité invalide dans le panier.")

                    variant = ProductVariant.objects.select_for_update().select_related(
                        "product"
                    ).filter(
                        id=variant_id,
                        product__is_active=True
                    ).first()

                    if variant is None:
                        raise ValueError(
                            "Un produit de ton panier n'est plus disponible."
                        )

                    if quantity > variant.stock:
                        raise ValueError(
                            f"Stock insuffisant pour {variant.product.name}. "
                            f"Stock disponible : {variant.stock}."
                        )

                    subtotal = variant.product.price * quantity
                    total += subtotal

                    order_lines.append((variant, quantity))

                order = Order.objects.create(
                    customer=request.user,
                    phone=phone,
                    city=city,
                    delivery_address=address,
                    notes=notes,
                    total=total,
                )

                for variant, quantity in order_lines:
                    OrderItem.objects.create(
                        order=order,
                        product=variant.product,
                        variant=variant,
                        product_name=variant.product.name,
                        size=variant.size,
                        color=variant.color,
                        unit_price=variant.product.price,
                        quantity=quantity,
                    )

                    variant.stock -= quantity
                    variant.save(update_fields=["stock"])

            # Vider le panier uniquement après validation.
            request.session["cart"] = {}

            messages.success(
                request,
                "Ta commande a été enregistrée avec succès."
            )

            return redirect(
                "order_detail",
                order_number=order.order_number
            )

        except ValueError as error:
            messages.error(request, str(error))
            return redirect("cart_detail")

    return render(request, "store/checkout.html")


@login_required
def order_list(request):
    orders = Order.objects.filter(
        customer=request.user
    )

    return render(request, "store/order_list.html", {
        "orders": orders
    })


@login_required
def order_detail(request, order_number):
    order = get_object_or_404(
        Order.objects.prefetch_related("items"),
        order_number=order_number,
        customer=request.user
    )

    return render(request, "store/order_detail.html", {
        "order": order
    })



