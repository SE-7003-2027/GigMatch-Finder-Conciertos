import { useEffect, useRef, useState } from 'react';
import {
    detectarUbicacionIP,
    getCiudades,
    getPaises,
    getUbicacionUsuario,
    guardarUbicacionUsuario,
} from '../services/locationService';

function RetroSelect({ value, onChange, options, placeholder, disabled = false }) {
    const [open, setOpen] = useState(false);
    const [busqueda, setBusqueda] = useState('');
    const selectRef = useRef(null);
    const inputRef = useRef(null);

    const opcionActual = options.find((opt) => opt.value === value);

    useEffect(() => {
        const handleClickOutside = (e) => {
            if (selectRef.current && !selectRef.current.contains(e.target)) {
                setOpen(false);
            }
        };
        document.addEventListener('mousedown', handleClickOutside);
        return () => document.removeEventListener('mousedown', handleClickOutside);
    }, []);

    useEffect(() => {
        if (open) {
            setBusqueda('');
            setTimeout(() => inputRef.current?.focus(), 0);
        }
    }, [open]);

    const opcionesFiltradas = options.filter((opt) =>
        opt.label.toLowerCase().includes(busqueda.trim().toLowerCase())
    );

    const handleSelect = (val) => {
        onChange(val);
        setOpen(false);
    };

    return (
        <div className="relative" ref={selectRef}>
            <button
                type="button"
                disabled={disabled}
                onClick={() => !disabled && setOpen((prev) => !prev)}
                className="w-full h-[44px] bg-[#e0cba5] hover:bg-[#ebd9b8] text-[#111111] text-[10px] pl-3 pr-9 border-2 border-[#111111] outline-none cursor-pointer disabled:opacity-50 disabled:cursor-not-allowed flex items-center text-left"
            >
                <span className="truncate uppercase">
                    {opcionActual ? opcionActual.label : placeholder}
                </span>
                <span
                    className={`pointer-events-none absolute right-3 top-1/2 -translate-y-1/2 w-0 h-0 border-l-[6px] border-l-transparent border-r-[6px] border-r-transparent border-t-[9px] border-t-[#7b2b3a] transition-transform ${
                        open ? 'rotate-180' : ''
                    }`}
                />
            </button>

            {open && !disabled && (
                <div className="absolute left-0 right-0 mt-1 bg-[#e0cba5] border-2 border-[#111111] shadow-[4px_4px_0_#111111] z-50">
                    {/* Buscador */}
                    <div className="p-2 border-b-2 border-[#111111] bg-[#d9d9d9]">
                        <input
                            ref={inputRef}
                            type="text"
                            value={busqueda}
                            onChange={(e) => setBusqueda(e.target.value)}
                            onKeyDown={(e) => {
                                if (e.key === 'Escape') setOpen(false);
                            }}
                            placeholder="BUSCAR..."
                            className="w-full bg-white text-[#111111] text-[9px] px-2.5 py-2 border-2 border-[#111111] outline-none placeholder:text-[#7a7a7a]"
                        />
                    </div>

                    {/* Lista de opciones */}
                    <ul className="max-h-[190px] overflow-y-auto py-1">
                        {opcionesFiltradas.length > 0 ? (
                            opcionesFiltradas.map((opt) => {
                                const seleccionado = opt.value === value;
                                return (
                                    <li key={`${opt.value}-${opt.label}`}>
                                        <button
                                            type="button"
                                            onClick={() => handleSelect(opt.value)}
                                            className={`w-full text-left px-3 py-2.5 text-[9px] leading-relaxed cursor-pointer transition-colors ${
                                                seleccionado
                                                    ? 'bg-[#8b1f4d] text-white'
                                                    : 'text-[#111111] hover:bg-[#c9b084]'
                                            }`}
                                        >
                                            {opt.label}
                                        </button>
                                    </li>
                                );
                            })
                        ) : (
                            <li className="px-3 py-3 text-[9px] text-[#4a1230] text-center">
                                SIN RESULTADOS
                            </li>
                        )}
                    </ul>
                </div>
            )}
        </div>
    );
}

