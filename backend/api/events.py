from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from core.database import get_db
from core.schemas import RecomendacionOut
from services.discovery_service import DiscoveryService

# Rutas relacionadas con descubrimiento de conciertos y eventos similares a los artistas del usuario
router = APIRouter(
    prefix="/events",
    tags=["Eventos y Descubrimiento"]
)

# "lat,long" tal como lo devuelve /location (ej. "20.67,-103.35")
LATLONG_REGEX: str = r"^-?\d{1,3}(\.\d+)?,-?\d{1,3}(\.\d+)?$"

# Endpoint para descubrir conciertos de bandas similares a las que escucha el usuario
@router.get("/discovery", response_model=list[RecomendacionOut])
async def descubrir_eventos(
    id_spotify: str = Query(..., min_length=1, description="ID del usuario en Spotify"),
    pais: str = Query(..., min_length=2, max_length=2, description="Código ISO"),
    latlong: str | None = Query(
        None, pattern=LATLONG_REGEX, description='Coordenadas "lat,long" de /location (opcional)'
    ),
    db: AsyncSession = Depends(get_db),
) -> list[RecomendacionOut]:
    """
    Conciertos de bandas similares a las que escucha el usuario.

    Toma el Top de Artistas de Spotify, pide a Last.fm los artistas afines y
    busca sus conciertos en Ticketmaster, en la ubicación activa del usuario:
    con `latlong` a un radio fijo, y solo con `pais` en todo el país.
    """
    return await DiscoveryService.recomendar(id_spotify, pais.upper(), latlong, db)