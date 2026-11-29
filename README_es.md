<div align="center">
  <h1>🎸 GigMatch</h1>
  <p><em>"En un mundo donde todo está siendo digitalizado, ¡no olvides la magia de la música en vivo!"</em></p>
  
  [![Estado](https://img.shields.io/badge/Estado-En%20Desarrollo-yellow.svg)](#-estado-del-proyecto)
  [![English](https://img.shields.io/badge/Readme-English-blueviolet.svg)](README.md)
</div>

<br>

En cada pasión, existe un artista que te inspira. **GigMatch** nace con el objetivo de centralizar la escena musical local para garantizar que nunca más te pierdas la energía pura de un escenario.

**Descubre conciertos y eventos musicales, conectando de manera directa con tus artistas favoritos.**

---

## 🚀 Estado del Proyecto
**GigMatch** se encuentra en **desarrollo activo** bajo un enfoque de Producto Mínimo Viable (MVP), construyendo de forma iterativa la experiencia para conectar a los usuarios con la música en vivo.

### 📍 Nuestro Presente
Actualmente contamos con la base funcional de la plataforma, enfocada en la identidad del usuario y la comunicación entre servicios:

- **Autenticación con Spotify:** Inicio de sesión mediante OAuth 2.0 y gestión segura de sesiones.
- **Perfil musical:** Extracción y visualización de los artistas principales del usuario.
- **Geolocalización base:** Servicios iniciales en el backend para la detección de ubicación.

### 🎯 Nuestro Futuro
Para consolidar el producto final, las siguientes iteraciones estarán enfocadas en la conexión con un catálogo real de eventos y la personalización musical y geográfica de cada usuario:

- **Próximos conciertos:** Conexión con Ticketmaster Discovery API y flujo completo para la consulta y compra de boletos.
- **Interfaz de ubicación:** Controles en el frontend para gestionar la ubicación y preferencias geográficas.
- **Recomendaciones musicales:** Integración con Last.fm API para sugerir artistas similares y ampliar el descubrimiento de eventos.

## 🛠️ Tecnologías
| Capa | Tecnologías | Responsabilidad |
| :--- | :--- | :--- |
| **Frontend** | React, Vite, JavaScript | Interfaz de usuario y consumo de la API |
| **Backend** | Python, FastAPI, Uvicorn | API REST, autenticación e integración con servicios externos |
| **Base de Datos** | PostgreSQL, Docker Compose | Persistencia de usuarios y sesiones encriptadas |
| **Calidad y CI/CD** | Pytest, Postman, GitHub Actions | Pruebas automatizadas, validación de API y flujos de integración |

### 🔌 Servicios Externos (APIs)
* **[Spotify Web API](https://developer.spotify.com/documentation/web-api):** Autenticación OAuth 2.0 y extracción del historial musical de los usuarios.
* **[Last.fm API](https://www.last.fm/api):** Algoritmo de recomendación y obtención de "Artistas Similares".
* **[Ticketmaster Discovery API](https://developer.ticketmaster.com/products-and-docs/apis/discovery-api/v2/):** Búsqueda de conciertos, festivales y disponibilidad de boletos.
* **[IP API](https://ip-api.com/docs):** Geolocalización del usuario para recomendar eventos cercanos.


## 📋 Gestión del Proyecto
El seguimiento de requerimientos y tareas se gestiona a través de [GitHub Projects](https://github.com/orgs/SE-7003-2027/projects/1).


## 🤝 Contribuciones

Si deseas contribuir con GigMatch, por favor asegúrate de leer nuestra [Guía de Contribución](CONTRIBUTING.md) **antes de realizar un pull request**.

### 👥 Equipo y Contribuidores

<a href="https://github.com/SE-7003-2027/GigMatch-Finder-Conciertos/graphs/contributors">
  <img src="https://contrib.rocks/image?repo=SE-7003-2027/GigMatch-Finder-Conciertos" alt="Contributors" />
</a>