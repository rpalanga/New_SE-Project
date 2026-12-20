import re
from django import forms
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import UploadedFile
from django.core.validators import FileExtensionValidator, RegexValidator
from catalog.models import Category, Product
from contacts.models import Contact
from django.contrib.auth import get_user_model
from django.conf import settings
from django.contrib.auth.forms import UserCreationForm

# Classi Tailwind dei campi: costanti FUORI dalla classe, scritte una volta e riusate
# (anche dal ProductForm nel giorno 8). input.css legge ../*/forms.py, quindi le classi vengono compilate.
# focus:* = bordo e anello indigo quando il campo è attivo; disabled:* = aspetto "bloccato"
INPUT_CLASSES = (
    "block w-full rounded-lg border border-slate-300 bg-white p-2.5 text-sm text-slate-900 "
    "focus:border-indigo-500 focus:ring-indigo-500 "
    "disabled:cursor-not-allowed disabled:bg-slate-100 disabled:text-slate-500"
)
# file:* = stile del bottone "Scegli file" dentro l'input (stesso scuro della sidebar)
FILE_CLASSES = (
    "block w-full cursor-pointer rounded-lg border border-slate-300 bg-white text-sm text-slate-900 "
    "file:ms-0 file:mr-3 file:border-0 file:bg-slate-800 file:px-4 file:py-2.5 file:text-slate-100 hover:file:bg-slate-700"
)

# GRANDEZZA MASSIMA IMG CARICABILE
MAX_IMG_MB = 4

code_validator = RegexValidator(
    regex=r"^[A-Za-z]{2,3}$",
    message="Il codice deve avere 2 o 3 lettere senza numeri o spazi (es. SE, TAV).",
)


# per poterla riusare sia in Product che in Category
def validate_image(img):

    if isinstance(img, UploadedFile):
        FileExtensionValidator(allowed_extensions=["jpg", "jpeg", "png", "webp"])(img)
        if img.size > MAX_IMG_MB * 1024 * 1024:
            raise ValidationError(f"L'immagine non può superare {MAX_IMG_MB} MB")
    return img


# Divide i campi in italiani e inglesi per mostrarli in due sezioni del form.
class EnglishFieldsMixin:
    """Divide i campi del form in italiani ed inglesi (quelli che finiscono con "_en").
    Si usa nei template: {% for field in form.italian_fields %} / {% for field in form.english_fields %}.
    """

    def italian_fields(self):
        return [field for field in self if not field.name.endswith("_en")]

    def english_fields(self):
        return [field for field in self if field.name.endswith("_en")]


class CategoryForm(EnglishFieldsMixin, forms.ModelForm):
    # "code" dichiarato a mano: SOSTITUISCE quello generato dal modello, per aggiungere
    # il validatore, il messaggio di "unique" e il widget con uppercase.
    # Niente max_length: la regex {2,3} controlla già la lunghezza (altrimenti 4 lettere = DUE errori).
    # maxlength nel widget = il browser non fa scrivere più di 3 caratteri.
    code = forms.CharField(
        label="Codice",
        validators=[code_validator],
        help_text="2 o 3 lettere, diverrà il prefisso dei codici prodotto(es. SE001, SE002).",
        error_messages={"unique": "Esiste già una categoria con questo codice."},
        widget=forms.TextInput(
            attrs={"class": INPUT_CLASSES + " uppercase", "maxlength": 3}
        ),
    )

    class Meta:
        model = Category
        fields = ["name", "code", "img", "description", "name_en", "description_en"]
        labels = {
            "name": "Nome",
            "img": "Immagine",
            "description": "Descrizione",
            "name_en": "Nome (inglese)",
            "description_en": "Descrizione (inglese)",
        }
        widgets = {
            "name": forms.TextInput(attrs={"class": INPUT_CLASSES}),
            "name_en": forms.TextInput(attrs={"class": INPUT_CLASSES}),
            # Textarea: testo su più righe (TextField). rows=4: altezza iniziale del box.
            "description": forms.Textarea(attrs={"class": INPUT_CLASSES, "rows": 4}),
            "description_en": forms.Textarea(attrs={"class": INPUT_CLASSES, "rows": 4}),
            "img": forms.ClearableFileInput(
                attrs={
                    "class": FILE_CLASSES,
                    "accept": "image/jpeg,image/png,image/webp",
                }
            ),
        }

    def __init__(self, *args, **kwargs):
        # rivedere questa parte
        super().__init__(*args, **kwargs)

        if (
            self.instance.pk
            and Product.all_objects.filter(category=self.instance).exists()
        ):

            self.fields["code"].disabled = True
            self.fields["code"].help_text = (
                "Non modificabile: la categoria ha gia dei prodotti con questo prefisso."
            )

    def clean_code(self):
        # parte dopo il validatore: qui il valore è gia 2-3 lettere e lo salva in maiuscolo
        return self.cleaned_data["code"].upper()

    def clean_img(self):
        return validate_image(self.cleaned_data.get("img"))


