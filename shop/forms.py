from django import forms
from .models import LessonMaterial


class LessonMaterialForm(forms.ModelForm):
    class Meta:
        model = LessonMaterial
        fields = ['top_text', 'image1', 'image2', 'bottom_text']
        widgets = {
            'top_text': forms.Textarea(attrs={'class': 'form-control', 'rows': 5, 'placeholder': 'Основна інформація (текст)'}),
            'bottom_text': forms.Textarea(attrs={'class': 'form-control', 'rows': 5, 'placeholder': 'Додатковий текст після зображень'}),
        }