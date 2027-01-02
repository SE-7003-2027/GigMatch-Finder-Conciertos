const isDev = import.meta.env.DEV;

export class ServiceError extends Error {
    /**
     * @param {string} mensajeUsuario Mensaje seguro para la interfaz.
     * @param {unknown} [detalle] Carga util del error devuelto por backend.
     * @param {number|null} [status] Código HTTP si es agregado en alguna respuesta.
     */
    constructor(mensajeUsuario, detalle = {}, status = null) {
        super(mensajeUsuario);
        this.name = 'ServiceError';
        this.detalle = isDev ? detalle : null;
        this.status = status;
    }
}

/**
 * Dada la carga util del error encontrado, registra
 * donde ocurrio el error dado el identificador del servicio
 * y lanza un `ServiceError` establecido para separar la informacion 
 * destinada al usuario de la informacion destinada al desarrollador.
 *
 * @param {string} idService Identificador del servicio (`auth`, `concerts`, `location`, `spotify`).
 * @param {Response} response Respuesta HTTP fallida de Fetch API.
 * @param {string} mensajeUsuario Mensaje destinado a la UI.
 * @param {string} contexto Etiqueta de origen para identificar la llamada en logs.
 * @returns {Promise<never>} Rechaza siempre con `ServiceError`.
 * @throws {ServiceError} Lanza el mensaje establecido en la instancia de `ServiceError`: `mensajeUsuario`.
 */
export async function lanzarErrorHttp(idService, response, mensajeUsuario, contexto) {
    const detalleError = await response.json().catch(() => ({}));
    if (isDev) {
        console.warn(`[${idService}] ${contexto} status=${response.status}`, detalleError);
    }
    throw new ServiceError(mensajeUsuario, detalleError, response.status);
}