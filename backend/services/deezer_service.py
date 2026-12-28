import logging
import time

import httpx
from fastapi import HTTPException, status

from utils.text_utils import normalizar_nombre

logger = logging.getLogger(__name__)

DEEZER_BASE_URL: str = "https://api.deezer.com"
CACHE_SIMILARES_SEGUNDOS: int = 3600

_ids_deezer: dict[str, int | None] = {}
_similares: dict[int, tuple[float, list[str]]] = {}
_similares_detalle: dict[int, tuple[float, list[dict]]] = {}


async def _get(client: httpx.AsyncClient, url: str, params: dict | None = None) -> dict:
    try:
        res = await client.get(url, params=params)
    except httpx.RequestError as e:
        logger.error("No se pudo contactar a Deezer: %s", e, exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="No se pudo contactar a Deezer.",
        ) from e

    if res.status_code == status.HTTP_429_TOO_MANY_REQUESTS:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Límite de peticiones a Deezer excedido. Intenta más tarde.",
        )
    if res.status_code != status.HTTP_200_OK:
        logger.error("Deezer respondió HTTP %s: %s", res.status_code, res.text[:300])
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Error de comunicación con Deezer.",
        )

    try:
        data = res.json()
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Respuesta no válida de Deezer.",
        ) from e

    if isinstance(data, dict) and "error" in data:
        codigo = data["error"].get("code")
        if codigo == 4:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Cuota de peticiones a Deezer excedida.",
            )
        logger.error("Deezer devolvió error interno: %s", data["error"])
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Error en la respuesta de Deezer.",
        )

    return data if isinstance(data, dict) else {}


class DeezerService:
    """
    Servicio que obtiene artistas afines usando la API pública de Deezer (sin API key):
    1. Busca el artista por nombre para obtener su ID de Deezer.
    2. Consulta /artist/{id}/related para traer los artistas similares.
    """

    @staticmethod
    async def _resolver_id(client: httpx.AsyncClient, artista: str) -> int | None:
        clave = normalizar_nombre(artista)
        if not clave:
            return None
        if clave in _ids_deezer:
            return _ids_deezer[clave]

        datos = await _get(
            client,
            f"{DEEZER_BASE_URL}/search/artist",
            params={"q": artista, "limit": 5},
        )
        candidatos = datos.get("data") or []

        artist_id: int | None = None
        for c in candidatos:
            if isinstance(c, dict) and normalizar_nombre(c.get("name", "")) == clave:
                artist_id = c.get("id")
                break

        if artist_id is None:
            logger.info("Deezer no encontró coincidencia exacta para %r", artista)

        _ids_deezer[clave] = artist_id
        return artist_id

    @staticmethod
    async def _pedir_similares(
        client: httpx.AsyncClient, artist_id: int, artista: str, limite: int
    ) -> list[str]:
        en_cache = _similares.get(artist_id)
        if en_cache and time.time() - en_cache[0] < CACHE_SIMILARES_SEGUNDOS:
            return en_cache[1][:limite]

        datos = await _get(
            client,
            f"{DEEZER_BASE_URL}/artist/{artist_id}/related",
            params={"limit": max(limite, 10)},
        )
        propio = normalizar_nombre(artista)
        nombres = [
            item["name"]
            for item in (datos.get("data") or [])
            if isinstance(item, dict)
            and isinstance(item.get("name"), str)
            and normalizar_nombre(item["name"]) != propio
        ]

        _similares[artist_id] = (time.time(), nombres)
        return nombres[:limite]

    @staticmethod
    async def obtener_artistas_afines(
        client: httpx.AsyncClient, artista: str, limite: int = 5
    ) -> list[str]:
        artist_id = await DeezerService._resolver_id(client, artista)
        if artist_id is None:
            return []
        return await DeezerService._pedir_similares(client, artist_id, artista, limite)

    @staticmethod
    async def obtener_artistas_afines_detalle(
        client: httpx.AsyncClient, artista: str, limite: int = 5
    ) -> list[dict]:
        artist_id = await DeezerService._resolver_id(client, artista)
        if artist_id is None:
            return []

        en_cache = _similares_detalle.get(artist_id)
        if en_cache and time.time() - en_cache[0] < CACHE_SIMILARES_SEGUNDOS:
            return en_cache[1][:limite]

        datos = await _get(
            client,
            f"{DEEZER_BASE_URL}/artist/{artist_id}/related",
            params={"limit": max(limite, 15)},
        )
        propio = normalizar_nombre(artista)
        artistas = [
            {
                "id": str(item["id"]),
                "nombre": item["name"],
                "imagen_url": item.get("picture_big") or item.get("picture_medium"),
                "basado_en": artista,
            }
            for item in (datos.get("data") or [])
            if isinstance(item, dict)
            and isinstance(item.get("name"), str)
            and normalizar_nombre(item["name"]) != propio
        ]

        _similares_detalle[artist_id] = (time.time(), artistas)
        return artistas[:limite]
