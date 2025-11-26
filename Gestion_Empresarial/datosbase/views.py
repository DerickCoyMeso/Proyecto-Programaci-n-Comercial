from django.shortcuts import render, redirect, get_object_or_404
from .models import Cliente, Proveedor 
from django.contrib import messages
from django.contrib.auth.decorators import login_required

@login_required
def lista_clientes(request):
    clientes = Cliente.objects.all()
    return render(request, "clientes/lista.html", {"clientes": clientes})

@login_required
def nuevo_cliente(request):
    if request.method == "POST":
        nombre = request.POST.get("nombre_completo")
        direccion = request.POST.get("direccion")
        telefono = request.POST.get("telefono")
        correo = request.POST.get("correo_electronico")
        Cliente.objects.create(
            nombre_completo=nombre,
            direccion=direccion,
            telefono=telefono,
            correo_electronico=correo
        )
        messages.success(request, "Cliente creado correctamente.")
        return redirect("clientes_lista")
    return render(request, "clientes/form.html", {"accion": "Nuevo"})

@login_required
def editar_cliente(request, id):
    cliente = get_object_or_404(Cliente, id=id)
    if request.method == "POST":
        cliente.nombre_completo = request.POST.get("nombre_completo")
        cliente.direccion = request.POST.get("direccion")
        cliente.telefono = request.POST.get("telefono")
        cliente.correo_electronico = request.POST.get("correo_electronico")
        cliente.save()
        messages.success(request, "Cliente actualizado correctamente.")
        return redirect("clientes_lista")
    return render(request, "clientes/form.html", {"accion": "Editar", "cliente": cliente})

@login_required
def eliminar_cliente(request, id):
    cliente = get_object_or_404(Cliente, id=id)
    cliente.delete()
    messages.success(request, "Cliente eliminado correctamente.")
    return redirect("clientes_lista")

@login_required
def lista_proveedores(request):
    proveedores = Proveedor.objects.all()
    return render(request, "proveedores/lista.html", {"proveedores": proveedores})

@login_required
def nuevo_proveedor(request):
    if request.method == "POST":
        nombre_empresa = request.POST.get("nombre_empresa")
        contacto_principal = request.POST.get("contacto_principal")
        telefono = request.POST.get("telefono")
        direccion = request.POST.get("direccion")

        Proveedor.objects.create(
            nombre_empresa=nombre_empresa,
            contacto_principal=contacto_principal,
            telefono=telefono,
            direccion=direccion,
        )
        messages.success(request, "Proveedor creado correctamente.")
        return redirect("proveedores_lista")

    return render(
        request,
        "proveedores/form.html",
        {"accion": "Nuevo", "proveedor": None},
    )

@login_required
def editar_proveedor(request, id):
    proveedor = get_object_or_404(Proveedor, id=id)

    if request.method == "POST":
        proveedor.nombre_empresa = request.POST.get("nombre_empresa")
        proveedor.contacto_principal = request.POST.get("contacto_principal")
        proveedor.telefono = request.POST.get("telefono")
        proveedor.direccion = request.POST.get("direccion")
        proveedor.save()

        messages.success(request, "Proveedor actualizado correctamente.")
        return redirect("proveedores_lista")

    return render(
        request,
        "proveedores/form.html",
        {"accion": "Editar", "proveedor": proveedor},
    )

@login_required
def eliminar_proveedor(request, id):
    proveedor = get_object_or_404(Proveedor, id=id)
    proveedor.delete()
    messages.success(request, "Proveedor eliminado correctamente.")
    return redirect("proveedores_lista")