from django.db import models
from django.core.validators import MinValueValidator
from django.utils import timezone
from datosbase.models import Proveedor, Producto


class OrdenCompra(models.Model):
    ESTADOS = [
        ("pendiente", "Pendiente"),
        ("recibida", "Recibida"),
        ("cancelada", "Cancelada"),
    ]

    numero_orden = models.CharField("Número de orden de compra", max_length=20, unique=True)
    fecha_creacion = models.DateField("Fecha de creación", default=timezone.now)
    proveedor = models.ForeignKey(Proveedor, verbose_name="Proveedor", on_delete=models.PROTECT)
    estado = models.CharField("Estado de la orden", max_length=15, choices=ESTADOS, default="pendiente")
    costo_total = models.DecimalField("Costo total", max_digits=12, decimal_places=2, default=0)

    class Meta:
        verbose_name = "Orden de Compra"
        verbose_name_plural = "Órdenes de Compra"
        ordering = ["-fecha_creacion"]

    def __str__(self):
        return f"Orden #{self.numero_orden} - {self.proveedor}"


class DetalleCompra(models.Model):
    orden_compra = models.ForeignKey(OrdenCompra, verbose_name="Orden de compra", related_name="detalles", on_delete=models.CASCADE)
    producto = models.ForeignKey(Producto, verbose_name="Producto", on_delete=models.PROTECT)
    cantidad = models.PositiveIntegerField("Cantidad", validators=[MinValueValidator(1)])
    costo_unitario = models.DecimalField("Costo unitario", max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])

    class Meta:
        verbose_name = "Detalle de Compra"
        verbose_name_plural = "Detalles de Compra"

    @property
    def subtotal(self):
        return self.cantidad * self.costo_unitario

    def __str__(self):
        return f"{self.producto.nombre} x {self.cantidad}"
