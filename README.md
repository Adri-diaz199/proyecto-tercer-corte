# Sound Vault — Gestor y Reproductor de Audio

**Sound Vault** es una aplicación de escritorio desarrollada en **Python** y **Kivy** que permite a cada usuario gestionar su propia biblioteca musical organizada por carpetas, reproducir archivos de audio locales con controles avanzados y visualizar en tiempo real cuál es su canción más escuchada según el tiempo acumulado de reproducción.

## Documentación Técnica Interactiva

Puedes explorar una presentación web detallada sobre la arquitectura, el flujo de pantallas y el funcionamiento interno de los algoritmos de este proyecto en el siguiente enlace:

* **[Ver Documentación Web de Sound Vault](https://sound-vault-documentaci-n-t-cnica-7eaf792390-mvo3yq6cj.vercel.app/)**

## Características Principales

### 1. Autenticación Segura por Usuario

* **Registro e Inicio de Sesión:** Validación de formato de correo electrónico mediante expresiones regulares (`re`) y verificación de contraseñas.

* **Cifrado de Credenciales:** Las contraseñas nunca se almacenan en texto plano; se protegen utilizando un `salt` aleatorio de 16 bytes (`os.urandom(16)`) y derivación de clave **PBKDF2-HMAC-SHA256** con `100,000` iteraciones (`hashlib.pbkdf2_hmac`).

* **Bibliotecas Aisladas:** Cada cuenta registrada mantiene su propio espacio independiente de carpetas y pistas.

### 2. Gestión de Carpetas (Playlists) y Búsqueda Literal

* **Operaciones CRUD de Carpetas:** Creación, renombrado (validando nombres duplicados) y eliminación de carpetas con limpieza automática de la reproducción si la carpeta eliminada estaba sonando.

* **Navegación Rápida:** Incluye una barra lateral (*sidebar*) dentro de la vista de carpeta para cambiar entre colecciones sin regresar al menú principal.

* **Búsqueda Algorítmica (`search_folders`):** Implementada mediante comparación carácter por carácter (ventana deslizante con ciclos `for` anidados) sin alterar el texto de entrada, conservando literalmente todos los espacios (al inicio, en medio y al final) e ignorando diferencias entre mayúsculas y minúsculas.

### 3. Gestión de Pistas de Audio

* **Explorador Integrado:** Selección de archivos locales (`.mp3`, `.wav`, `.ogg`, `.flac`, `.m4a`) mediante `FileChooserListView` o ingreso manual de ruta.

* **Detección Automática de Metadatos:** Lectura automática de la duración real del archivo de audio al importarlo y formateo en `H:MM:SS` o `MM:SS`.

* **Edición y Eliminación:** Modificación del nombre visible y de la duración de cada pista con validación estricta de formato de tiempo.

### 4. Reproductor de Audio con Cola Dinámica

* **Controles Completos (`AudioPlayerMixin`):** Botones de **Anterior**, **Detener**, **Siguiente**, modo aleatorio (**Shuffle ON/OFF**) y control deslizante vertical de volumen (`0%` a `100%`).

* **Cola de Reproducción (`build_playlist_queue`):** Construcción dinámica de la cola secuencial o barajada manteniendo la pista actual como punto de partida.

* **Barra de Progreso Interactiva (*Seek*):** Permite adelantar o retroceder a cualquier segundo de la pista y reprograma automáticamente el temporizador (`Clock.schedule_once`) de avance a la siguiente canción.

### 5. Estadística en Tiempo Real: Canción Más Escuchada

* **Medición por Segundos Reales (`time.time()`):** En lugar de contar únicamente clics de reproducción, el backend mide los segundos exactos transcurridos mientras cada canción está activa (`listened_seconds`), acumulando el tiempo en cada cambio de pista, pausa/detención o actualización de progreso.

* **Indicador en Vivo en el Encabezado:** El panel superior derecho de `IndexScreen` consulta `get_most_played_song(mail)` y muestra dinámicamente el nombre de la pista líder, la carpeta a la que pertenece y el tiempo total escuchado formateado como reloj.

## Arquitectura del Proyecto

El proyecto sigue una separación clara entre la capa de interfaz gráfica y la lógica de negocio:

```
sound-vault/
├── frontend.py                 # Interfaz gráfica en Kivy, pantallas, estilos y controles de audio
├── funcionalidad_basica.py     # Lógica de negocio, autenticación, gestión de datos y motor de audio
└── README.md                   # Documentación del proyecto
```

### Flujo de Pantallas (`frontend.py`)

1. **`BootMenuScreen` (`menu`):** Pantalla de bienvenida con acceso a inicio de sesión, registro o salida.

2. **`LoginScreen` (`login`):** Autenticación de usuarios existentes.

3. **`RegisterScreen` (`register`):** Creación de nuevas cuentas con confirmación de contraseña.

4. **`IndexScreen` (`index`):** Panel principal del usuario con creación/búsqueda de carpetas, tarjeta en vivo de la **canción más escuchada** y controles de reproducción acoplados.

5. **`FolderMenuScreen` (`folder_menu`):** Vista de tres columnas con navegador lateral de carpetas, gestor de canciones de la carpeta activa, control vertical de volumen y dock inferior de reproducción.

6. **`EditSongScreen` (`edit_song`):** Formulario para editar el nombre y la duración de una pista seleccionada.

### Diseño Visual

* Paleta personalizada **"Naranja y Violeta"**: Ámbar (`#F4A100`), Naranja (`#E8730C`), Violeta (`#7A3E9D`), Ciruela (`#3E1F47`) y Negro Profundo (`#1A1423`).

* Widgets reutilizables con renderizado vectorial en `canvas` (`StyledButton` con efecto *hover*, `StyledInput` con foco iluminado y `RichScreen` con tarjetas redondeadas y sombras).

## Requisitos e Instalación

### Prerrequisitos

* **Python 3.10** o superior.

* **Kivy 2.2.0** o superior (con soporte de audio como `ffpyplayer`, `sdl2` o `gstreamer`).

### Pasos de Instalación

1. Clona este repositorio en tu equipo:

   ```bash
   git clone https://github.com/tu-usuario/sound-vault.git
   cd sound-vault
   ```

2. Crea y activa un entorno virtual (opcional, recomendado):

   ```bash
   python -m venv .venv
   # En Linux / macOS:
   source .venv/bin/activate
   # En Windows:
   .venv\Scripts\activate
   ```

3. Instala Kivy:

   ```bash
   pip install kivy
   ```
4. Instala dependencia necesaria para windows (soporte de archivos mp3):

   ```bash
   python -m pip install "kivy[media]"
   ```
## Ejecución

Para iniciar la aplicación, ejecuta el archivo principal de la interfaz desde la raíz del proyecto:

```bash
python frontend.py
```

## Detalles Técnicos Destacados

* **Rastreo Preciso de Tiempo de Escucha:** La función `register_listened_time()` calcula la diferencia `time.time() - play_started_at` antes de cualquier transición de estado (`play_song`, `next_song`, `prev_song`, `toggle_shuffle`, `stop_song` y `get_playback_progress`), garantizando que no se pierdan segundos ni se dependa de inconsistencias en `SoundLoader.get_pos()`.

* **Sincronización entre Pantallas (`AudioPlayerMixin`):** Todas las vistas posteriores al inicio de sesión heredan de `AudioPlayerMixin`, manteniendo sincronizados el estado de reproducción, el volumen, el modo *Shuffle*, la barra de progreso y la tarjeta de estadísticas en `IndexScreen`.
