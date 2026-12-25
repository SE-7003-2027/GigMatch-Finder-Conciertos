import os

from dotenv import load_dotenv

# Centraliza las variables de entorno para no llamar a os.getenv() por todo el código.
load_dotenv()

# Correo o URL de contacto que MusicBrainz pide en el User-Agent (no es una API key)
MUSICBRAINZ_CONTACT: str | None = os.getenv("MUSICBRAINZ_CONTACT")
