from django.shortcuts import render
from ventas.models import PedidoVenta
from compras.models import OrdenCompra
from datosbase.models import Producto, Cliente, Proveedor
from django.contrib.auth import logout
from django.shortcuts import redirect
from django.contrib.auth.decorators import login_required

@login_required
def dashboard(request):
    total_ventas = PedidoVenta.objects.count()
    total_compras = OrdenCompra.objects.count()
    total_productos = Producto.objects.count()
    total_clientes = Cliente.objects.count()
    total_proveedores = Proveedor.objects.count()

    return render(request, "dashboard.html", {
        "total_ventas": total_ventas,
        "total_compras": total_compras,
        "total_productos": total_productos,
        "total_clientes": total_clientes,
        "total_proveedores": total_proveedores,
    })

def logout_view(request):
    logout(request)
    return redirect('/accounts/login/')