from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages

from .models import OrdenCompra, DetalleCompra
from datosbase.models import Proveedor, Producto
from inventario.models import MovimientoInventario
from django.contrib.auth.decorators import login_required, permission_required

@login_required
@permission_required("compras.view_ordencompra", raise_exception=True)
def ordenes_compra_lista(request):
    ordenes = OrdenCompra.objects.select_related("proveedor").all()
    return render(request, "compras/ordenes_lista.html", {"ordenes": ordenes})

@login_required
@permission_required("compras.add_ordencompra", raise_exception=True)
def orden_compra_nueva(request):
    proveedores = Proveedor.objects.all()
    productos = Producto.objects.all()

    if request.method == "POST":
        numero_orden = request.POST.get("numero_orden")
        proveedor_id = request.POST.get("proveedor")

        if not numero_orden:
            messages.error(request, "El número de orden es obligatorio.")
        elif OrdenCompra.objects.filter(numero_orden=numero_orden).exists():
            messages.error(request, "Ese número de orden ya existe.")
        elif not proveedor_id:
            messages.error(request, "Debe seleccionar un proveedor.")
        else:
            # Crear la orden
            orden = OrdenCompra.objects.create(
                numero_orden=numero_orden,
                proveedor_id=proveedor_id,
            )

            # Capturar listas de detalles
            productos_ids = request.POST.getlist("producto")
            cantidades = request.POST.getlist("cantidad")
            costos = request.POST.getlist("costo_unitario")

            total = 0

            for idx in range(len(productos_ids)):
                if productos_ids[idx] and cantidades[idx] and costos[idx]:
                    detalle = DetalleCompra.objects.create(
                        orden_compra=orden,
                        producto_id=productos_ids[idx],
                        cantidad=int(cantidades[idx]),
                        costo_unitario=float(costos[idx]),
                    )
                    total += detalle.subtotal

            # Actualizar total de la orden
            orden.costo_total = total
            orden.save()

            messages.success(request, "Orden creada correctamente.")
            return redirect("orden_compra_detalle", id=orden.id)

    return render(
        request,
        "compras/orden_form.html",
        {
            "accion": "Nueva",
            "proveedores": proveedores,
            "productos": productos,
        },
    )

@login_required
@permission_required("compras.change_ordencompra", raise_exception=True)
def orden_compra_detalle(request, id):
    orden = get_object_or_404(OrdenCompra, id=id)
    productos = Producto.objects.all()

    # Agregar una línea de detalle
    if request.method == "POST" and orden.estado == "pendiente":
        producto_id = request.POST.get("producto")
        cantidad = request.POST.get("cantidad")
        costo_unitario = request.POST.get("costo_unitario")

        if not producto_id or not cantidad or not costo_unitario:
            messages.error(request, "Debe completar todos los campos del detalle.")
        else:
            detalle = DetalleCompra.objects.create(
                orden_compra=orden,
                producto_id=producto_id,
                cantidad=int(cantidad),
                costo_unitario=costo_unitario,
            )
            messages.success(request, f"Producto {detalle.producto.nombre} agregado a la orden.")

            # Recalcular costo_total
            total = sum(d.subtotal for d in orden.detalles.all())
            orden.costo_total = total
            orden.save()

            return redirect("orden_compra_detalle", id=orden.id)

    detalles = orden.detalles.select_related("producto").all()
    total = sum(d.subtotal for d in detalles)
    orden.costo_total = total
    orden.save()

    return render(
        request,
        "compras/orden_detalle.html",
        {
            "orden": orden,
            "detalles": detalles,
            "productos": productos,
        },
    )

@login_required
@permission_required("compras.delete_ordencompra", raise_exception=True)
def detalle_compra_eliminar(request, id_detalle):
    detalle = get_object_or_404(DetalleCompra, id=id_detalle)
    orden = detalle.orden_compra

    if orden.estado != "pendiente":
        messages.error(request, "Solo se pueden eliminar detalles de órdenes pendientes.")
        return redirect("orden_compra_detalle", id=orden.id)

    detalle.delete()
    # Recalcular total
    total = sum(d.subtotal for d in orden.detalles.all())
    orden.costo_total = total
    orden.save()

    messages.success(request, "Detalle eliminado correctamente.")
    return redirect("orden_compra_detalle", id=orden.id)


def orden_compra_recibir(request, id):
    orden = get_object_or_404(OrdenCompra, id=id)

    if orden.estado != "pendiente":
        messages.error(request, "Solo se pueden recibir órdenes en estado pendiente.")
        return redirect("orden_compra_detalle", id=orden.id)

    detalles = orden.detalles.select_related("producto").all()
    if not detalles:
        messages.error(request, "No se puede recibir una orden sin detalles.")
        return redirect("orden_compra_detalle", id=orden.id)

    # Actualizar inventario y crear movimientos
    for det in detalles:
        producto = det.producto
        producto.cantidad_en_inventario += det.cantidad
        producto.save()

        MovimientoInventario.objects.create(
            tipo_movimiento="entrada",
            producto=producto,
            cantidad=det.cantidad,
            referencia=f"OC-{orden.numero_orden}",
            descripcion="Recepción de orden de compra",
        )

    orden.estado = "recibida"
    orden.save()
    messages.success(request, "Orden de compra marcada como recibida y stock actualizado.")
    return redirect("ordenes_compra_lista")


def orden_compra_eliminar(request, id):
    orden = get_object_or_404(OrdenCompra, id=id)

    if orden.estado != "pendiente":
        messages.error(request, "Solo se pueden eliminar órdenes pendientes.")
        return redirect("ordenes_compra_lista")

    orden.delete()
    messages.success(request, "Orden de compra eliminada.")
    return redirect("ordenes_compra_lista")
