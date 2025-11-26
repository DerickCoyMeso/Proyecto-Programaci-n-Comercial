from django.contrib import admin
from .models import OrdenCompra, DetalleCompra

class DetalleCompraInline(admin.TabularInline):
    model = DetalleCompra
    extra = 1

@admin.register(OrdenCompra)
class OrdenCompraAdmin(admin.ModelAdmin):
    list_display = ("numero_orden", "proveedor", "fecha_creacion", "estado", "costo_total")
    list_filter = ("estado", "fecha_creacion")
    search_fields = ("numero_orden", "proveedor__nombre_empresa")
    inlines = [DetalleCompraInline]
