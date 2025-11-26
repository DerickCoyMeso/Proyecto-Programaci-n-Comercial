from collections import defaultdict
from io import BytesIO
import csv

from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.shortcuts import render

from ventas.models import DetalleVenta, PedidoVenta
from compras.models import DetalleCompra, OrdenCompra
from inventario.models import MovimientoInventario
from datosbase.models import Cliente, Proveedor, Producto, Categoria
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from django.contrib.auth.decorators import login_required



# ------------ HELPERS ------------

def _filtrar_ventas(request):
    qs = DetalleVenta.objects.select_related("pedido", "producto", "pedido__cliente")

    fecha_inicio = request.GET.get("fecha_inicio")
    fecha_fin = request.GET.get("fecha_fin")
    cliente_id = request.GET.get("cliente")
    producto_id = request.GET.get("producto")

    if fecha_inicio:
        qs = qs.filter(pedido__fecha_pedido__gte=fecha_inicio)
    if fecha_fin:
        qs = qs.filter(pedido__fecha_pedido__lte=fecha_fin)
    if cliente_id:
        qs = qs.filter(pedido__cliente_id=cliente_id)
    if producto_id:
        qs = qs.filter(producto_id=producto_id)

    return qs, fecha_inicio, fecha_fin, cliente_id, producto_id


def _filtrar_compras(request):
    qs = DetalleCompra.objects.select_related("orden_compra", "producto", "orden_compra__proveedor")

    fecha_inicio = request.GET.get("fecha_inicio")
    fecha_fin = request.GET.get("fecha_fin")
    proveedor_id = request.GET.get("proveedor")
    producto_id = request.GET.get("producto")

    if fecha_inicio:
        qs = qs.filter(orden_compra__fecha_creacion__gte=fecha_inicio)
    if fecha_fin:
        qs = qs.filter(orden_compra__fecha_creacion__lte=fecha_fin)
    if proveedor_id:
        qs = qs.filter(orden_compra__proveedor_id=proveedor_id)
    if producto_id:
        qs = qs.filter(producto_id=producto_id)

    return qs, fecha_inicio, fecha_fin, proveedor_id, producto_id


def _filtrar_inventario(request):
    qs = Producto.objects.select_related("categoria", "proveedor")

    categoria_id = request.GET.get("categoria")
    min_cantidad = request.GET.get("min_cantidad")

    if categoria_id:
        qs = qs.filter(categoria_id=categoria_id)

    if min_cantidad:
        try:
            minimo = int(min_cantidad)
            # mostrar productos con cantidad <= mínima indicada
            qs = qs.filter(cantidad_en_inventario__lte=minimo)
        except ValueError:
            pass

    return qs, categoria_id, min_cantidad


# ------------ REPORTE DE VENTAS ------------

@login_required
def reporte_ventas(request):
    ventas, fecha_inicio, fecha_fin, cliente_id, producto_id = _filtrar_ventas(request)

    total_general = sum(v.subtotal for v in ventas)

    # datos para gráfico: total por fecha
    totales_por_fecha = defaultdict(float)
    for v in ventas:
        f = v.pedido.fecha_pedido.strftime("%Y-%m-%d")
        totales_por_fecha[f] += float(v.subtotal)

    chart_labels = list(totales_por_fecha.keys())
    chart_data = list(totales_por_fecha.values())

    # ordenamiento con ?orden=
    orden = request.GET.get("orden")
    if orden == "fecha":
        ventas = sorted(ventas, key=lambda v: v.pedido.fecha_pedido)
    elif orden == "-fecha":
        ventas = sorted(ventas, key=lambda v: v.pedido.fecha_pedido, reverse=True)
    elif orden == "cliente":
        ventas = sorted(ventas, key=lambda v: v.pedido.cliente.nombre_completo)
    elif orden == "-cliente":
        ventas = sorted(ventas, key=lambda v: v.pedido.cliente.nombre_completo, reverse=True)
    elif orden == "producto":
        ventas = sorted(ventas, key=lambda v: v.producto.nombre)
    elif orden == "-producto":
        ventas = sorted(ventas, key=lambda v: v.producto.nombre, reverse=True)

    context = {
        "ventas": ventas,
        "clientes": Cliente.objects.all(),
        "productos": Producto.objects.all(),
        "total_general": total_general,
        "filtros": {
            "fecha_inicio": fecha_inicio or "",
            "fecha_fin": fecha_fin or "",
            "cliente_id": int(cliente_id) if cliente_id else "",
            "producto_id": int(producto_id) if producto_id else "",
        },
        "chart_labels": chart_labels,
        "chart_data": chart_data,
    }
    return render(request, "reportes/ventas.html", context)