class ProductForm(EnglishFieldsMixin, forms.ModelForm):

    class Meta:
        model = Product
        fields = [
            "name",
            "category",
            "description",
            "available",
            "img",
            "name_en",
            "description_en",
        ]
        labels = {
            "name": "Nome",
            "name_en": "Nome (inglese)",
            "img": "Immagine",
            "available": "Disponibilità",
            "description": "Descrizione",
            "description_en": "Descrizione (inglese)",
            "category": "Categoria di riferimento",
        }
        widgets = {
            "name": forms.TextInput(attrs={"class": INPUT_CLASSES}),
            "name_en": forms.TextInput(attrs={"class": INPUT_CLASSES}),
            "img": forms.ClearableFileInput(
                attrs={
                    "class": FILE_CLASSES,
                    "accept": "image/jpeg,image/png,image/webp",
                }
            ),
            "available": forms.CheckboxInput(
                attrs={"class": "size-4 cursor-pointer accent-indigo-600"}
            ),
            "description": forms.Textarea(attrs={"class": INPUT_CLASSES}),
            "description_en": forms.Textarea(attrs={"class": INPUT_CLASSES}),
            "category": forms.Select(attrs={"class": INPUT_CLASSES}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["category"].queryset = Category.objects.order_by("name")
        self.fields["category"].empty_label = "Scegli una categoria per proseguire"

        # instance.pk si usa perchè il prodotto esiste già, siamo in Modifica(categoria bloccata)
        # disabled sul cambpo tendiana e Django ignorano quello inviato ma prendono quello salvato
        if self.instance.pk:
            self.fields["category"].disabled = True
            self.fields["category"].help_text = (
                "Non modificabile il codice prodotto dipende dalla categoria."
            )

        else:
            self.fields["category"].help_text = (
                "Il codice prodotto viene creato dal prefisso della categoria (es. SE007)."
            )

    def clean_img(self):
        return validate_image(self.cleaned_data.get("img"))


phone_validator = RegexValidator(
    regex=r"^\+?[0-9 ]{6,20}$",
    message="Inserisci un numero valido: solo cifre e spazi, con + facoltativo davanti.",
)


class ContactForm(forms.ModelForm):
    class Meta:
        model = Contact
        fields = ["name", "email", "cell", "address"]
        labels = {
            "name": "Nome",
            "email": "Email",
            "cell": "Telefono",
            "address": "Indirizzo",
        }
        widgets = {
            "name": forms.TextInput(attrs={"class": INPUT_CLASSES}),
            "email": forms.EmailInput(attrs={"class": INPUT_CLASSES}),
            "cell": forms.TextInput(attrs={"class": INPUT_CLASSES, "type": "tel"}),
            "address": forms.TextInput(attrs={"class": INPUT_CLASSES}),
        }

    def clean_cell(self):
        cell = self.cleaned_data["cell"].strip()
        phone_validator(cell)
        return cell


class ProfileForm(forms.ModelForm):
    class Meta:
        model = get_user_model()
        fields = ["username", "first_name", "last_name", "email"]
        labels = {
            "username": "Nome utente (per l'accesso)",
            "first_name": "Nome",
            "last_name": "Cognome",
            "email": "Email",
        }
        widgets = {
            "username": forms.TextInput(
                attrs={"class": INPUT_CLASSES, "autocomplete": "username"}
            ),
            "first_name": forms.TextInput(
                attrs={"class": INPUT_CLASSES, "autocomplete": "given-name"}
            ),
            "last_name": forms.TextInput(
                attrs={"class": INPUT_CLASSES, "autocomplete": "family-name"}
            ),
            "email": forms.EmailInput(
                attrs={"class": INPUT_CLASSES, "autocomplete": "email"}
            ),
        }


class DashboardUserForm(UserCreationForm):
    """Crea un profilo normale: niente /admin, niente pagina Utenti."""

    # Eredita del Meta di Django: tiene la gestione speciale del campo username
    class Meta(UserCreationForm.Meta):
        model = get_user_model()
        fields = ["username", "first_name", "last_name", "email"]
        labels = {
            "username": "Nome utente (per l'accesso)",
            "first_name": "Nome",
            "last_name": "Cognome",
            "email": "Email",
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Stesse classi Tailwind su tutti i campi, comprese le due password
        for field in self.fields.values():
            field.widget.attrs["class"] = INPUT_CLASSES
            
    def clean(self):
        # Prima controlli di Django (le due password coincidono?)
        cleaned_data = super().clean()
        count = get_user_model().objects.filter(is_superuser=False).count()
        if count >= settings.MAX_DASHBOARD_USERS:
            raise ValidationError(f"Hai già creato il massimo di {settings.MAX_DASHBOARD_USERS} profili")
        return cleaned_data


# =======2FA========
# Codice a 6 cifre generato dall'app di autenticazione (TOTP)
class OTPTokenForm(forms.Form):
    token = forms.CharField(
        label="Codice a 6 cifre",
        max_length=6,
        # ^\d{6}$ = ESATTAMENTE 6 cifre, dall'inizio alla fine (occhio al quantificatore {6}!)
        validators=[
            RegexValidator(r"^\d{6}$", "Inserisci le 6 cifre mostrate dall'app.")
        ],
        widget=forms.TextInput(
            attrs={
                "class": INPUT_CLASSES + " text-center tracking-widest",
                # inputmode=numeric → sul telefono si apre il tastierino numerico
                "inputmode": "numeric",
                # one-time-code → iOS/Android propongono il codice da soli
                "autocomplete": "one-time-code",
                "autofocus": True,
            }
        ),
    )


class OTPVerifyForm(forms.Form):
    token = forms.CharField(
        label="Codice di verifica",
        max_length=16,
        widget=forms.TextInput(
            attrs={
                "class": INPUT_CLASSES + " text-center tracking-widest",
                "autocomplete": "one-time-code",
                "autofocus": True,
            }
        ),
    )

    def clean_token(self):
        # Ripulisce PRIMA di controllare: via spazi (anche in mezzo) e tutto minuscolo,
        # perché i codici di riserva sono minuscoli ma l'utente potrebbe scriverli in maiuscolo
        token = self.cleaned_data["token"].replace(" ", "").lower()
        # \d{6} = app  |  [a-z2-7]{8} = codice di riserva (alfabeto base32)
        if not re.fullmatch(r"\d{6}|[a-z2-7]{8}", token):
            raise ValidationError(
                "Inserisci le 6 cifre dell'app o un codice di riserva."
            )
        return token
