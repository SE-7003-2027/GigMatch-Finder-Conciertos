from pydantic import BaseModel, ConfigDict, Field
from datetime import datetime
from pydantic.alias_generators import to_camel

# ==========================================
# ESQUEMAS DE TOKEN
# ==========================================
class TokenBase(BaseModel):
    accessToken: str
    refreshToken: str
    expiresAt: datetime

class TokenCreate(TokenBase):
    idSpotify: str

class TokenOut(TokenBase):
    idSpotify: str
    
    # Esto permite que Pydantic lea directamente el modelo de SQLAlchemy
    model_config = ConfigDict(from_attributes=True)


# ==========================================
# ESQUEMAS DE USUARIO
# ==========================================
class UsuarioBase(BaseModel):
    idSpotify: str
    nombre: str

class UsuarioCreate(UsuarioBase):
    pass

class UsuarioOut(UsuarioBase):
    
    model_config = ConfigDict(from_attributes=True)


# ==========================================
# ESQUEMAS DEL TOP ARTISTAS
# ==========================================
class ArtistaOut(BaseModel):
    """
    Filtra la respuesta de la API de Spotify para enviar al frontend de 
    GigMatch únicamente los datos necesarios que serviran para crear la GUI,
    optimizando así el consumo de red.
    """
    id_spotify: str     # Id del artista/banda respecto a la bd de Spotify
    nombre: str         # Nombre artistico (pseudonimo) registrado
    generos: list[str]  # Generos asociados a su musica
    imagen_url: str     # URL de la fotografia asociada

# ==========================================
# ESQUEMAS DE UBICACIÓN
# ==========================================
class UbicacionOut(BaseModel):
    # Formato de respuesta de la API de geolocalización (IP-API o manual)
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)

    codigo_pais: str          # ISO 3166-1 alpha-2 (ej. "MX")
    pais: str | None = None
    ciudad: str | None = None
    lat: float | None = None
    lon: float | None = None
    latlong: str | None = None 
    radio_km: int | None = None
    origen: str                 # "ip" o "manual"

class PaisOut(BaseModel):
    codigo: str
    nombre: str

class CiudadOut(BaseModel):
    nombre: str
    lat: float
    lon: float

# ==========================================
# ESQUEMAS DE CONCIERTOS
# ==========================================
class ConciertoOut(BaseModel):
    """
    Filtra la respuesta de la API de Ticketmaster para enviar al frontend de 
    GigMatch únicamente los datos necesarios, optimizando así el consumo de red.
    """
    id_ticketmaster: str
    titulo: str
    artista: str
    fecha: str | None = None
    recinto: str | None = None
    ciudad: str | None = None
    imagen_artista: str | None = None
    url_compra: str | None = None

# ==========================================
# ESQUEMAS DE RECOMENDACIONES (LAST.FM)
# ==========================================
class RecomendacionOut(ConciertoOut):
    """
    Concierto de una banda afín (Last.fm) a las que escucha el usuario.
    Mismo formato que ConciertoOut, más los artistas del usuario con los que se parece.
    """
    similar_a: list[str] = []  # Artistas del Top del usuario con los que se parece
class UbicacionSaveIn(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)

    codigo_pais: str = Field(..., min_length=2, max_length=2, pattern="^[A-Za-z]{2}$")
    ciudad: str | None = Field(..., min_length=1, max_length=100)
    lat: float | None = Field(None, ge=-90, le=90)
    lon: float | None = Field(None, ge=-180, le=180)
