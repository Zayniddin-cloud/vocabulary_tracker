from django import forms
from .models import Vocabulary


class BulkVocabularyForm(forms.Form):
    """
    Ko'p qatorli so'z qo'shish formasi
    Format: apple - olma (har bir qatorda)
    """
    words_text = forms.CharField(
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 15,
            'placeholder': '''So'zlarni quyidagi formatda kiriting (har bir qatorda):

apple - olma
book - kitob
cat - mushuk
dog - it
house - uy

Eslatma: Har bir qatorda inglizcha so'z, tire (-), va o'zbekcha tarjima bo'lishi kerak.'''
        }),
        label="So'zlarni kiriting",
        required=True
    )

    def clean_words_text(self):
        """
        So'zlarni validatsiya qilish va tozalash
        """
        text = self.cleaned_data['words_text']
        lines = text.strip().split('\n')

        cleaned_words = []
        errors = []

        for line_num, line in enumerate(lines, 1):
            line = line.strip()

            # Bo'sh qatorlarni o'tkazib yuborish
            if not line:
                continue

            # Tire bilan bo'lingan so'zlarni tekshirish
            if '-' not in line:
                errors.append(f"Qator {line_num}: Tire (-) topilmadi. Format: inglizcha - o'zbekcha")
                continue

            parts = line.split('-', 1)  # Faqat birinchi tire bo'yicha bo'lish

            if len(parts) != 2:
                errors.append(f"Qator {line_num}: Noto'g'ri format")
                continue

            english = parts[0].strip()
            uzbek = parts[1].strip()

            # Bo'sh maydonlarni tekshirish
            if not english or not uzbek:
                errors.append(f"Qator {line_num}: Inglizcha yoki o'zbekcha so'z bo'sh")
                continue

            # Juda uzun so'zlarni tekshirish
            if len(english) > 200 or len(uzbek) > 200:
                errors.append(f"Qator {line_num}: So'z juda uzun (maksimum 200 belgi)")
                continue

            cleaned_words.append({
                'english': english.lower(),
                'uzbek': uzbek.lower()
            })

        # Agar xatolar bo'lsa
        if errors:
            raise forms.ValidationError('\n'.join(errors))

        # Agar hech qanday to'g'ri so'z yo'q bo'lsa
        if not cleaned_words:
            raise forms.ValidationError("Hech qanday to'g'ri so'z topilmadi!")

        return cleaned_words


class SingleVocabularyForm(forms.ModelForm):
    """
    Bitta so'z qo'shish formasi (keyinchalik kerak bo'lishi mumkin)
    """

    class Meta:
        model = Vocabulary
        fields = ['english_word', 'uzbek_translation']
        widgets = {
            'english_word': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Inglizcha so\'z'
            }),
            'uzbek_translation': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'O\'zbekcha tarjima'
            }),
        }