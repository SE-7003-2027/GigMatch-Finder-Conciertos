import { lanzarErrorHttp } from './errorService.js';

const BACKEND_URL = import.meta.env.VITE_BACKEND_URL;
const ID_SERVICE = 'concerts';
const isDev = import.meta.env.DEV;

/**
 * Formatea una fecha ISO (ej. "2026-09-25T20:00:00Z") a texto legible en español.
 * Si no se recibe la informacion esperada o se recibe como formato invalido, 
 * devuelve de manera generica `FECHA POR CONFIRMAR`
 */
function formatearFecha(fechaIso) {
    if (!fechaIso) return 'FECHA POR CONFIRMAR';
    const fecha = new Date(fechaIso);
    if (Number.isNaN(fecha.getTime())) {
        if (isDev) {
            console.warn(`[${ID_SERVICE}] Fecha ISO recibida en formato inválido:`, fechaIso);
        }
        return 'FECHA POR CONFIRMAR';
    }
    return fecha
        .toLocaleDateString('es-MX', {
            day: '2-digit',
            month: 'long',
            year: 'numeric',
        })
        .toUpperCase();
}

/**
 * Adapta un concierto obtenido desde backend al formato visual de `FichaConcierto`.
 */
function mapearConcierto(evento, index, origen) {
    const sedePartes = [evento.recinto, evento.ciudad].filter(Boolean);
    return {
        id: evento.id_ticketmaster || `${origen}-${index}`,
        nombre: (evento.artista || evento.titulo || 'ARTISTA').toUpperCase(),
        fechas: formatearFecha(evento.fecha),
        sede: (sedePartes.join(' - ') || 'SEDE POR CONFIRMAR').toUpperCase(),
        foto: evento.imagen_artista || null,
        url: evento.url_compra || null,
        origen, // 'propio' | 'discovery'
    };
}

/**
 * Obtiene conciertos de los artistas del usuario (cercanos si hay coordenadas, o por país).
 */
export async function getConciertosUsuario(idSpotify, ubicacion) {
    const usarCercanos = Boolean(ubicacion?.ciudad && ubicacion?.lat && ubicacion?.lon);
    const tipo = usarCercanos ? 'nearby' : 'country';

    const response = await fetch(`${BACKEND_URL}/api/concerts/${idSpotify}/${tipo}`);
    if (!response.ok) {
        await lanzarErrorHttp(
            ID_SERVICE,
            response,
            'Error al obtener conciertos de tus artistas.',
            `getConciertosUsuario(${tipo})`
        );
    }

    const data = await response.json();
    const lista = Array.isArray(data) ? data : data.conciertos || [];
    return lista.map((e, i) => mapearConcierto(e, i, 'propio'));
}

/**
 * Obtiene conciertos recomendados de artistas similares (Deezer + Ticketmaster).
 */
export async function getConciertosDiscovery(idSpotify, ubicacion) {
    const params = new URLSearchParams({
        id_spotify: idSpotify,
        pais: ubicacion?.codigoPais || 'MX',
    });

    if (ubicacion?.ciudad && ubicacion?.lat && ubicacion?.lon) {
        params.append('latlong', `${ubicacion.lat},${ubicacion.lon}`);
    }

    const response = await fetch(`${BACKEND_URL}/api/events/discovery?${params.toString()}`);
    if (!response.ok) {
        await lanzarErrorHttp(
            ID_SERVICE,
            response,
            'Error al obtener recomendaciones de conciertos.',
            'getConciertosDiscovery'
        );
    }

    const data = await response.json();
    const lista = Array.isArray(data) ? data : data.conciertos || data.eventos || [];
    return lista.map((e, i) => mapearConcierto(e, i, 'discovery'));
}