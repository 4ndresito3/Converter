import json
from collections import Counter

from django import forms


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if not key.strip():
            raise forms.ValidationError("Las claves no pueden estar vacías.")
        if key in result:
            raise forms.ValidationError('La clave «%(key)s» está repetida.', params={"key": key})
        result[key] = value
    return result


class DictionaryEditorForm(forms.Form):
    campos = forms.CharField(
        label="Contenido JSON",
        widget=forms.Textarea(attrs={"rows": 16, "spellcheck": "false"}),
    )

    def clean_campos(self):
        try:
            data = json.loads(self.cleaned_data["campos"], object_pairs_hook=unique_keys)
        except (ValueError, RecursionError):
            raise forms.ValidationError("Introduce un JSON válido.")
        if not isinstance(data, dict) or any(
            not isinstance(values, list)
            or any(not isinstance(value, str) for value in values)
            for values in data.values()
        ):
            raise forms.ValidationError("Cada clave debe contener una lista de textos.")
        return data


def validate_dictionary_values(current, proposed):
    """Keep the existing keys, while allowing additions, edits and deletions of values."""
    errors = []
    for key in current.keys() - proposed.keys():
        errors.append({"key": key, "message": "No se puede eliminar esta clave."})
    for key in proposed.keys() - current.keys():
        errors.append({"key": key, "message": "No se pueden añadir ni renombrar claves."})
    for key in current.keys() & proposed.keys():
        # Preserve legacy empty strings, but reject new empty input boxes.
        existing_blanks = Counter(value for value in current[key] if not value.strip())
        for index, value in enumerate(proposed[key]):
            if value.strip():
                continue
            if existing_blanks[value]:
                existing_blanks[value] -= 1
            else:
                errors.append({"key": key, "index": index, "message": "Escribe un valor o elimina este campo."})
    return errors
