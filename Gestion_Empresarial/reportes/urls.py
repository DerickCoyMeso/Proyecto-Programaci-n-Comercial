from django.urls import path
from . import views

app_name = "reportes"

urlpatterns = [
    path("ventas/", views.reporte_ventas, name="reporte_ventas"),
    path("ventas/csv/", views.exportar_ventas_csv, name="exportar_ventas_csv"),
    path("ventas/pdf/", views.exportar_ventas_pdf, name="exportar_ventas_pdf"),

    path("compras/", views.reporte_compras, name="reporte_compras"),
    path("compras/csv/", views.exportar_compras_csv, name="exportar_compras_csv"),
    path("compras/pdf/", views.exportar_compras_pdf, name="exportar_compras_pdf"),

    path("inventario/", views.reporte_inventario, name="reporte_inventario"),
    path("inventario/csv/", views.exportar_inventario_csv, name="exportar_inventario_csv"),
    path("inventario/pdf/", views.exportar_inventario_pdf, name="exportar_inventario_pdf"),
]
