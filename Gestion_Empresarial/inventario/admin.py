from django.contrib import admin
from .models import MovimientoInventario

@admin.register(MovimientoInventario)
class MovimientoInventarioAdmin(admin.ModelAdmin):
    list_display = ("fecha_movimiento", "tipo_movimiento", "producto", "cantidad", "referencia")
    list_filter = ("tipo_movimiento",)
    search_fields = ("producto__nombre", "referencia")