@login_required
def exportar_ventas_csv(request):
    ventas, _, _, _, _ = _filtrar_ventas(request)

    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = "attachment; filename=reporte_ventas.csv"
    writer = csv.writer(response)
    writer.writerow(["Fecha", "Número Pedido", "Cliente", "Producto",
                     "Cantidad", "Precio Unitario", "Subtotal"])
    for v in ventas:
        writer.writerow([
            v.pedido.fecha_pedido,
            v.pedido.numero_pedido,
            v.pedido.cliente.nombre_completo,
            v.producto.nombre,
            v.cantidad,
            v.precio_unitario,
            v.subtotal,
        ])
    return response


@login_required
def exportar_ventas_pdf(request):
    ventas, _, _, _, _ = _filtrar_ventas(request)

    buffer = BytesIO()
    p = canvas.Canvas(buffer, pagesize=A4)
    ancho, alto = A4
    y = alto - 50

    p.setFont("Helvetica-Bold", 14)
    p.drawString(50, y, "Reporte de Ventas")
    y -= 30
    p.setFont("Helvetica", 9)

    for v in ventas:
        linea = (
            f"{v.pedido.fecha_pedido} | {v.pedido.numero_pedido} | "
            f"{v.pedido.cliente.nombre_completo} | {v.producto.nombre} | "
            f"{v.cantidad} x {v.precio_unitario} = {v.subtotal}"
        )
        p.drawString(40, y, linea[:120])
        y -= 12
        if y < 40:
            p.showPage()
            p.setFont("Helvetica", 9)
            y = alto - 40

    p.save()
    pdf = buffer.getvalue()
    buffer.close()
    resp = HttpResponse(content_type="application/pdf")
    resp["Content-Disposition"] = "inline; filename=reporte_ventas.pdf"
    resp.write(pdf)
    return resp


# ------------ REPORTE DE COMPRAS ------------

@login_required
def reporte_compras(request):
    compras, fecha_inicio, fecha_fin, proveedor_id, producto_id = _filtrar_compras(request)

    total_general = sum(c.subtotal for c in compras)

    # gráfico: total por fecha
    totales_por_fecha = defaultdict(float)
    for c in compras:
        f = c.orden_compra.fecha_creacion.strftime("%Y-%m-%d")
        totales_por_fecha[f] += float(c.subtotal)

    chart_labels = list(totales_por_fecha.keys())
    chart_data = list(totales_por_fecha.values())

    orden = request.GET.get("orden")
    if orden == "fecha":
        compras = sorted(compras, key=lambda c: c.orden_compra.fecha_creacion)
    elif orden == "-fecha":
        compras = sorted(compras, key=lambda c: c.orden_compra.fecha_creacion, reverse=True)
    elif orden == "proveedor":
        compras = sorted(compras, key=lambda c: c.orden_compra.proveedor.nombre_empresa)
    elif orden == "-proveedor":
        compras = sorted(compras, key=lambda c: c.orden_compra.proveedor.nombre_empresa, reverse=True)
    elif orden == "producto":
        compras = sorted(compras, key=lambda c: c.producto.nombre)
    elif orden == "-producto":
        compras = sorted(compras, key=lambda c: c.producto.nombre, reverse=True)

    context = {
        "compras": compras,
        "proveedores": Proveedor.objects.all(),
        "productos": Producto.objects.all(),
        "total_general": total_general,
        "filtros": {
            "fecha_inicio": fecha_inicio or "",
            "fecha_fin": fecha_fin or "",
            "proveedor_id": int(proveedor_id) if proveedor_id else "",
            "producto_id": int(producto_id) if producto_id else "",
        },
        "chart_labels": chart_labels,
        "chart_data": chart_data,
    }
    return render(request, "reportes/compras.html", context)


