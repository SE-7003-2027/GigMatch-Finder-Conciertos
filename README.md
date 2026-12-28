<div align="center">
  <h1>🎸 GigMatch</h1>
  <p><em>"In a world where everything is being digitized, don't forget the magic of live music!"</em></p>

  [![Status](https://img.shields.io/badge/Status-Functional%20MVP-success.svg)](#-project-status)
  [![Español](https://img.shields.io/badge/Readme-Español-blueviolet.svg)](README_es.md)
</div>

Within every passion, there is an artist who inspires you. **GigMatch** was born to centralize the local music scene, ensuring you never again miss the raw energy of a live stage.

**Discover local concerts and musical events, connecting directly with your favorite artists.**

---

## 🚀 Project Status
**GigMatch** is a **functional and operational MVP** that fosters user connection with live music. It is in a stable stage, open to optimizations and new features that enrich the user experience.

### 📍 What's Live Today
Currently, **GigMatch** integrates a complete flow that starts by recognizing the user's musical taste to determine events of interest through:

- **Spotify Authentication:** Sign in via OAuth 2.0 and secure session management.
- **Music Profile:** Extraction and display of the user's top artists.
- **Music Recommendations:** Integration with MetaBrainz ListenBrainz API to suggest similar artists and expand event discovery.
- **Geolocation:** Automatic location detection and manual selection to manage geographic preferences.
- **Upcoming Concerts:** Connection to the Ticketmaster Discovery API and a complete flow for browsing and redirecting to ticket purchases.

### 🎯 Expected Contributions
To continuously improve the user experience, the project is open to contributions; some suggested areas for improvement include:

- **Integration Optimization:** Improving response times and query accuracy across Spotify, MetaBrainz, and Ticketmaster.
- **Direct Search:** Adding a search bar to look up concerts at specific venues or by individual artists.

## 🛠️ Technologies
| Layer | Technologies | Responsibility |
| :--- | :--- | :--- |
| **Frontend** | React, Vite, JavaScript | GUI and API consumption |
| **Backend** | Python, FastAPI, Uvicorn | REST API, authentication, and external service integration |
| **Database** | PostgreSQL, Docker Compose | User persistence and encrypted sessions |
| **Quality & CI/CD** | Pytest, Postman, GitHub Actions | Automated testing, API validation, and integration workflows |

### 🔌 External Integrations (APIs)
* **[Spotify Web API](https://developer.spotify.com/documentation/web-api):** OAuth 2.0 authentication and user listening history extraction.
* **[MetaBrainz](https://www.last.fm/apihttps://metabrainz.org/):** Recommendation algorithm and fetching "Similar Artists".
* **[Ticketmaster Discovery API](https://developer.ticketmaster.com/products-and-docs/apis/discovery-api/v2/):** Search for concerts, festivals, and ticket availability.
* **[IP API](https://ip-api.com/docs):** User geolocation to recommend nearby events.



## 📋 Project Management
Requirement and task tracking is managed through [GitHub Projects](https://github.com/orgs/SE-7003-2027/projects/1).

## 🤝 Contributing

If you're interested in contributing to GigMatch, please make sure to read our [Contributing Guide](CONTRIBUTING.md) **before submitting a pull request**.

### 👥 Team & Contributors

<a href="https://github.com/SE-7003-2027/GigMatch-Finder-Conciertos/graphs/contributors">
  <img src="https://contrib.rocks/image?repo=SE-7003-2027/GigMatch-Finder-Conciertos" alt="Contributors" />
</a>