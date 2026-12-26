from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from core.database import get_db
from core.schemas import RecomendacionOut
from services.discovery_service import DiscoveryService

router = APIRouter(
    prefix="/events",
    tags=["Eventos y Descubrimiento"]
)

# "lat,long" tal como lo devuelve /location (ej. "20.67,-103.35")
LATLONG_REGEX: str = r"^-?\d{1,3}(\.\d+)?,-?\d{1,3}(\.\d+)?$"


@router.get("/discovery", response_model=list[RecomendacionOut])
async def descubrir_eventos(
    id_spotify: str = Query(..., min_length=1, description="ID del usuario en Spotify"),
    pais: str = Query(..., min_length=2, max_length=2, description="Código ISO, ej. MX"),
    latlong: str | None = Query(
        None, pattern=LATLONG_REGEX, description='Coordenadas "lat,long" de /location (opcional)'
    ),
    db: AsyncSession = Depends(get_db),
) -> list[RecomendacionOut]:
    """
    Conciertos de bandas similares a las que escucha el usuario (US-06).

    Toma el Top de Artistas de Spotify, pide a MetaBrainz (MusicBrainz y ListenBrainz)
    los artistas afines y busca sus conciertos en Ticketmaster, en la ubicación activa
    del usuario: con `latlong` a un radio fijo, y solo con `pais` en todo el país.
    """
    return await DiscoveryService.recomendar(id_spotify, pais.upper(), latlong, db)

@router.get("/recommended-artists")
async def get_recommended_artists(
    id_spotify: str = Query(..., description="ID de Spotify del usuario"),
    db: AsyncSession = Depends(get_db),
):
    return await DiscoveryService.obtener_artistas_recomendados(id_spotify, db)
