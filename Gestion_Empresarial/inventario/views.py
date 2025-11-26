from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages

from datosbase.models import Categoria, Producto, Proveedor
from .models import MovimientoInventario
from django.contrib.auth.decorators import login_required, permission_required

@login_required
def categorias_lista(request):
    categorias = Categoria.objects.all()
    return render(request, "categorias/lista.html", {"categorias": categorias})

@login_required
def categorias_nuevo(request):
    if request.method == "POST":
        nombre = request.POST.get("nombre")
        descripcion = request.POST.get("descripcion")

        Categoria.objects.create(nombre=nombre, descripcion=descripcion)
        messages.success(request, "Categoría creada correctamente.")
        return redirect("categorias_lista")

    return render(request, "categorias/form.html", {"accion": "Nuevo"})

@login_required
def categorias_editar(request, id):
    categoria = get_object_or_404(Categoria, id=id)

    if request.method == "POST":
        categoria.nombre = request.POST.get("nombre")
        categoria.descripcion = request.POST.get("descripcion")
        categoria.save()
        messages.success(request, "Categoría actualizada correctamente.")
        return redirect("categorias_lista")

    return render(
        request,
        "categorias/form.html",
        {"accion": "Editar", "categoria": categoria},
    )

@login_required
def categorias_eliminar(request, id):
    categoria = get_object_or_404(Categoria, id=id)
    categoria.delete()
    messages.success(request, "Categoría eliminada correctamente.")
    return redirect("categorias_lista")

@login_required
def productos_lista(request):
    productos = Producto.objects.all()
    return render(request, "productos/lista.html", {"productos": productos})

@login_required
def productos_nuevo(request):
    categorias = Categoria.objects.all()
    proveedores = Proveedor.objects.all()

    if request.method == "POST":
        Producto.objects.create(
            codigo=request.POST.get("codigo"),
            nombre=request.POST.get("nombre"),
            descripcion=request.POST.get("descripcion"),
            precio_venta=request.POST.get("precio_venta"),
            precio_compra=request.POST.get("precio_compra"),
            cantidad_en_inventario=request.POST.get("cantidad_en_inventario"),
            proveedor_id=request.POST.get("proveedor"),
            categoria_id=request.POST.get("categoria"),
        )
        return redirect("productos_lista")

    return render(
        request,
        "productos/form.html",
        {
            "accion": "Nuevo",
            "categorias": categorias,
            "proveedores": proveedores,
        },
    )

@login_required
def productos_editar(request, id):
    producto = get_object_or_404(Producto, id=id)
    categorias = Categoria.objects.all()
    proveedores = Proveedor.objects.all()

    if request.method == "POST":
        producto.codigo = request.POST.get("codigo")
        producto.nombre = request.POST.get("nombre")
        producto.descripcion = request.POST.get("descripcion")
        producto.precio_venta = request.POST.get("precio_venta")
        producto.precio_compra = request.POST.get("precio_compra")
        producto.cantidad_en_inventario = request.POST.get("cantidad_en_inventario")
        producto.proveedor_id = request.POST.get("proveedor")
        producto.categoria_id = request.POST.get("categoria")
        producto.save()

        return redirect("productos_lista")

    return render(
        request,
        "productos/form.html",
        {
            "accion": "Editar",
            "producto": producto,
            "categorias": categorias,
            "proveedores": proveedores,
        },
    )

@login_required
def productos_eliminar(request, id):
    producto = get_object_or_404(Producto, id=id)
    producto.delete()
    return redirect("productos_lista")

@login_required
@permission_required("inventario.view_movimientoinventario", raise_exception=True)
def movimientos_lista(request):
    movimientos = MovimientoInventario.objects.select_related("producto").all()
    return render(request, "movimientos/lista.html", {"movimientos": movimientos})

@login_required
@permission_required("inventario.add_movimientoinventario", raise_exception=True)
def movimiento_nuevo(request):
    productos = Producto.objects.all()

    if request.method == "POST":
        producto_id = request.POST.get("producto")
        tipo = request.POST.get("tipo_movimiento")
        cantidad = int(request.POST.get("cantidad"))
        referencia = request.POST.get("referencia")
        descripcion = request.POST.get("descripcion")

        if not producto_id or not cantidad:
            messages.error(request, "Debe completar los campos obligatorios.")
            return redirect("movimiento_nuevo")

        producto = Producto.objects.get(id=producto_id)

        # Validación: No permitir salida con stock insuficiente
        if tipo == "salida" and producto.cantidad_en_inventario < cantidad:
            messages.error(request, f"Stock insuficiente para {producto.nombre}.")
            return redirect("movimiento_nuevo")

        # Crear el movimiento
        mov = MovimientoInventario.objects.create(
            producto=producto,
            tipo_movimiento=tipo,
            cantidad=cantidad,
            referencia=referencia,
            descripcion=descripcion,
        )

        # Actualizar el inventario
        if tipo == "entrada":
            producto.cantidad_en_inventario += cantidad
        else:
            producto.cantidad_en_inventario -= cantidad

        producto.save()

        messages.success(request, "Movimiento registrado con éxito.")
        return redirect("movimientos_lista")

    return render(request, "movimientos/form.html", {"productos": productos})

@login_required
def movimiento_eliminar(request, id):
    movimiento = get_object_or_404(MovimientoInventario, id=id)
    producto = movimiento.producto

    # Revertir el inventario
    if movimiento.tipo_movimiento == "entrada":
        producto.cantidad_en_inventario -= movimiento.cantidad
    else:
        producto.cantidad_en_inventario += movimiento.cantidad

    producto.save()

    movimiento.delete()
    messages.success(request, "Movimiento eliminado correctamente.")
    return redirect("movimientos_lista")