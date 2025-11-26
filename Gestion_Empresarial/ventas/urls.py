from django.urls import path
from . import views

urlpatterns = [
    path("", views.ventas_lista, name="ventas_lista"),
    path("nuevo/", views.venta_nueva, name="venta_nueva"),
    path("<int:id>/", views.venta_detalle, name="venta_detalle"),
    path("<int:id>/completar/", views.venta_completar, name="venta_completar"),
    path("<int:id>/cancelar/", views.venta_cancelar, name="venta_cancelar"),
    path("<int:id>/eliminar/", views.venta_eliminar, name="venta_eliminar"),
    path("detalle/<int:id_detalle>/eliminar/", views.detalle_venta_eliminar, name="detalle_venta_eliminar"),
]
