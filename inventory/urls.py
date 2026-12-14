
from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),

    path(
        'add-product/',
        views.add_product,
        name='add_product'
    ),

    path(
        'add-movement/',
        views.add_movement,
        name='add_movement'
    ),

    path(
        'movements/',
        views.movement_history,
        name='movement_history'
    ),
]
