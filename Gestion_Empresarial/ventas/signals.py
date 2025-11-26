from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver
from .models import PedidoVenta, DetalleVenta
from datosbase.models import Producto
from inventario.models import MovimientoInventario


@receiver(post_save, sender=DetalleVenta)
def actualizar_total_pedido(sender, instance, **kwargs):
    pedido = instance.pedido
    total = sum(det.subtotal for det in pedido.detalles.all())
    if pedido.total != total:
        pedido.total = total
        pedido.save(update_fields=["total"])


@receiver(pre_save, sender=PedidoVenta)
def reducir_inventario_al_completar(sender, instance, **kwargs):
    """Descuenta del inventario cuando se cambia a 'completado'."""
    if not instance.pk:
        return  # solo aplica a pedidos existentes

    pedido_anterior = PedidoVenta.objects.get(pk=instance.pk)
    if pedido_anterior.estado != "completado" and instance.estado == "completado":
        for detalle in instance.detalles.select_related("producto"):
            producto = detalle.producto
            if producto.cantidad_en_inventario < detalle.cantidad:
                raise ValueError(f"Stock insuficiente para el producto {producto.nombre}")
            producto.cantidad_en_inventario -= detalle.cantidad
            producto.save(update_fields=["cantidad_en_inventario"])

            MovimientoInventario.objects.create(
                tipo_movimiento="salida",
                producto=producto,
                cantidad=detalle.cantidad,
                referencia=f"Venta {instance.numero_pedido}",
                descripcion="Salida por pedido completado"
            )
