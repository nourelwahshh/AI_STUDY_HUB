from django import forms
from .models import Note, Category, Tag


class NoteForm(forms.ModelForm):
    tags_input = forms.CharField(
        required=False,
        help_text="Comma-separated tags, e.g. django, exam, chapter1",
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "django, exam, chapter1"}),
    )

    class Meta:
        model = Note
        fields = ["title", "content", "category"]
        widgets = {
            "title": forms.TextInput(attrs={"class": "form-control", "placeholder": "Note title"}),
            "content": forms.Textarea(attrs={"class": "form-control", "rows": 8}),
            "category": forms.Select(attrs={"class": "form-select"}),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        if user is not None:
            self.fields["category"].queryset = Category.objects.filter(user=user)
        if self.instance.pk:
            self.fields["tags_input"].initial = ", ".join(t.name for t in self.instance.tags.all())

    def save_tags(self, note):
        raw = self.cleaned_data.get("tags_input", "")
        names = [n.strip() for n in raw.split(",") if n.strip()]
        tag_objs = []
        for name in names:
            tag, _ = Tag.objects.get_or_create(name__iexact=name, defaults={"name": name})
            tag_objs.append(tag)
        note.tags.set(tag_objs)


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ["name"]
        widgets = {"name": forms.TextInput(attrs={"class": "form-control", "placeholder": "Category name"})}
