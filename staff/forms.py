from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import Employee


class EmployeeForm(forms.ModelForm):
    # При создании нового сотрудника требуем пароль
    password = forms.CharField(widget=forms.PasswordInput, required=False, label='Пароль')

    class Meta:
        model = Employee
        fields = ['username', 'full_name', 'position', 'department', 'is_head', 'email', 'phone', 'hired_at']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if not self.instance.pk:  # Если создаем нового
            self.fields['password'].required = True

        for f in self.fields.values():
            f.widget.attrs.setdefault('class', 'form-control')

    def save(self, commit=True):
        employee = super().save(commit=False)
        password = self.cleaned_data.get('password')
        if password:
            employee.set_password(password)  # Хэшируем пароль
        if commit:
            employee.save()
        return employee