from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver
from .models import OrdenCompra, DetalleCompra
from datosbase.models import Producto
from inventario.models import MovimientoInventario


@receiver(post_save, sender=DetalleCompra)
def actualizar_total_orden(sender, instance, **kwargs):
    orden = instance.orden_compra
    total = sum(det.subtotal for det in orden.detalles.all())
    if orden.costo_total != total:
        orden.costo_total = total
        orden.save(update_fields=["costo_total"])


@receiver(pre_save, sender=OrdenCompra)
def aumentar_inventario_al_recibir(sender, instance, **kwargs):
    """Aumenta el inventario cuando una orden cambia a 'recibida'."""
    if not instance.pk:
        return  # solo aplica a órdenes existentes

    orden_anterior = OrdenCompra.objects.get(pk=instance.pk)
    if orden_anterior.estado != "recibida" and instance.estado == "recibida":
        for detalle in instance.detalles.select_related("producto"):
            producto = detalle.producto
            producto.cantidad_en_inventario += detalle.cantidad
            producto.save(update_fields=["cantidad_en_inventario"])

            MovimientoInventario.objects.create(
                tipo_movimiento="entrada",
                producto=producto,
                cantidad=detalle.cantidad,
                referencia=f"Compra {instance.numero_orden}",
                descripcion="Entrada por orden recibida"
            )
