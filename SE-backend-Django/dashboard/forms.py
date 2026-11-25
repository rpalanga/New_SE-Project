from django import forms 
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import UploadedFile
from django.core.validators import FileExtensionValidator, RegexValidator
from catalog.models import Category, Product

# focus:* = bordo e anello indigo quando il campo è attivo; disabled:* = aspetto "bloccato"
INPUT_CLASSES = (
    "block w-full rounded-lg border border-slate-300 bg-white p-2.5 text-sm text-slate-900 "
    "focus:border-indigo-500 focus:ring-indigo-500 "
    "disabled:cursor-not-allowed disabled:bg-slate-100 disabled:text-slate-500"
)
# file:* = stile del bottone "Scegli file" dentro l'input (stesso scuro della sidebar)
FILE_CLASSES = (
    "block w-full cursor-pointer rounded-lg border border-slate-300 bg-white text-sm text-slate-900 "
    "file:mr-4 file:border-0 file:bg-slate-800 file:px-4 file:py-2.5 file:text-slate-100 hover:file:bg-slate-700"
)

#GRANDEZZA MASSIMA IMG CARICABILE
MAX_IMG_MB = 4

code_validator = RegexValidator(
    regex=r"^[A-Za-z]{2,3}$",
    message="Il codice deve avere 2 o 3 lettere senza numeri o spazi (es. SE, TAV).",
)

class CategoryForm(forms.ModelForm):
    
    code = forms.CharField(
        label="Codice",
        validators=[code_validator],
        help_text="2 o 3 lettere, diverrà il prefisso dei codici prodotto(es. SE001, SE002).",
        error_messages={"unique": "Esiste già una categoria con questo codice."},
        widget=forms.TextInput(attrs={"class": INPUT_CLASSES + " uppercase", "maxlength": 3}),
        
    )
    
    class Meta:
        model = Category
        fields = ["name", "code", "img"]
        labels = {"name": "Nome", "img": "Immagine"}
        widgets = {
            "name": forms.TextInput(attrs={"class" : INPUT_CLASSES}),
            "img": forms.ClearableFileInput(attrs={"class": FILE_CLASSES, "accept":
                "image/jpeg,image/png,image/webp"}),      
            }
        
    def __init__(self, *args, **kwargs):
        #rivedere questa parte
        super().__init__(*args, **kwargs)
        
        if self.instance.pk and Product.all_objects.filter(category=self.instance).exists():
            
            self.fields["code"].disabled = True
            self.fields["code"].help_text = "Non modificabile: la categoria ha gia dei prodotti con questo prefisso."
            
    def clean_code(self):
        #parte dopo il validatore: qui il valore è gia 2-3 lettere e lo salva in maiuscolo
        return self.cleaned_data["code"].upper()
    
    def clean_img(self):
        img = self.cleaned_data.get("img")
        
        if isinstance(img, UploadedFile):
            FileExtensionValidator(allowed_extensions=["jpg", "jpeg", "png", "webp"])(img)
            
            if img.size > MAX_IMG_MB * 1024 * 1024:
                raise ValidationError(f"L'immagine non può superare {MAX_IMG_MB} MB")
        return img

