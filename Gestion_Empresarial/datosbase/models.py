from django.db import models
from django.core.validators import MinValueValidator, EmailValidator

class Cliente(models.Model):
    nombre_completo = models.CharField("Nombre completo", max_length=150)
    direccion = models.CharField("Dirección", max_length=255, blank=True)
    telefono = models.CharField("Teléfono", max_length=30, blank=True)
    correo_electronico = models.EmailField("Correo electrónico", validators=[EmailValidator()], blank=True)

    class Meta:
        verbose_name = "Cliente"
        verbose_name_plural = "Clientes"

    def __str__(self):
        return self.nombre_completo


class Proveedor(models.Model):
    nombre_empresa = models.CharField("Nombre de la empresa", max_length=150)
    contacto_principal = models.CharField("Contacto principal", max_length=150, blank=True)
    telefono = models.CharField("Teléfono", max_length=30, blank=True)
    direccion = models.CharField("Dirección", max_length=255, blank=True)

    class Meta:
        verbose_name = "Proveedor"
        verbose_name_plural = "Proveedores"

    def __str__(self):
        return self.nombre_empresa


class Categoria(models.Model):
    nombre = models.CharField("Nombre de la categoría", max_length=100, unique=True)
    descripcion = models.TextField("Descripción", blank=True)

    class Meta:
        verbose_name = "Categoría"
        verbose_name_plural = "Categorías"

    def __str__(self):
        return self.nombre


class Producto(models.Model):
    codigo = models.CharField("Código de producto", max_length=30, unique=True)
    nombre = models.CharField("Nombre del producto", max_length=150)
    descripcion = models.TextField("Descripción", blank=True)
    precio_venta = models.DecimalField("Precio de venta", max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    precio_compra = models.DecimalField("Precio de compra", max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    cantidad_en_inventario = models.PositiveIntegerField("Cantidad en inventario", default=0)
    proveedor = models.ForeignKey(Proveedor, verbose_name="Proveedor", on_delete=models.SET_NULL, null=True, blank=True)
    categoria = models.ForeignKey(Categoria, verbose_name="Categoría", on_delete=models.SET_NULL, null=True, blank=True)

    class Meta:
        verbose_name = "Producto"
        verbose_name_plural = "Productos"

    def __str__(self):
        return f"{self.codigo} - {self.nombre}"
