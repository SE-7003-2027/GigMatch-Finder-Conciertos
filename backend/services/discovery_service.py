import asyncio
import logging
import time
from dataclasses import dataclass, field

import httpx
from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from core.schemas import RecomendacionOut, UbicacionOut
from services.deezer_service import DeezerService
from services.spotify_service import SpotifyService
from services.ticketmaster_service import TicketmasterService
from utils.text_utils import normalizar_nombre

logger = logging.getLogger(__name__)

MAX_ARTISTAS_BASE: int = 5  # Cuántos artistas del Top de Spotify sirven de punto de partida
MAX_AFINES_POR_ARTISTA: int = 4  # Cuántos afines toma de MetaBrainz por cada uno
MAX_AFINES_TOTAL: int = 15  # Tope de bandas a buscar en Ticketmaster (1 petición por banda)
MAX_EVENTOS_TOTAL: int = 20
CACHE_TTL_SEGUNDOS: int = 1800
CACHE_MAX_ENTRADAS: int = 200

_cache: dict[tuple[str, str, str | None], tuple[float, list[RecomendacionOut]]] = {}


@dataclass
class ArtistaAfin:
    """Banda sugerida por MetaBrainz y los artistas del usuario con los que se parece."""

    nombre: str
    similar_a: list[str] = field(default_factory=list)


class DiscoveryService:
    """
    Orquesta el descubrimiento musical (US-06):
    Top de artistas (Spotify) -> artistas afines (MetaBrainz) -> conciertos (Ticketmaster).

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
        clave = (id_spotify, codigo_pais, latlong)
        en_cache = _cache.get(clave)
        if en_cache and time.time() - en_cache[0] < CACHE_TTL_SEGUNDOS:
            return en_cache[1]

        top = await SpotifyService.get_user_top_artists(id_spotify, db)
        base = [a["nombre"] for a in top[:MAX_ARTISTAS_BASE]]
        if not base:
            return []
        propios = {normalizar_nombre(a["nombre"]) for a in top}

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

        if len(_cache) >= CACHE_MAX_ENTRADAS:
            _cache.clear()
        _cache[clave] = (time.time(), recomendaciones)
        return recomendaciones

    @staticmethod
    async def _buscar_afines(
        client: httpx.AsyncClient, base: list[str], propios: set[str]
    ) -> list[ArtistaAfin]:
        """
        Pide a MetaBrainz los afines de cada artista base (en paralelo) y los consolida.
        Cada afín recuerda con qué artistas del usuario se parece ("similar_a").
        """
        resultados = await asyncio.gather(
            *(DeezerService.obtener_artistas_afines(client, n, MAX_AFINES_POR_ARTISTA) for n in base),
            return_exceptions=True,
        )

        afines: dict[str, ArtistaAfin] = {}
        errores: list[HTTPException] = []
        for semilla, resultado in zip(base, resultados):
            if isinstance(resultado, HTTPException):
                errores.append(resultado)
                continue
            if isinstance(resultado, BaseException):
                raise resultado
            for nombre in resultado:
                norm = normalizar_nombre(nombre)
                if not norm or norm in propios:
                    continue  # ya lo escucha: no es un descubrimiento
                afin = afines.setdefault(norm, ArtistaAfin(nombre=nombre))
                if semilla not in afin.similar_a:
                    afin.similar_a.append(semilla)

        if not afines and errores:
            raise errores[0]  # MetaBrainz falló en todo: se avisa en lugar de mostrar "sin giras"
        if errores:
            logger.warning("MetaBrainz falló para %d de %d artistas base", len(errores), len(base))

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

    @staticmethod
    async def obtener_artistas_recomendados(
        id_spotify: str,
        db: AsyncSession,
        limite: int = 15,
        max_por_artista: int = 3,
    ) -> list[dict]:
        top_artistas = await SpotifyService.get_user_top_artists(id_spotify, db)
        if not top_artistas:
            return []

        nombres_propios = {
            normalizar_nombre(a["nombre"]) for a in top_artistas if a.get("nombre")
        }
        base = [a["nombre"] for a in top_artistas[:5] if a.get("nombre")]

        async with httpx.AsyncClient(timeout=10.0) as client:
            resultados = await asyncio.gather(
                *(DeezerService.obtener_artistas_afines_detalle(client, n, 8) for n in base),
                return_exceptions=True,
            )

        vistos: set[str] = set()
        recomendados: list[dict] = []

        for grupo in resultados:
            if isinstance(grupo, Exception):
                continue

            agregados_este_artista = 0
            for art in grupo:
                clave = normalizar_nombre(art["nombre"])
                if not clave or clave in nombres_propios or clave in vistos:
                    continue

                vistos.add(clave)
                recomendados.append(art)
                agregados_este_artista += 1

                if len(recomendados) >= limite:
                    return recomendados
                if agregados_este_artista >= max_por_artista:
                    break

        return recomendados

