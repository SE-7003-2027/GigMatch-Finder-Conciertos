import asyncio
import logging
import time
from dataclasses import dataclass, field

import httpx
from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from core.schemas import RecomendacionOut, UbicacionOut
from services.lastfm_service import LastFmService
from services.spotify_service import SpotifyService
from services.ticketmaster_service import TicketmasterService
from utils.text_utils import normalizar_nombre

logger = logging.getLogger(__name__)

MAX_ARTISTAS_BASE: int = 10  # Cuántos artistas del Top de Spotify sirven de punto de partida
MAX_AFINES_POR_ARTISTA: int = 3  # Cuántos afines pide a Last.fm por cada uno
MAX_AFINES_TOTAL: int = 15  # Tope de bandas a buscar en Ticketmaster (1 petición por banda)
MAX_EVENTOS_TOTAL: int = 20
CACHE_TTL_SEGUNDOS: int = 1800
CACHE_MAX_ENTRADAS: int = 200

_cache: dict[tuple[str, str, str | None], tuple[float, list[RecomendacionOut]]] = {}


@dataclass
class ArtistaAfin:
    """Banda sugerida por Last.fm y los artistas del usuario con los que se parece."""

    nombre: str
    similar_a: list[str] = field(default_factory=list)


class DiscoveryService:
    """
    Orquesta el descubrimiento musical:
    Top de artistas (Spotify) -> artistas afines (Last.fm) -> conciertos (Ticketmaster).

    La búsqueda en Ticketmaster la hace TicketmasterService, el mismo que usa
    ConcertService para los conciertos de los artistas del propio usuario.
    """

    @staticmethod
    async def recomendar(
        id_spotify: str,
        codigo_pais: str,
        latlong: str | None,
        db: AsyncSession,
    ) -> list[RecomendacionOut]:
        """
        Devuelve conciertos de bandas parecidas a las que escucha el usuario.

        Requiere:
        - id_spotify: ID único del usuario en Spotify.
        - codigo_pais: código ISO de 2 letras de la ubicación activa.
        - latlong: "lat,long" de la ubicación activa (None si solo se eligió país).
        - db: sesión asíncrona de la base de datos.

        Devuelve eventos ordenados por fecha, sin repetidos y sin artistas que el
        usuario ya escucha. Lista vacía si no hay giras en la zona.
        """

        # Cache: si ya se hizo la misma búsqueda recientemente, se devuelve el resultado guardado
        clave = (id_spotify, codigo_pais, latlong)
        en_cache = _cache.get(clave)
        if en_cache and time.time() - en_cache[0] < CACHE_TTL_SEGUNDOS:
            return en_cache[1]

        # Obtener el Top de artistas del usuario en Spotify y normalizar los nombres
        top = await SpotifyService.get_user_top_artists(id_spotify, db)
        base = [a["nombre"] for a in top[:MAX_ARTISTAS_BASE]]
        if not base:
            return []
        propios = {normalizar_nombre(a["nombre"]) for a in top}

        # Buscar los afines a los artistas base en Last.fm (en paralelo) y luego sus conciertos en Ticketmaster
        async with httpx.AsyncClient(timeout=10) as client:
            afines = await DiscoveryService._buscar_afines(client, base, propios)

        recomendaciones: list[RecomendacionOut] = []
        if afines:
            recomendaciones = await DiscoveryService._buscar_conciertos(
                afines, codigo_pais, latlong
            )
        logger.info(
            "Descubrimiento: %d artistas base, %d afines, %d eventos",
            len(base), len(afines), len(recomendaciones),
        )

        # Guardar en cache el resultado para futuras búsquedas idénticas
        if len(_cache) >= CACHE_MAX_ENTRADAS:
            _cache.clear()
        _cache[clave] = (time.time(), recomendaciones)
        return recomendaciones

    @staticmethod
    async def _buscar_afines(
        client: httpx.AsyncClient, base: list[str], propios: set[str]
    ) -> list[ArtistaAfin]:
        """
        Pide a Last.fm los afines de cada artista base (en paralelo) y los consolida.
        Cada afín recuerda con qué artistas del usuario se parece ("similar_a").
        """
        resultados = await asyncio.gather(
            *(LastFmService.obtener_artistas_afines(client, n, MAX_AFINES_POR_ARTISTA) for n in base),
            return_exceptions=True,
        )

        # Consolidar los resultados: si Last.fm falla para un artista, se ignora y se sigue con los demás
        afines: dict[str, ArtistaAfin] = {}
        errores: list[HTTPException] = []
        for semilla, resultado in zip(base, resultados):
            if isinstance(resultado, HTTPException):
                errores.append(resultado)
                continue
            # Si Last.fm devuelve un error que no es HTTPException, se lanza para avisar que algo falló en todo
            if isinstance(resultado, BaseException):
                raise resultado
            # Consolidar los afines: si ya se escucha, no se agrega; si no, se guarda con el artista base
            for nombre in resultado:
                norm = normalizar_nombre(nombre)
                if not norm or norm in propios:
                    continue  # ya lo escucha: no es un descubrimiento
                afin = afines.setdefault(norm, ArtistaAfin(nombre=nombre))
                if semilla not in afin.similar_a:
                    afin.similar_a.append(semilla)

        # Si no hay afines y hubo errores, se lanza el primero para avisar que Last.fm falló en todo
        if not afines and errores:
            raise errores[0]  # Last.fm falló en todo: se avisa en lugar de mostrar "sin giras"
        if errores:
            logger.warning("Last.fm falló para %d de %d artistas base", len(errores), len(base))

        # Los que se parecen a más artistas del usuario van primero
        ordenados = sorted(afines.values(), key=lambda a: len(a.similar_a), reverse=True)
        return ordenados[:MAX_AFINES_TOTAL]

    @staticmethod
    def _armar_ubicacion(codigo_pais: str, latlong: str | None) -> UbicacionOut:
        """Ubicación activa del usuario en el formato que espera TicketmasterService."""
        if not latlong:
            return UbicacionOut(codigo_pais=codigo_pais, origen="manual")
        lat, lon = (float(valor) for valor in latlong.split(","))
        return UbicacionOut(
            codigo_pais=codigo_pais, lat=lat, lon=lon, latlong=latlong, origen="manual"
        )

    @staticmethod
    def _similares_del_concierto(artista_evento: str, afines: list[ArtistaAfin]) -> list[str]:
        """Artistas del usuario con los que se parecen las bandas que tocan en el concierto."""
        texto = f" {normalizar_nombre(artista_evento)} "
        similares: list[str] = []
        for afin in afines:
            if f" {normalizar_nombre(afin.nombre)} " in texto:
                similares.extend(s for s in afin.similar_a if s not in similares)
        return similares

    @staticmethod
    async def _buscar_conciertos(
        afines: list[ArtistaAfin], codigo_pais: str, latlong: str | None
    ) -> list[RecomendacionOut]:
        """
        Busca los conciertos de los afines con TicketmasterService:
        a un radio fijo si hay coordenadas y en todo el país si solo hay país.
        """
        ubicacion = DiscoveryService._armar_ubicacion(codigo_pais, latlong)
        artistas = [{"nombre": a.nombre, "imagen_url": None} for a in afines]

        # Buscar conciertos según la ubicación: TicketmasterService se encarga de filtrar por país o por radio
        if ubicacion.latlong:
            conciertos = await TicketmasterService.obtener_eventos_cercanos(artistas, ubicacion)
        else:
            conciertos = await TicketmasterService.obtener_eventos_por_pais(artistas, ubicacion)

        # Sin repetidos (lo garantiza TicketmasterService); los más próximos primero
        conciertos = sorted(conciertos, key=lambda c: c.get("fecha") or "9999-12-31")
        return [
            RecomendacionOut(
                **concierto,
                similar_a=DiscoveryService._similares_del_concierto(concierto["artista"], afines),
            )
            for concierto in conciertos[:MAX_EVENTOS_TOTAL]
        ]