from django.urls import path
from . import views

urlpatterns = [
    path("", views.ordenes_compra_lista, name="ordenes_compra_lista"),
    path("nueva/", views.orden_compra_nueva, name="orden_compra_nueva"),
    path("<int:id>/", views.orden_compra_detalle, name="orden_compra_detalle"),
    path("<int:id>/recibir/", views.orden_compra_recibir, name="orden_compra_recibir"),
    path("<int:id>/eliminar/", views.orden_compra_eliminar, name="orden_compra_eliminar"),
    path("detalle/<int:id_detalle>/eliminar/", views.detalle_compra_eliminar, name="detalle_compra_eliminar"),
]
