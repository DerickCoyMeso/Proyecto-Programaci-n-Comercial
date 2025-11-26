from django.contrib import admin
from .models import Cliente, Proveedor, Categoria, Producto

@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display = ("nombre_completo", "telefono", "correo_electronico")
    search_fields = ("nombre_completo", "telefono", "correo_electronico")

@admin.register(Proveedor)
class ProveedorAdmin(admin.ModelAdmin):
    list_display = ("nombre_empresa", "contacto_principal", "telefono")
    search_fields = ("nombre_empresa", "contacto_principal")

@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ("nombre",)
    search_fields = ("nombre",)

@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    list_display = ("codigo", "nombre", "precio_venta", "precio_compra", "cantidad_en_inventario", "categoria", "proveedor")
    search_fields = ("codigo", "nombre")
    list_filter = ("categoria", "proveedor")
