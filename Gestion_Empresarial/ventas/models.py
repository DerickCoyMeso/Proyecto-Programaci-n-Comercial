from django.db import models
from django.core.validators import MinValueValidator
from django.utils import timezone
from datosbase.models import Cliente, Producto


class PedidoVenta(models.Model):
    ESTADOS = [
        ("pendiente", "Pendiente"),
        ("completado", "Completado"),
        ("cancelado", "Cancelado"),
    ]

    numero_pedido = models.CharField("Número de pedido", max_length=20, unique=True)
    fecha_pedido = models.DateField("Fecha del pedido", default=timezone.now)
    cliente = models.ForeignKey(Cliente, verbose_name="Cliente", on_delete=models.PROTECT)
    estado = models.CharField("Estado del pedido", max_length=15, choices=ESTADOS, default="pendiente")
    total = models.DecimalField("Total del pedido", max_digits=12, decimal_places=2, default=0)

    class Meta:
        verbose_name = "Pedido de Venta"
        verbose_name_plural = "Pedidos de Venta"
        ordering = ["-fecha_pedido"]

    def __str__(self):
        return f"Pedido #{self.numero_pedido} - {self.cliente}"


class DetalleVenta(models.Model):
    pedido = models.ForeignKey(PedidoVenta, verbose_name="Pedido", related_name="detalles", on_delete=models.CASCADE)
    producto = models.ForeignKey(Producto, verbose_name="Producto", on_delete=models.PROTECT)
    cantidad = models.PositiveIntegerField("Cantidad", validators=[MinValueValidator(1)])
    precio_unitario = models.DecimalField("Precio unitario", max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])

    class Meta:
        verbose_name = "Detalle de Venta"
        verbose_name_plural = "Detalles de Venta"

    @property
    def subtotal(self):
        return self.cantidad * self.precio_unitario

    def __str__(self):
        return f"{self.producto.nombre} x {self.cantidad}"
