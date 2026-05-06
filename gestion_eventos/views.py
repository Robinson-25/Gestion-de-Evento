from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.utils import timezone
from django.db.models import Count, Q

from .models import Evento, Usuario, RegistroEvento
from .forms import EventoForm, RegistroEventoForm


# ─────────────────────────────────────────────
#  HELPER: stats globales para el inicio
# ─────────────────────────────────────────────
def _global_stats():
    ahora = timezone.now()
    return {
        "total": Evento.objects.count(),
        "este_mes": Evento.objects.filter(
            fecha__year=ahora.year, fecha__month=ahora.month
        ).count(),
        "registros": RegistroEvento.objects.filter(estado="confirmado").count(),
        "usuarios": Usuario.objects.count(),
    }


# ─────────────────────────────────────────────
#  LISTA DE EVENTOS
# ─────────────────────────────────────────────
def lista_eventos(request):
    eventos = Evento.objects.select_related("organizador").prefetch_related(
        "registroevento_set"
    )
    return render(request, "eventos/lista.html", {
        "eventos": eventos,
        "stats": _global_stats(),
    })


# ─────────────────────────────────────────────
#  DETALLE DE EVENTO
# ─────────────────────────────────────────────
def detalle_evento(request, pk):
    evento = get_object_or_404(Evento, pk=pk)
    registros = RegistroEvento.objects.filter(evento=evento).select_related("usuario")
    # Usuarios aún no registrados
    registrados_ids = registros.values_list("usuario_id", flat=True)
    usuarios_disponibles = Usuario.objects.exclude(pk__in=registrados_ids)

    return render(request, "eventos/detalle.html", {
        "evento": evento,
        "registros": registros,
        "usuarios_disponibles": usuarios_disponibles,
        "registros_confirmados": registros.filter(estado="confirmado").count(),
        "registros_pendientes": registros.filter(estado="pendiente").count(),
        "registros_cancelados": registros.filter(estado="cancelado").count(),
    })


# ─────────────────────────────────────────────
#  CREAR EVENTO
# ─────────────────────────────────────────────
def crear_evento(request):
    form = EventoForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "✅ Evento creado correctamente.")
        return redirect("eventos:lista")
    return render(request, "eventos/crear.html", {
        "form": form,
        "usuarios": Usuario.objects.all(),
    })


# ─────────────────────────────────────────────
#  EDITAR EVENTO
# ─────────────────────────────────────────────
def editar_evento(request, pk):
    evento = get_object_or_404(Evento, pk=pk)
    form = EventoForm(request.POST or None, instance=evento)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "✅ Evento actualizado.")
        return redirect("eventos:detalle", pk=pk)
    return render(request, "eventos/crear.html", {
        "form": form,
        "usuarios": Usuario.objects.all(),
        "editando": True,
        "evento": evento,
    })


# ─────────────────────────────────────────────
#  ELIMINAR EVENTO
# ─────────────────────────────────────────────
def eliminar_evento(request, pk):
    evento = get_object_or_404(Evento, pk=pk)
    if request.method == "POST":
        evento.delete()
        messages.success(request, "🗑 Evento eliminado.")
        return redirect("eventos:lista")
    return render(request, "eventos/confirmar_eliminar.html", {
        "objeto": evento.nombre,
        "tipo": "evento",
        "cancel_url": f"/eventos/{pk}/",
    })


# ─────────────────────────────────────────────
#  REGISTRAR USUARIO EN EVENTO (global)
# ─────────────────────────────────────────────
def registrar(request):
    form = RegistroEventoForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "✅ Usuario registrado en el evento.")
        return redirect("eventos:registrar")
    registros_recientes = RegistroEvento.objects.select_related(
        "usuario", "evento"
    ).order_by("-fecha_registro")[:10]
    return render(request, "eventos/registrar.html", {
        "form": form,
        "eventos": Evento.objects.all(),
        "usuarios": Usuario.objects.all(),
        "registros_recientes": registros_recientes,
    })


