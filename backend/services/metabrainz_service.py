import asyncio
import logging
import time

import httpx
from fastapi import HTTPException, status

from core.config import MUSICBRAINZ_CONTACT
from utils.text_utils import normalizar_nombre

logger = logging.getLogger(__name__)

# httpx registra cada URL en nivel INFO y otros servicios (Ticketmaster) mandan su
# API key en la query: se silencia para no filtrar credenciales en los logs.
logging.getLogger("httpx").setLevel(logging.WARNING)

MUSICBRAINZ_URL: str = "https://musicbrainz.org/ws/2/artist"
LISTENBRAINZ_URL: str = "https://labs.api.listenbrainz.org/similar-artists/json"
# Conjunto de datos de similitud de ListenBrainz Labs. Si MetaBrainz lo reemplaza,
# el servicio responderá 502: hay que actualizar esta constante.
ALGORITMO: str = (
    "session_based_days_7500_session_300_contribution_5_threshold_10_limit_100_filter_True_skip_30"
)

INTERVALO_MUSICBRAINZ_SEGUNDOS: float = 1.05  # MusicBrainz permite ~1 petición por segundo
CANDIDATOS_MAX: int = 5
CACHE_SIMILARES_SEGUNDOS: int = 3600

_mbids: dict[str, str | None] = {}  # nombre normalizado -> MBID (None: MusicBrainz no lo conoce)
_similares: dict[str, tuple[float, list[str]]] = {}  # MBID -> (momento, nombres de afines)
_aviso_contacto_mostrado: bool = False


class _Limitador:
    """Espacia las peticiones a MusicBrainz aunque varias lleguen a la vez (asyncio.gather)."""

    def __init__(self, intervalo: float) -> None:
        self.intervalo = intervalo
        self._ultimo: float = 0.0
        self._lock: asyncio.Lock | None = None

    async def esperar(self) -> None:
        if self._lock is None:
            self._lock = asyncio.Lock()
        async with self._lock:
            espera = self.intervalo - (time.monotonic() - self._ultimo)
            if espera > 0:
                await asyncio.sleep(espera)
            self._ultimo = time.monotonic()


_limitador: _Limitador = _Limitador(INTERVALO_MUSICBRAINZ_SEGUNDOS)


def _cabeceras() -> dict[str, str]:
    """MusicBrainz exige un User-Agent que identifique la app y un contacto."""
    global _aviso_contacto_mostrado
    if not MUSICBRAINZ_CONTACT and not _aviso_contacto_mostrado:
        logger.warning(
            "Falta MUSICBRAINZ_CONTACT en el .env: MusicBrainz puede bloquear "
            "peticiones sin un contacto en el User-Agent."
        )
        _aviso_contacto_mostrado = True
    contacto = MUSICBRAINZ_CONTACT or "sin-contacto"
    return {"User-Agent": f"GigMatch/1.0 ( {contacto} )", "Accept": "application/json"}


def _escapar(texto: str) -> str:
    """Escapa comillas y diagonales invertidas para la sintaxis de búsqueda de MusicBrainz."""
    return texto.replace("\\", "\\\\").replace('"', '\\"')


def _json(res: httpx.Response, servicio: str) -> object:
    try:
        return res.json()
    except ValueError as e:
        logger.error("%s devolvió una respuesta no válida (HTTP %s)", servicio, res.status_code)
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Respuesta no válida de {servicio}.",
        ) from e


def _validar_estatus(res: httpx.Response, servicio: str) -> None:
    """Traduce los errores HTTP de MusicBrainz / ListenBrainz a HTTPException."""
    if res.status_code == status.HTTP_200_OK:
        return
    if res.status_code in (status.HTTP_429_TOO_MANY_REQUESTS, status.HTTP_503_SERVICE_UNAVAILABLE):
        # MusicBrainz responde 503 cuando se excede su límite de peticiones
        logger.warning("%s: límite de peticiones excedido (HTTP %s)", servicio, res.status_code)
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Límite de peticiones a {servicio} excedido. Intenta más tarde.",
            headers={"Retry-After": res.headers.get("Retry-After", "60")},
        )
    logger.error("%s respondió HTTP %s: %s", servicio, res.status_code, res.text[:500])
    raise HTTPException(
        status_code=status.HTTP_502_BAD_GATEWAY,
        detail=f"Error de comunicación con {servicio}.",
    )


