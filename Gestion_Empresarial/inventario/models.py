from django.db import models
from django.utils import timezone
from datosbase.models import Producto

class MovimientoInventario(models.Model):
    TIPOS_MOVIMIENTO = [
        ("entrada", "Entrada"),
        ("salida", "Salida"),
    ]

    fecha_movimiento = models.DateTimeField("Fecha del movimiento", default=timezone.now)
    tipo_movimiento = models.CharField("Tipo de movimiento", max_length=10, choices=TIPOS_MOVIMIENTO)
    producto = models.ForeignKey(Producto, verbose_name="Producto", on_delete=models.PROTECT)
    cantidad = models.PositiveIntegerField("Cantidad")
    referencia = models.CharField("Referencia", max_length=50, blank=True)
    descripcion = models.TextField("Descripción", blank=True)

    class Meta:
        verbose_name = "Movimiento de Inventario"
        verbose_name_plural = "Movimientos de Inventario"
        ordering = ["-fecha_movimiento"]

    def __str__(self):
        return f"{self.tipo_movimiento} - {self.producto.nombre} ({self.cantidad})"