# ─────────────────────────────────────────────
#  REGISTRAR USUARIO DESDE DETALLE DE EVENTO
# ─────────────────────────────────────────────
def registrar_en_evento(request, pk):
    evento = get_object_or_404(Evento, pk=pk)
    if request.method == "POST":
        usuario_id = request.POST.get("usuario")
        estado = request.POST.get("estado", "pendiente")
        if usuario_id:
            usuario = get_object_or_404(Usuario, pk=usuario_id)
            RegistroEvento.objects.get_or_create(
                evento=evento, usuario=usuario,
                defaults={"estado": estado}
            )
            messages.success(request, f"✅ {usuario} registrado en {evento.nombre}.")
    return redirect("eventos:detalle", pk=pk)


# ─────────────────────────────────────────────
#  EDITAR REGISTRO
# ─────────────────────────────────────────────
def editar_registro(request, pk):
    registro = get_object_or_404(RegistroEvento, pk=pk)
    form = RegistroEventoForm(request.POST or None, instance=registro)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "✅ Registro actualizado.")
        return redirect("eventos:detalle", pk=registro.evento.pk)
    return render(request, "eventos/registrar.html", {
        "form": form,
        "eventos": Evento.objects.all(),
        "usuarios": Usuario.objects.all(),
        "editando": True,
    })


# ─────────────────────────────────────────────
#  ELIMINAR REGISTRO
# ─────────────────────────────────────────────
def eliminar_registro(request, pk):
    registro = get_object_or_404(RegistroEvento, pk=pk)
    evento_pk = registro.evento.pk
    if request.method == "POST":
        registro.delete()
        messages.success(request, "🗑 Registro eliminado.")
        return redirect("eventos:detalle", pk=evento_pk)
    return render(request, "eventos/confirmar_eliminar.html", {
        "objeto": f"{registro.usuario} en {registro.evento}",
        "tipo": "registro",
        "cancel_url": f"/eventos/{evento_pk}/",
    })


# ─────────────────────────────────────────────
#  CONSULTAS AVANZADAS
# ─────────────────────────────────────────────
def consultas_avanzadas(request):
    ahora = timezone.now()

    # ¿Cuántos eventos se llevan a cabo este mes?
    eventos_este_mes = Evento.objects.filter(
        fecha__year=ahora.year, fecha__month=ahora.month
    ).count()

    # Eventos más populares (por número de registros)
    eventos_populares = Evento.objects.annotate(
        num_registros=Count("registroevento")
    ).order_by("-num_registros")[:5]

    # Usuarios más activos (mayor participación)
    usuarios_activos = Usuario.objects.annotate(
        num_eventos=Count("registroevento")
    ).filter(num_eventos__gt=0).order_by("-num_eventos")[:5]

    # Eventos por organizador
    eventos_por_organizador = (
        Evento.objects.values(
            "organizador__nombre", "organizador__apellido"
        )
        .annotate(total=Count("pk"))
        .order_by("-total")
    )

    # Próximos eventos
    proximos_eventos = Evento.objects.filter(fecha__gte=ahora).order_by("fecha")[:5]

    # Consulta por evento específico
    evento_seleccionado = None
    registros_evento = confirmados_evento = pendientes_evento = 0
    evento_id = request.GET.get("evento_id")
    if evento_id:
        evento_seleccionado = get_object_or_404(Evento, pk=evento_id)
        qs = RegistroEvento.objects.filter(evento=evento_seleccionado)
        registros_evento = qs.count()
        confirmados_evento = qs.filter(estado="confirmado").count()
        pendientes_evento = qs.filter(estado="pendiente").count()

    return render(request, "eventos/consultas.html", {
        "stats": {
            "total_eventos": Evento.objects.count(),
            "eventos_este_mes": eventos_este_mes,
            "total_registros": RegistroEvento.objects.count(),
            "total_usuarios": Usuario.objects.count(),
        },
        "eventos_populares": eventos_populares,
        "usuarios_activos": usuarios_activos,
        "eventos_por_organizador": eventos_por_organizador,
        "proximos_eventos": proximos_eventos,
        "todos_eventos": Evento.objects.all(),
        "evento_seleccionado": evento_seleccionado,
        "registros_evento": registros_evento,
        "confirmados_evento": confirmados_evento,
        "pendientes_evento": pendientes_evento,
    })