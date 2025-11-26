from django.contrib import admin
from .models import PedidoVenta, DetalleVenta

class DetalleVentaInline(admin.TabularInline):
    model = DetalleVenta
    extra = 1

@admin.register(PedidoVenta)
class PedidoVentaAdmin(admin.ModelAdmin):
    list_display = ("numero_pedido", "cliente", "fecha_pedido", "estado", "total")
    list_filter = ("estado", "fecha_pedido")
    search_fields = ("numero_pedido", "cliente__nombre_completo")
    inlines = [DetalleVentaInline]