export default function LocationSelector({ idSpotify, onUbicacionChange }) {
    const [ubicacion, setUbicacion] = useState(null);
    const [abierto, setAbierto] = useState(false);
    const [cargando, setCargando] = useState(true);
    const [guardando, setGuardando] = useState(false);
    const [error, setError] = useState(null);

    const [paises, setPaises] = useState([]);
    const [ciudades, setCiudades] = useState([]);
    const [paisSeleccionado, setPaisSeleccionado] = useState('');
    const [ciudadSeleccionada, setCiudadSeleccionada] = useState('');

    const dropdownRef = useRef(null);

    // 1. Cargar ubicación inicial: BD -> si no existe (404), detectar por IP y guardar
    useEffect(() => {
        if (!idSpotify) return;

        const inicializar = async () => {
            setCargando(true);
            setError(null);
            try {
                let actual = await getUbicacionUsuario(idSpotify);

                if (!actual) {
                    const detectada = await detectarUbicacionIP();
                    actual = await guardarUbicacionUsuario(idSpotify, detectada);
                }

                setUbicacion(actual);
                onUbicacionChange?.(actual);
            } catch (err) {
                console.error('Error al inicializar ubicación:', err);
                setError('NO SE PUDO DETECTAR TU UBICACIÓN.');
            } finally {
                setCargando(false);
            }
        };

        inicializar();
    }, [idSpotify]);

    // Cerrar ventana al hacer clic fuera
    useEffect(() => {
        const handleClickOutside = (e) => {
            if (dropdownRef.current && !dropdownRef.current.contains(e.target)) {
                setAbierto(false);
            }
        };
        document.addEventListener('mousedown', handleClickOutside);
        return () => document.removeEventListener('mousedown', handleClickOutside);
    }, []);

    // 2. Abrir menú y cargar países la primera vez
    const handleAbrirMenu = async () => {
        const nuevoEstado = !abierto;
        setAbierto(nuevoEstado);

        if (nuevoEstado) {
            setError(null);
            setPaisSeleccionado(ubicacion?.codigoPais || 'MX');
            setCiudadSeleccionada(ubicacion?.ciudad || '');

            if (paises.length === 0) {
                try {
                    const lista = await getPaises();
                    setPaises(lista);
                } catch {
                    setError('ERROR AL CARGAR PAÍSES.');
                }
            }
        }
    };

    // 3. Cargar ciudades al cambiar el país
    useEffect(() => {
        if (!abierto || !paisSeleccionado) return;

        const cargarCiudades = async () => {
            try {
                const lista = await getCiudades(paisSeleccionado);
                setCiudades(lista);
            } catch {
                setCiudades([]);
            }
        };

        cargarCiudades();
    }, [abierto, paisSeleccionado]);

    // Guardar selección manual en BD
    const handleGuardar = async (e) => {
        e.preventDefault();
        if (!paisSeleccionado) return;

        setGuardando(true);
        setError(null);
        try {
            const ciudadObj = ciudades.find((c) => c.nombre === ciudadSeleccionada);

            const guardada = await guardarUbicacionUsuario(idSpotify, {
                codigoPais: paisSeleccionado,
                ciudad: ciudadObj ? ciudadObj.nombre : null,
                lat: ciudadObj ? ciudadObj.lat : null,
                lon: ciudadObj ? ciudadObj.lon : null,
            });

            setUbicacion(guardada);
            onUbicacionChange?.(guardada);
            setAbierto(false);
        } catch {
            setError('NO SE PUDO GUARDAR LA UBICACIÓN.');
        } finally {
            setGuardando(false);
        }
    };

    // Re-detectar por IP y actualizar BD
    const handleDetectarIP = async () => {
        setGuardando(true);
        setError(null);
        try {
            const detectada = await detectarUbicacionIP();
            const guardada = await guardarUbicacionUsuario(idSpotify, detectada);
            setUbicacion(guardada);
            onUbicacionChange?.(guardada);
            setAbierto(false);
        } catch {
            setError('NO SE PUDO DETECTAR POR IP.');
        } finally {
            setGuardando(false);
        }
    };

    const etiqueta = cargando
        ? 'DETECTANDO...'
        : ubicacion
            ? ubicacion.ciudad
                ? `${ubicacion.ciudad}, ${ubicacion.codigoPais}`
                : ubicacion.pais || ubicacion.codigoPais
            : 'ELEGIR UBICACIÓN';

    const opcionesPaises = paises.map((p) => ({
        value: p.codigo,
        label: `${p.nombre.toUpperCase()} (${p.codigo})`,
    }));

    const opcionesCiudades = [
        { value: '', label: 'TODO EL PAÍS' },
        ...ciudades.map((c) => ({
            value: c.nombre,
            label: c.nombre.toUpperCase(),
        })),
    ];

    return (
        <div className="relative" ref={dropdownRef}>
            {/* Botón en el Header */}
            <button
                type="button"
                onClick={handleAbrirMenu}
                title="Cambiar ubicación para conciertos"
                className="text-[10px] text-[#4a1230] bg-white hover:bg-[#f5ebd6] px-4 py-3 border-2 border-[#8b1f4d] shadow-[3px_3px_0_#111111] active:translate-x-0.5 active:translate-y-0.5 active:shadow-none flex items-center gap-2.5 cursor-pointer transition-transform whitespace-nowrap"
            >
                <svg
                    width="13"
                    height="14"
                    viewBox="0 0 11 12"
                    fill="none"
                    xmlns="http://www.w3.org/2000/svg"
                    shapeRendering="crispEdges"
                    className="shrink-0"
                    style={{ imageRendering: 'pixelated' }}
                    aria-hidden="true"
                >
                    <path
                        d="M3 0h5v1h1v1h1v3H9v1H8v1H7v1H6v1H5V8H4V7H3V6H2V5H1V2h1V1h1V0zm1 2v2h3V2H4z"
                        fill="#8b1f4d"
                    />
                    <path d="M1 10h9v1H1v-1zm-1 1h11v1H0v-1z" fill="#8b1f4d" />
                </svg>
                <span className="max-w-[260px] truncate uppercase">{etiqueta}</span>
            </button>

            {/* Ventana desplegable retro */}
            {abierto && (
                <form
                    onSubmit={handleGuardar}
                    className="absolute right-0 mt-3 w-[420px] max-w-[90vw] bg-[#d9d9d9] border-4 border-[#111111] shadow-[6px_6px_0_#111111] z-50"
                >
                    {/* Barra de título */}
                    <div className="bg-[#7b2b3a] text-white px-4 py-3 text-[11px] flex justify-between items-center border-b-2 border-[#111111]">
                        <span className="tracking-wider">UBICACIÓN</span>
                        <button
                            type="button"
                            onClick={() => setAbierto(false)}
                            className="bg-[#d9d9d9] hover:bg-white text-[#111111] border-2 border-[#111111] px-2 py-1 text-[10px] cursor-pointer"
                            aria-label="Cerrar selector de ubicación"
                        >
                            X
                        </button>
                    </div>

                    {/* Contenido */}
                    <div className="p-5 flex flex-col gap-4">
                        <div className="flex flex-col gap-2">
                            <label className="text-[10px] text-[#111111]">PAÍS</label>
                            <RetroSelect
                                value={paisSeleccionado}
                                onChange={(val) => {
                                    setPaisSeleccionado(val);
                                    setCiudadSeleccionada('');
                                }}
                                options={opcionesPaises}
                                placeholder="SELECCIONA UN PAÍS"
                            />
                        </div>

                        <div className="flex flex-col gap-2">
                            <label className="text-[10px] text-[#111111]">CIUDAD (OPCIONAL)</label>
                            <RetroSelect
                                value={ciudadSeleccionada}
                                onChange={setCiudadSeleccionada}
                                options={opcionesCiudades}
                                placeholder="TODO EL PAÍS"
                                disabled={!paisSeleccionado || ciudades.length === 0}
                            />
                        </div>

                        {error && (
                            <p className="text-[9px] text-[#a31d37] bg-[#fdf2f4] border-2 border-[#f8b4c0] p-3 leading-[1.8]">
                                {error}
                            </p>
                        )}

                        <button
                            type="button"
                            onClick={handleDetectarIP}
                            disabled={guardando}
                            className="w-full bg-[#e0cba5] hover:bg-[#ebd9b8] text-[#111111] border-2 border-[#111111] shadow-[2px_2px_0_#111111] active:translate-x-0.5 active:translate-y-0.5 active:shadow-none py-3 text-[10px] cursor-pointer disabled:opacity-50"
                        >
                            DETECTAR AUTOMÁTICAMENTE
                        </button>

                        <div className="flex justify-end gap-3 pt-2">
                            <button
                                type="button"
                                onClick={() => setAbierto(false)}
                                className="bg-[#d9d9d9] hover:bg-white text-[#111111] border-2 border-[#111111] shadow-[2px_2px_0_#111111] px-4 py-3 text-[10px] cursor-pointer"
                            >
                                CANCELAR
                            </button>
                            <button
                                type="submit"
                                disabled={guardando || !paisSeleccionado}
                                className="bg-[#8b1f4d] hover:bg-[#a12459] text-white border-2 border-[#111111] shadow-[2px_2px_0_#111111] active:translate-x-0.5 active:translate-y-0.5 active:shadow-none px-4 py-3 text-[10px] cursor-pointer disabled:opacity-50"
                            >
                                {guardando ? 'GUARDANDO...' : 'GUARDAR'}
                            </button>
                        </div>
                    </div>
                </form>
            )}
        </div>
    );
}