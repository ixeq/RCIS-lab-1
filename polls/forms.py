from django import forms
from .models import Question

class QuestionForm(forms.ModelForm):
    short_description = forms.CharField(
        widget=forms.Textarea(attrs={'rows': 2, 'placeholder': 'Краткое описание (до 300 символов)'}),
        max_length=300
    )
    full_description = forms.CharField(
        widget=forms.Textarea(attrs={'rows': 4, 'placeholder': 'Полное описание вопроса'}),
        max_length=2000
    )
    image = forms.ImageField(required=False)
    lifetime_hours = forms.IntegerField(
        min_value=1,
        max_value=720,  # до 30 дней
        initial=24,
        help_text="Время жизни опроса в часах (1–720)"
    )
    
    # Динамические поля для вариантов ответов
    choice1 = forms.CharField(max_length=200, label="Вариант 1", widget=forms.TextInput(attrs={'placeholder': 'Обязательный'}))
    choice2 = forms.CharField(max_length=200, label="Вариант 2", widget=forms.TextInput(attrs={'placeholder': 'Обязательный'}))
    choice3 = forms.CharField(max_length=200, label="Вариант 3", required=False, widget=forms.TextInput(attrs={'placeholder': 'Опционально'}))
    choice4 = forms.CharField(max_length=200, label="Вариант 4", required=False, widget=forms.TextInput(attrs={'placeholder': 'Опционально'}))

    class Meta:
        model = Question
        fields = ['title', 'short_description', 'full_description', 'image', 'lifetime_hours']