@login_required
def exportar_compras_csv(request):
    compras, _, _, _, _ = _filtrar_compras(request)

    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = "attachment; filename=reporte_compras.csv"
    writer = csv.writer(response)
    writer.writerow(["Fecha", "Número Orden", "Proveedor", "Producto",
                     "Cantidad", "Costo Unitario", "Subtotal"])
    for c in compras:
        writer.writerow([
            c.orden_compra.fecha_creacion,
            c.orden_compra.numero_orden,
            c.orden_compra.proveedor.nombre_empresa,
            c.producto.nombre,
            c.cantidad,
            c.costo_unitario,
            c.subtotal,
        ])
    return response


@login_required
def exportar_compras_pdf(request):
    compras, _, _, _, _ = _filtrar_compras(request)

    buffer = BytesIO()
    p = canvas.Canvas(buffer, pagesize=A4)
    ancho, alto = A4
    y = alto - 50

    p.setFont("Helvetica-Bold", 14)
    p.drawString(50, y, "Reporte de Compras")
    y -= 30
    p.setFont("Helvetica", 9)

    for c in compras:
        linea = (
            f"{c.orden_compra.fecha_creacion} | {c.orden_compra.numero_orden} | "
            f"{c.orden_compra.proveedor.nombre_empresa} | {c.producto.nombre} | "
            f"{c.cantidad} x {c.costo_unitario} = {c.subtotal}"
        )
        p.drawString(40, y, linea[:120])
        y -= 12
        if y < 40:
            p.showPage()
            p.setFont("Helvetica", 9)
            y = alto - 40

    p.save()
    pdf = buffer.getvalue()
    buffer.close()
    resp = HttpResponse(content_type="application/pdf")
    resp["Content-Disposition"] = "inline; filename=reporte_compras.pdf"
    resp.write(pdf)
    return resp


# ------------ REPORTE DE INVENTARIO ------------

@login_required
def reporte_inventario(request):
    productos, categoria_id, min_cantidad = _filtrar_inventario(request)

    # gráfico: stock por producto (máx 15 para que sea legible)
    top_productos = productos[:15]
    chart_labels = [p.nombre for p in top_productos]
    chart_data = [p.cantidad_en_inventario for p in top_productos]

    context = {
        "productos": productos,
        "categorias": Categoria.objects.all(),
        "filtros": {
            "categoria_id": int(categoria_id) if categoria_id else "",
            "min_cantidad": min_cantidad or "",
        },
        "chart_labels": chart_labels,
        "chart_data": chart_data,
    }
    return render(request, "reportes/inventario.html", context)


@login_required
def exportar_inventario_csv(request):
    productos, _, _ = _filtrar_inventario(request)

    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = "attachment; filename=reporte_inventario.csv"
    writer = csv.writer(response)
    writer.writerow(["Código", "Nombre", "Categoría", "Proveedor", "Stock"])
    for p in productos:
        writer.writerow([
            p.codigo,
            p.nombre,
            p.categoria.nombre if p.categoria else "",
            p.proveedor.nombre_empresa if p.proveedor else "",
            p.cantidad_en_inventario,
        ])
    return response


@login_required
def exportar_inventario_pdf(request):
    productos, _, _ = _filtrar_inventario(request)

    buffer = BytesIO()
    p = canvas.Canvas(buffer, pagesize=A4)
    ancho, alto = A4
    y = alto - 50

    p.setFont("Helvetica-Bold", 14)
    p.drawString(50, y, "Reporte de Inventario")
    y -= 30
    p.setFont("Helvetica", 9)

    for prod in productos:
        linea = (
            f"{prod.codigo} | {prod.nombre} | "
            f"{prod.categoria or ''} | Stock: {prod.cantidad_en_inventario}"
        )
        p.drawString(40, y, linea[:120])
        y -= 12
        if y < 40:
            p.showPage()
            p.setFont("Helvetica", 9)
            y = alto - 40

    p.save()
    pdf = buffer.getvalue()
    buffer.close()
    resp = HttpResponse(content_type="application/pdf")
    resp["Content-Disposition"] = "inline; filename=reporte_inventario.pdf"
    resp.write(pdf)
    return resp
