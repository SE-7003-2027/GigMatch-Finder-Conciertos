import os

from dotenv import load_dotenv

# Centraliza las variables de entorno para no llamar a os.getenv() por todo el código.
load_dotenv()

LASTFM_API_KEY: str | None = os.getenv("LASTFM_API_KEY")