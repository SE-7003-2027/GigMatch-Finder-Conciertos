import logging

import httpx
from fastapi import HTTPException, status

from core.config import LASTFM_API_KEY

logger = logging.getLogger(__name__)

# httpx registra cada URL en nivel INFO y la API key viaja en la query:
# se silencia para no filtrar credenciales en los logs.
logging.getLogger("httpx").setLevel(logging.WARNING)

LASTFM_URL: str = "https://ws.audioscrobbler.com/2.0/"

# Códigos de error de Last.fm (https://www.last.fm/api/show/artist.getSimilar)
ERROR_PARAMETROS: int = 6  # Es lo que devuelve cuando no encuentra al artista
ERRORES_API_KEY: set[int] = {10, 26}  # API key inválida / suspendida
ERROR_LIMITE: int = 29  # Límite de peticiones excedido


class LastFmService:
    """
    Servicio que consume la API de Last.fm para obtener artistas afines.
    """

    @staticmethod
    async def obtener_artistas_afines(
        client: httpx.AsyncClient, artista: str, limite: int = 5
    ) -> list[str]:
        """
        Consulta artist.getSimilar y devuelve los nombres de los artistas afines,
        del más al menos parecido.

        Requiere:
        - client: cliente httpx compartido (permite consultar varios artistas en paralelo).
        - artista: nombre del artista base (viene del Top de Spotify).
        - limite: cuántos afines pedir.

        Devuelve una lista vacía si Last.fm no conoce al artista.
        Lanza HTTPException 429 (límite), 503 (sin API key) o 502 (fallo de Last.fm).
        """
        if not LASTFM_API_KEY:
            logger.error("Falta configurar LASTFM_API_KEY en el archivo .env")
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Last.fm no está configurado en el servidor.",
            )

        params: dict[str, str | int] = {
            "method": "artist.getsimilar",
            "artist": artista,
            "api_key": LASTFM_API_KEY,
            "format": "json",
            "limit": limite,
            "autocorrect": 1,
        }
        try:
            res = await client.get(LASTFM_URL, params=params)
        except httpx.RequestError as e:
            logger.error("No se pudo contactar a Last.fm: %s", e, exc_info=True)
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail="No se pudo contactar a Last.fm.",
            ) from e

        try:
            data = res.json()
        except ValueError as e:
            logger.error("Last.fm devolvió una respuesta no válida (HTTP %s)", res.status_code)
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail="Respuesta no válida de Last.fm.",
            ) from e
        if not isinstance(data, dict):
            data = {}

        error = data.get("error")
        if res.status_code == status.HTTP_429_TOO_MANY_REQUESTS or error == ERROR_LIMITE:
            logger.warning("Límite de peticiones de Last.fm excedido")
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Límite de peticiones a Last.fm excedido. Intenta más tarde.",
            )
        if error == ERROR_PARAMETROS:
            logger.info("Last.fm no encontró al artista %r", artista)
            return []
        if error in ERRORES_API_KEY:
            logger.error("Last.fm rechazó la API key (error %s)", error)
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail="Las credenciales de Last.fm no son válidas.",
            )
        if error is not None or res.status_code != status.HTTP_200_OK:
            logger.error(
                "Last.fm respondió HTTP %s, error %s: %s",
                res.status_code, error, data.get("message"),
            )
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail="Error de comunicación con Last.fm.",
            )

        similares = (data.get("similarartists") or {}).get("artist") or []
        if isinstance(similares, dict):  # con un solo resultado algunos clientes lo devuelven suelto
            similares = [similares]
        return [a["name"] for a in similares if isinstance(a, dict) and a.get("name")]