from django import forms
from .models import Property


class PropertyForm(forms.ModelForm):
    class Meta:
        model = Property
        fields = [
            'title', 'category', 'city', 'locality', 'private_address',
            'monthly_rent', 'security_deposit', 'bedrooms', 'bathrooms',
            'area_sqft', 'furnishing', 'available_date', 'amenities',
            'description', 'contact_preference'
        ]
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. 2 BHK Fully Furnished Flat in Vijay Nagar'}),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'city': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Indore'}),
            'locality': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Vijay Nagar, Bhawarkua, Palasia'}),
            'private_address': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Full house/flat number (kept private)'}),
            'monthly_rent': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '15000'}),
            'security_deposit': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '30000'}),
            'bedrooms': forms.NumberInput(attrs={'class': 'form-control', 'min': 0, 'max': 10}),
            'bathrooms': forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'max': 10}),
            'area_sqft': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '1100'}),
            'furnishing': forms.Select(attrs={'class': 'form-select'}),
            'available_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'amenities': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Wi-Fi, AC, Parking, Washing Machine, Lift'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Describe the property, nearby landmarks, rules...'}),
            'contact_preference': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Chat & Enquiry'}),
        }
