import re
import unicodedata


def normalizar_nombre(texto: str) -> str:
    """
    Forma comparable de un nombre de artista: minúsculas, sin acentos y sin signos.
    "Beyoncé" -> "beyonce", "AC/DC" -> "ac dc". Conserva letras de otros alfabetos.
    """
    descompuesto = unicodedata.normalize("NFKD", texto)
    sin_marcas = "".join(c for c in descompuesto if not unicodedata.combining(c))
    return re.sub(r"[^\w]+", " ", sin_marcas.casefold()).strip()