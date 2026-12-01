from django import forms
from .models import Employee


class EmployeeForm(forms.ModelForm):
    # При создании нового сотрудника требуем пароль
    password = forms.CharField(
        label="Пароль", widget=forms.PasswordInput, required=False
    )
    password_confirm = forms.CharField(
        label="Повторите пароль", widget=forms.PasswordInput, required=False
    )

    class Meta:
        model = Employee
        fields = [
            "username",
            "full_name",
            "position",
            "department",
            "is_head",
            "email",
            "phone",
            "hired_at",
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if not self.instance.pk:  # Если создаем нового
            self.fields["password"].required = True

        for f in self.fields.values():
            f.widget.attrs.setdefault("class", "form-control")

    def save(self, commit=True):
        employee = super().save(commit=False)
        password = self.cleaned_data.get("password")
        if password:
            employee.set_password(password)  # Хэшируем пароль
        if commit:
            employee.save()
        return employee

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        password_confirm = cleaned_data.get("password_confirm")

        # Теперь эта строка сработает, так как поле password_confirm существует
        if password or password_confirm:
            if password != password_confirm:
                self.add_error("password_confirm", "Пароли не совпадают.")

        if cleaned_data.get("is_head") and not cleaned_data.get("department"):
            self.add_error(
                "department", "Для начальника отдела укажите наименование отдела."
            )

        return cleaned_data
