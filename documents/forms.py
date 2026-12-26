from django import forms
from .models import Document

MAX_PDF_SIZE_MB = 20


class DocumentUploadForm(forms.ModelForm):
    class Meta:
        model = Document
        fields = ["title", "file"]
        widgets = {
            "title": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Enter document title",
                }
            ),
            "file": forms.FileInput(
                attrs={
                    "class": "form-control",
                    "accept": "application/pdf,.pdf",
                }
            ),
        }

    def clean_file(self):
        uploaded_file = self.cleaned_data.get("file")
        if not uploaded_file:
            return uploaded_file

        if not uploaded_file.name.lower().endswith(".pdf"):
            raise forms.ValidationError("Only PDF files are allowed.")

        max_bytes = MAX_PDF_SIZE_MB * 1024 * 1024
        if uploaded_file.size > max_bytes:
            raise forms.ValidationError(
                f"File size must be {MAX_PDF_SIZE_MB} MB or less."
            )

        return uploaded_file