async def _get(
    client: httpx.AsyncClient, url: str, params: dict[str, str | int], servicio: str
) -> object:
    try:
        res = await client.get(url, params=params, headers=_cabeceras())
    except httpx.RequestError as e:
        logger.error("No se pudo contactar a %s: %s", servicio, e, exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"No se pudo contactar a {servicio}.",
        ) from e
    _validar_estatus(res, servicio)
    return _json(res, servicio)


def _elegir_candidato(candidatos: object, clave: str) -> str | None:
    """
    De los resultados de búsqueda de MusicBrainz (ya ordenados por relevancia) toma el
    primero cuyo nombre o alias coincide exactamente con el artista buscado.
    La búsqueda es difusa ("Cher" también trae "Cherry Glazerr"), por eso no basta el primero.
    """
    if not isinstance(candidatos, list):
        return None
    for candidato in candidatos:
        if not isinstance(candidato, dict) or not candidato.get("id"):
            continue
        nombres = [candidato.get("name")]
        nombres += [a.get("name") for a in candidato.get("aliases") or [] if isinstance(a, dict)]
        if any(isinstance(n, str) and normalizar_nombre(n) == clave for n in nombres):
            return str(candidato["id"])
    return None


class MetaBrainzService:
    """
    Servicio que obtiene artistas afines con MetaBrainz (US-06), sin API key:

    1. MusicBrainz convierte el nombre del artista (Spotify) en su MBID.
    2. ListenBrainz Labs devuelve los artistas parecidos a ese MBID.
    """

    @staticmethod
    async def _resolver_mbid(client: httpx.AsyncClient, artista: str) -> str | None:
        """MBID del artista en MusicBrainz, o None si no se encuentra."""
        clave = normalizar_nombre(artista)
        if not clave:
            return None
        if clave in _mbids:
            return _mbids[clave]

        await _limitador.esperar()
        datos = await _get(
            client,
            MUSICBRAINZ_URL,
            {"query": f'"{_escapar(artista)}"', "fmt": "json", "limit": CANDIDATOS_MAX},
            "MusicBrainz",
        )
        candidatos = datos.get("artists") if isinstance(datos, dict) else None
        mbid = _elegir_candidato(candidatos, clave)
        if mbid is None:
            logger.info("MusicBrainz no encontró al artista %r", artista)
        _mbids[clave] = mbid
        return mbid

    @staticmethod
    async def _pedir_similares(
        client: httpx.AsyncClient, mbid: str, artista: str
    ) -> list[str]:
        """Nombres de los artistas similares a un MBID, del más al menos parecido."""
        en_cache = _similares.get(mbid)
        if en_cache and time.time() - en_cache[0] < CACHE_SIMILARES_SEGUNDOS:
            return en_cache[1]

        datos = await _get(
            client,
            LISTENBRAINZ_URL,
            {"artist_mbids": mbid, "algorithm": ALGORITMO},
            "ListenBrainz",
        )
        filas = [
            f for f in (datos if isinstance(datos, list) else [])
            if isinstance(f, dict) and isinstance(f.get("name"), str) and f.get("artist_mbid") != mbid
        ]
        filas.sort(key=lambda f: f.get("score") or 0, reverse=True)
        propio = normalizar_nombre(artista)
        nombres = [f["name"] for f in filas if normalizar_nombre(f["name"]) != propio]

        _similares[mbid] = (time.time(), nombres)
        return nombres

    @staticmethod
    async def obtener_artistas_afines(
        client: httpx.AsyncClient, artista: str, limite: int = 5
    ) -> list[str]:
        """
        Devuelve los nombres de los artistas afines, del más al menos parecido.

        Requiere:
        - client: cliente httpx compartido (permite consultar varios artistas en paralelo).
        - artista: nombre del artista base (viene del Top de Spotify).
        - limite: cuántos afines devolver.

        Devuelve una lista vacía si MusicBrainz no conoce al artista o no hay similares.
        Lanza HTTPException 429 (límite de peticiones) o 502 (fallo del servicio).
        """
        mbid = await MetaBrainzService._resolver_mbid(client, artista)
        if mbid is None:
            return []
        nombres = await MetaBrainzService._pedir_similares(client, mbid, artista)
        return nombres[:limite]