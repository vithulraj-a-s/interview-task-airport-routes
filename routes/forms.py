from django import forms
from .models import AirportNode, Route

class RouteForm(forms.Form):
    source_code = forms.CharField(max_length=10, label="Source Airport Code")
    destination_code = forms.CharField(max_length=10, label="Destination Airport Code")
    position = forms.ChoiceField(choices=Route.POSITION_CHOICES, label="Position (Left/Right)")
    duration = forms.IntegerField(label="Duration")

    def clean_source_code(self):
        code = self.cleaned_data['source_code'].upper()
        return code

    def clean_destination_code(self):
        code = self.cleaned_data['destination_code'].upper()
        return code

    def clean(self):
        cleaned_data = super().clean()
        source_code = cleaned_data.get('source_code')
        position = cleaned_data.get('position')
        
        if source_code and position:
            try:
                source = AirportNode.objects.get(code=source_code)
                if Route.objects.filter(source=source, position=position).exists():
                    raise forms.ValidationError(f"Airport {source_code} already has a {position} route.")
            except AirportNode.DoesNotExist:
                pass
        return cleaned_data

class NthNodeForm(forms.Form):
    root_node = forms.CharField(max_length=10, label="Starting Airport Code")
    direction = forms.ChoiceField(choices=[('left', 'Left'), ('right', 'Right')], label="Direction")
    n = forms.IntegerField(min_value=1, label="N (Steps)")

    def clean_root_node(self):
        return self.cleaned_data['root_node'].upper()

class ShortestRouteForm(forms.Form):
    airport1_code = forms.CharField(max_length=10, label="Airport 1 Code")
    airport2_code = forms.CharField(max_length=10, label="Airport 2 Code")

    def clean_airport1_code(self):
        return self.cleaned_data['airport1_code'].upper()
        
    def clean_airport2_code(self):
        return self.cleaned_data['airport2_code'].upper()
