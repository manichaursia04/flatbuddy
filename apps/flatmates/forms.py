from django import forms
from .models import FlatmateListing, FlatmatePreference


class FlatmateListingForm(forms.ModelForm):
    class Meta:
        model = FlatmateListing
        fields = [
            'request_type', 'title', 'description', 'city', 'locality',
            'property_type', 'total_rent', 'budget_min', 'budget_max',
            'available_spaces', 'bedrooms', 'available_from', 'photo'
        ]
        widgets = {
            'request_type': forms.RadioSelect(attrs={'class': 'form-check-input'}),
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Need a roommate for furnished 2BHK in Vijay Nagar'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Describe your requirement, room details, or ideal flatmate...'}),
            'city': forms.TextInput(attrs={'class': 'form-control'}),
            'locality': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Vijay Nagar, Bhawarkua, Palasia'}),
            'property_type': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. 2 BHK Flat, Shared Room, PG'}),
            'total_rent': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'e.g. 16000'}),
            'budget_min': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '6000'}),
            'budget_max': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '10000'}),
            'available_spaces': forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'max': 6}),
            'bedrooms': forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'max': 6}),
            'available_from': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'photo': forms.FileInput(attrs={'class': 'form-control'}),
        }


class FlatmatePreferenceForm(forms.ModelForm):
    class Meta:
        model = FlatmatePreference
        fields = ['gender_pref', 'occupation_pref', 'food_pref', 'smoking_pref', 'pet_pref', 'lifestyle_tags']
        widgets = {
            'gender_pref': forms.Select(attrs={'class': 'form-select'}),
            'occupation_pref': forms.Select(attrs={'class': 'form-select'}),
            'food_pref': forms.Select(attrs={'class': 'form-select'}),
            'smoking_pref': forms.Select(attrs={'class': 'form-select'}),
            'pet_pref': forms.Select(attrs={'class': 'form-select'}),
            'lifestyle_tags': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Non-Smoker, Vegetarian, Clean, Early Riser'}),
        }
