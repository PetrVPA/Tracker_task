from django import forms
from .models import Employee


class EmployeeForm(forms.ModelForm):
    class Meta:
        model = Employee
        fields = ['full_name', 'position', 'department', 'is_head',
                  'email', 'phone', 'hired_at', 'is_active', 'user']
        widgets = {
            'hired_at': forms.DateInput(attrs={'type': 'date'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for f in self.fields.values():
            css = 'form-check-input' if isinstance(f.widget, forms.CheckboxInput) else 'form-control'
            f.widget.attrs.setdefault('class', css)

    def clean(self):
        cleaned = super().clean()
        if cleaned.get('is_head') and not cleaned.get('department'):
            self.add_error('department',
                           'Для начальника отдела укажите наименование отдела.')
        return cleaned