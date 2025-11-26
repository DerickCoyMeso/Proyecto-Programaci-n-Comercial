from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import PedidoVenta, DetalleVenta
from datosbase.models import Cliente, Producto
from inventario.models import MovimientoInventario
from django.contrib.auth.decorators import login_required, permission_required

@login_required
@permission_required("ventas.view_pedidoventa", raise_exception=True)
def ventas_lista(request):
    ventas = PedidoVenta.objects.select_related("cliente").all()
    return render(request, "ventas/ventas_lista.html", {"ventas": ventas})

@login_required
@permission_required("ventas.add_pedidoventa", raise_exception=True)
def venta_nueva(request):
    clientes = Cliente.objects.all()
    productos = Producto.objects.all()

    if request.method == "POST":
        numero = request.POST.get("numero_pedido")
        cliente_id = request.POST.get("cliente")

        if PedidoVenta.objects.filter(numero_pedido=numero).exists():
            messages.error(request, "Ese número de pedido ya existe.")
        else:
            venta = PedidoVenta.objects.create(
                numero_pedido=numero,
                cliente_id=cliente_id,
            )

            productos_ids = request.POST.getlist("producto")
            cantidades = request.POST.getlist("cantidad")
            precios = request.POST.getlist("precio_unitario")

            total = 0

            for idx in range(len(productos_ids)):
                if productos_ids[idx] and cantidades[idx] and precios[idx]:
                    det = DetalleVenta.objects.create(
                        pedido=venta,
                        producto_id=productos_ids[idx],
                        cantidad=int(cantidades[idx]),
                        precio_unitario=float(precios[idx]),
                    )
                    total += det.subtotal

            venta.total = total
            venta.save()

            messages.success(request, "Pedido registrado correctamente.")
            return redirect("venta_detalle", id=venta.id)

    return render(
        request,
        "ventas/venta_form.html",
        {"clientes": clientes, "productos": productos, "accion": "Nueva"},
    )


def venta_detalle(request, id):
    venta = get_object_or_404(PedidoVenta, id=id)
    detalles = venta.detalles.select_related("producto").all()
    productos = Producto.objects.all()

    return render(request, "ventas/venta_detalle.html",
        {"venta": venta, "detalles": detalles, "productos": productos}
    )


def detalle_venta_eliminar(request, id_detalle):
    det = get_object_or_404(DetalleVenta, id=id_detalle)
    venta = det.pedido
    det.delete()

    total = sum(d.subtotal for d in venta.detalles.all())
    venta.total = total
    venta.save()

    return redirect("venta_detalle", id=venta.id)


def venta_completar(request, id):
    venta = get_object_or_404(PedidoVenta, id=id)

    for det in venta.detalles.all():
        prod = det.producto

        if prod.cantidad_en_inventario < det.cantidad:
            messages.error(request, f"Stock insuficiente para {prod.nombre}.")
            return redirect("venta_detalle", id=venta.id)

        prod.cantidad_en_inventario -= det.cantidad
        prod.save()

        MovimientoInventario.objects.create(
            tipo_movimiento="salida",
            producto=prod,
            cantidad=det.cantidad,
            referencia=f"PV-{venta.numero_pedido}",
            descripcion="Venta realizada",
        )

    venta.estado = "completado"
    venta.save()

    messages.success(request, "Venta completada y stock actualizado.")
    return redirect("ventas_lista")


def venta_cancelar(request, id):
    venta = get_object_or_404(PedidoVenta, id=id)
    venta.estado = "cancelado"
    venta.save()
    return redirect("ventas_lista")


def venta_eliminar(request, id):
    venta = get_object_or_404(PedidoVenta, id=id)
    venta.delete()
    return redirect("ventas_lista")
