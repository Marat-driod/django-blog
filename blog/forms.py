from django import forms

from .models import Article


class ArticleForm(forms.ModelForm):
    class Meta:
        model = Article
        fields = ["title", "content", "tags", "is_published"]
        widgets = {"tags": forms.CheckboxSelectMultiple()}

    def clean_title(self):
        title = self.cleaned_data["title"].strip()
        if len(title) < 5:
            raise forms.ValidationError(
                "Заголовок должен быть не короче 5 символов."
            )
        return title
