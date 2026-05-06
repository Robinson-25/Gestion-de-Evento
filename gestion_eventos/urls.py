from django.urls import path
from . import views

app_name = "eventos"

urlpatterns = [
    # Eventos CRUD
    path("", views.lista_eventos, name="lista"),
    path("crear/", views.crear_evento, name="crear"),
    path("<int:pk>/", views.detalle_evento, name="detalle"),
    path("<int:pk>/editar/", views.editar_evento, name="editar"),
    path("<int:pk>/eliminar/", views.eliminar_evento, name="eliminar"),

    # Registros
    path("registrar/", views.registrar, name="registrar"),
    path("<int:pk>/registrar/", views.registrar_en_evento, name="registrar_en_evento"),
    path("registro/<int:pk>/editar/", views.editar_registro, name="editar_registro"),
    path("registro/<int:pk>/eliminar/", views.eliminar_registro, name="eliminar_registro"),

    # Consultas avanzadas
    path("consultas/", views.consultas_avanzadas, name="consultas"),
]