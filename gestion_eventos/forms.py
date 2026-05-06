from django import forms
from .models import Evento, RegistroEvento, Usuario


class EventoForm(forms.ModelForm):
    class Meta:
        model = Evento
        fields = ["nombre", "descripcion", "fecha", "lugar", "categoria",
                  "capacidad_maxima", "organizador"]
        widgets = {
            "fecha": forms.DateTimeInput(attrs={"type": "datetime-local"}),
        }


class RegistroEventoForm(forms.ModelForm):
    class Meta:
        model = RegistroEvento
        fields = ["evento", "usuario", "estado", "notas"]