from django.contrib import admin
from django.urls import path, include
from Gestion_Empresarial.views import dashboard, logout_view

urlpatterns = [
    path("admin/", admin.site.urls),

    # 🔥 PRIMERO los AUTH (para que Django los capture)
    path("accounts/", include("django.contrib.auth.urls")),

    # Logout personalizado
    path("logout/", logout_view, name="logout"),

    # 🔥 DESPUÉS tu dashboard (ruta base)
    path("", dashboard, name="dashboard"),

    # ❗ LAS DEMÁS RUTAS NO PUEDEN SER path("")
    path("", include("datosbase.urls")),
    path("", include("inventario.urls")),
    path("compras/", include("compras.urls")),
    path("ventas/", include("ventas.urls")),
    path("reportes/", include("reportes.urls")),
]
