<div align="center">
  <h1>🎸 GigMatch</h1>
  <p><em>"En un mundo donde todo está siendo digitalizado, ¡no olvides la magia de la música en vivo!"</em></p>
  
  [![Estado](https://img.shields.io/badge/Estado-MVP%20Funcional-success.svg)](#-estado-del-proyecto)
  [![English](https://img.shields.io/badge/Readme-English-blueviolet.svg)](README.md)
</div>

<br>

En cada pasión, existe un artista que te inspira. **GigMatch** nace con el objetivo de centralizar la escena musical local para garantizar que nunca más te pierdas la energía pura de un escenario.

**Descubre conciertos y eventos musicales, conectando de manera directa con tus artistas favoritos.**

---

## 🚀 Estado del Proyecto
**GigMatch** es un **MVP funcional y operativo** que fomenta la conexión de los usuarios con la música en vivo. Se encuentra en una etapa estable, abierta a optimizaciones y a nuevas funcionalidades que enriquezcan la experiencia de usuario.

### 📍 Nuestro Presente
Actualmente, **GigMatch** integra un flujo completo que inicia reconociendo el gusto musical del usuario para determinar eventos de su interés a través de:

- **Autenticación con Spotify:** Inicio de sesión mediante OAuth 2.0 y gestión segura de sesiones.
- **Perfil musical:** Extracción y visualización de los artistas principales del usuario.
- **Recomendaciones musicales:** Integración con MetaBrainz ListenBrainz API para sugerir artistas similares y ampliar el descubrimiento de eventos.
- **Geolocalización:** Detección automática de ubicación y selección manual para gestionar las preferencias geográficas.
- **Próximos conciertos:** Conexión con Ticketmaster Discovery API y flujo completo para consulta y redireccionamiento a la compra de boletos.

### 🎯 Contribuciones Esperadas 
Para mejorar constantemente la experiencia del usuario, el proyecto está abierto a contribuciones; algunas líneas de mejora sugeridas son: 

- **Optimización de integraciones:** Mejorar los tiempos de respuesta y la precisión en las consultas a Spotify, MetaBrainz y Ticketmaster.
- **Búsqueda directa:** Incorporar un buscador para consultar conciertos en recintos particulares o de artistas individuales.



## 🛠️ Tecnologías
| Capa | Tecnologías | Responsabilidad |
| :--- | :--- | :--- |
| **Frontend** | React, Vite, JavaScript | Interfaz de usuario y consumo de la API |
| **Backend** | Python, FastAPI, Uvicorn | API REST, autenticación e integración con servicios externos |
| **Base de Datos** | PostgreSQL, Docker Compose | Persistencia de usuarios y sesiones encriptadas |
| **Calidad y CI/CD** | Pytest, Postman, GitHub Actions | Pruebas automatizadas, validación de API y flujos de integración |

### 🔌 Servicios Externos (APIs)
* **[Spotify Web API](https://developer.spotify.com/documentation/web-api):** Autenticación OAuth 2.0 y extracción del historial musical de los usuarios.
* **[MetaBrainz ListenBrainz](https://metabrainz.org/):** Recomendación y obtención de "Artistas Similares".
* **[Ticketmaster Discovery API](https://developer.ticketmaster.com/products-and-docs/apis/discovery-api/v2/):** Búsqueda de conciertos, festivales y disponibilidad de boletos.
* **[IP API](https://ip-api.com/docs):** Geolocalización del usuario para recomendar eventos cercanos.


## ⚙️ Instalación y Ejecución Local

### ✅ Prerrequisitos
- **[Python 3.12+](https://www.python.org/downloads/)** (con soporte para `venv`)
- **[Node.js (LTS)](https://nodejs.org/)** y `npm`
- **[Docker y Docker Compose](https://docs.docker.com/get-docker/)**

### 👷 Configuración inicial
Clona el repositorio y crea los archivos correspondientes a variables de entorno:
- `backend/.env` tomando como referencia la plantilla [`backend/.env.example`](backend/.env.example).
- `frontend/.env` tomando como referencia la plantilla [`frontend/.env.example`](frontend/.env.example).

Luego, despliega las instrucciones según tu sistema operativo:

> **Nota:** Si trabajas desde **WSL 2**, sigue los comandos de la pestaña de **Linux** y asegúrate de habilitar la integración con WSL en *Docker Desktop > Settings > Resources > WSL Integration*.

<details>
<summary><img src="https://img.shields.io/badge/Linux-d3d3d3?style=flat-square&logo=linux&logoColor=black" alt="Linux"></summary>

```bash
# Backend
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Frontend
cd ../frontend
npm install
```
</details>

<details>
<summary><img src="https://img.shields.io/badge/macOS-d3d3d3?style=flat-square&logo=apple&logoColor=black" alt="macOS"></summary>

```bash
# Backend
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Frontend
cd ../frontend
npm install
```
</details>

<details>
<summary><img src="https://img.shields.io/badge/Windows-d3d3d3?style=flat-square&logo=windows&logoColor=black" alt="Windows"></summary>

<!--
el logo de windows no existe en shields): 
se deja indicado por si en el futuro vuelve a incorporarse al catalogo
-->

Para **PowerShell**:

```powershell
# Backend
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt

# Frontend
cd ..\frontend
npm install
```

</details>


### 🎶 Inicialización del sistema
El proyecto opera con tres servicios simultáneos en desarrollo local y requiere **dos terminales** abiertas:

#### Terminal para Base de datos y Backend
Desde la carpeta `backend/`, levanta PostgreSQL y activa el entorno virtual antes de iniciar el servidor:

```bash
cd backend

# Levanta la Base de datos PostgreSQL (puerto 5432)
docker compose up -d

# Activa el entorno virtual
source venv/bin/activate        # Linux / macOS / WSL
# .\venv\Scripts\Activate.ps1   # Windows (PowerShell)

# Levanta API FastAPI (puerto 8000)
uvicorn main:app --reload
```

#### Terminal para Frontend
En una nueva terminal, ubícate en el directorio `frontend/` y levanta la vista del cliente:

```bash
cd frontend

# Cliente React + Vite (puerto 5173)
npm run dev
```

Una vez activos los servicios, con la configuración por defecto la aplicación estará disponible en [`http://localhost:5173`](http://localhost:5173) y la documentación interactiva de la API (Swagger) en [`http://127.0.0.1:8000/docs`](http://127.0.0.1:8000/docs). En caso de haber modificado los puertos o hosts para las variables de entorno, consulta las rutas establecidas localmente.

> **Nota:** Al finalizar, detén el contenedor de la base de datos ejecutando `docker compose stop` dentro de `backend/` (o `docker compose down` para eliminar el contenedor conservando los datos del volumen).

### 💻 Ejecución de pruebas
Requiere de una **tercera terminal** con el entorno virtual activo dentro de `backend/`:

```bash
cd backend

# Activa el entorno virtual
source venv/bin/activate        # Linux / macOS / WSL
# .\venv\Scripts\Activate.ps1   # Windows (PowerShell)

# Ejecuta las pruebas
pytest
```



## 📋 Gestión del Proyecto
El seguimiento de requerimientos y tareas se gestiona a través de [GitHub Projects](https://github.com/orgs/SE-7003-2027/projects/1).


## 🤝 Contribuciones

Si deseas contribuir con GigMatch, por favor asegúrate de leer nuestra [Guía de Contribución](CONTRIBUTING.md) **antes de realizar un pull request**.

### 👥 Equipo y Contribuidores

<a href="https://github.com/SE-7003-2027/GigMatch-Finder-Conciertos/graphs/contributors">
  <img src="https://contrib.rocks/image?repo=SE-7003-2027/GigMatch-Finder-Conciertos" alt="Contributors" />
</a>