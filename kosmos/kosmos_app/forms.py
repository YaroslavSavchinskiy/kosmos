from django import forms
from .models import Stars, Planets

class StarForm(forms.ModelForm):
    class Meta:
        model = Stars
        fields = ['name', 'constellations_id', 'type', 'magnitude', 'distance_ly', 'notes']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-input'}),
            'type': forms.TextInput(attrs={'class': 'form-input'}),
            'magnitude': forms.NumberInput(attrs={'class': 'form-input', 'step': '0.01'}),
            'distance_ly': forms.NumberInput(attrs={'class': 'form-input', 'step': '0.01'}),
            'notes': forms.Textarea(attrs={'class': 'form-input', 'rows': 3}),
        }

class PlanetForm(forms.ModelForm):
    class Meta:
        model = Planets
        fields = ['name', 'type', 'star_id', 'mass_earth', 'discovery_year', 'notes']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-input'}),
            'type': forms.TextInput(attrs={'class': 'form-input'}),
            'mass_earth': forms.NumberInput(attrs={'class': 'form-input', 'step': '0.001'}),
            'discovery_year': forms.NumberInput(attrs={'class': 'form-input'}),
            'notes': forms.Textarea(attrs={'class': 'form-input', 'rows': 3}),
        }