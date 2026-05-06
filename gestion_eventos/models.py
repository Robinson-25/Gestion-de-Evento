from django.db import models
from django.utils import timezone


class Usuario(models.Model):
    nombre = models.CharField(max_length=100)
    apellido = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    telefono = models.CharField(max_length=20, blank=True)
    fecha_registro = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.nombre} {self.apellido}"

    class Meta:
        verbose_name = "Usuario"
        verbose_name_plural = "Usuarios"
        ordering = ["nombre"]


class Evento(models.Model):
    CATEGORIAS = [
        ("Tecnología", "Tecnología"),
        ("Arte", "Arte"),
        ("Negocios", "Negocios"),
        ("Educación", "Educación"),
        ("Deporte", "Deporte"),
        ("Otro", "Otro"),
    ]

    nombre = models.CharField(max_length=200)
    descripcion = models.TextField(blank=True)
    fecha = models.DateTimeField()
    lugar = models.CharField(max_length=200, blank=True)
    categoria = models.CharField(max_length=50, choices=CATEGORIAS, blank=True)
    capacidad_maxima = models.PositiveIntegerField(null=True, blank=True)
    organizador = models.ForeignKey(
        Usuario, on_delete=models.CASCADE, related_name="eventos_organizados"
    )
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.nombre

    class Meta:
        verbose_name = "Evento"
        verbose_name_plural = "Eventos"
        ordering = ["-fecha"]


class RegistroEvento(models.Model):
    ESTADOS = [
        ("pendiente", "Pendiente"),
        ("confirmado", "Confirmado"),
        ("cancelado", "Cancelado"),
    ]

    evento = models.ForeignKey(Evento, on_delete=models.CASCADE)
    usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE)
    fecha_registro = models.DateTimeField(auto_now_add=True)
    estado = models.CharField(max_length=20, choices=ESTADOS, default="pendiente")
    notas = models.TextField(blank=True)

    def __str__(self):
        return f"{self.usuario} → {self.evento}"

    class Meta:
        verbose_name = "Registro de Evento"
        verbose_name_plural = "Registros de Eventos"
        unique_together = ("evento", "usuario")  # un usuario no puede registrarse dos veces
        ordering = ["-fecha_registro"]