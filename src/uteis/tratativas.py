import re
import unicodedata


def remover_acentos(texto):
    return "".join(
        c
        for c in unicodedata.normalize("NFD", texto)
        if unicodedata.category(c) != "Mn"
    )


def padronizar_texto(texto):
    texto = remover_acentos(texto)
    texto = texto.lower().strip()
    texto = re.sub(r"\s+", " ", texto)
    texto = re.sub(r"[^a-z0-9\s]", "", texto)
    return texto