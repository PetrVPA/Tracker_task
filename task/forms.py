from django import forms
from .models import Task


class TaskForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = [
            "title",
            "description",
            "parent",
            "assignee",
            "author",
            "status",
            "priority",
            "deadline",
        ]
        widgets = {
            "deadline": forms.DateInput(attrs={"type": "date"}),
            "description": forms.Textarea(attrs={"rows": 4}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # нельзя выбрать себя родителем
        if self.instance and self.instance.pk:
            self.fields["parent"].queryset = Task.objects.exclude(pk=self.instance.pk)
        for f in self.fields.values():
            f.widget.attrs.setdefault("class", "form-control")
