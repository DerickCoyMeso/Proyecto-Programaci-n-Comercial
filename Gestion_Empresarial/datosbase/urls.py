from django.urls import path
from . import views

urlpatterns = [
    path("clientes/", views.lista_clientes, name="clientes_lista"),
    path("clientes/nuevo/", views.nuevo_cliente, name="clientes_nuevo"),
    path("clientes/editar/<int:id>/", views.editar_cliente, name="clientes_editar"),
    path("clientes/eliminar/<int:id>/", views.eliminar_cliente, name="clientes_eliminar"),

    path("proveedores/", views.lista_proveedores, name="proveedores_lista"),
    path("proveedores/nuevo/", views.nuevo_proveedor, name="proveedores_nuevo"),
    path("proveedores/editar/<int:id>/", views.editar_proveedor, name="proveedores_editar"),
    path("proveedores/eliminar/<int:id>/", views.eliminar_proveedor, name="proveedores_eliminar"),
]
