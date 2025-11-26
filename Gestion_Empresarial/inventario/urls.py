from django.urls import path
from . import views

urlpatterns = [
    path("categorias/", views.categorias_lista, name="categorias_lista"),
    path("categorias/nuevo/", views.categorias_nuevo, name="categorias_nuevo"),
    path("categorias/editar/<int:id>/", views.categorias_editar, name="categorias_editar"),
    path("categorias/eliminar/<int:id>/", views.categorias_eliminar, name="categorias_eliminar"),

    path("productos/", views.productos_lista, name="productos_lista"),
    path("productos/nuevo/", views.productos_nuevo, name="productos_nuevo"),
    path("productos/editar/<int:id>/", views.productos_editar, name="productos_editar"),
    path("productos/eliminar/<int:id>/", views.productos_eliminar, name="productos_eliminar"),

    path("movimientos/", views.movimientos_lista, name="movimientos_lista"),
    path("movimientos/nuevo/", views.movimiento_nuevo, name="movimiento_nuevo"),
    path("movimientos/<int:id>/eliminar/", views.movimiento_eliminar, name="movimiento_eliminar"),

]
