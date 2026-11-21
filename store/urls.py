
from django.urls import path
from . import views

urlpatterns = [
    path("inscription/", views.register, name="register"),

path("connexion/", views.user_login, name="login"),

path("deconnexion/", views.user_logout, name="logout"),
    path("", views.product_list, name="product_list"),

    path(
        "categorie/<slug:category_slug>/",
        views.product_list,
        name="category_products"
    ),

    path(
        "produit/<slug:slug>/",
        views.product_detail,
        name="product_detail"
    ),

    path("panier/", views.cart_detail, name="cart_detail"),
    path("panier/ajouter/", views.cart_add, name="cart_add"),
    path(
        "panier/modifier/<int:variant_id>/",
        views.cart_update,
        name="cart_update"
    ),
    path(
        "panier/supprimer/<int:variant_id>/",
        views.cart_remove,
        name="cart_remove"
    ),
    path(
    "commande/valider/",
    views.checkout,
    name="checkout"
),

path(
    "mes-commandes/",
    views.order_list,
    name="order_list"
),

path(
    "commande/<uuid:order_number>/",
    views.order_detail,
    name="order_detail"
),
]

