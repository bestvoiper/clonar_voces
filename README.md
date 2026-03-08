# VoiceLab - Plataforma de Datasets TTS

Plataforma web interna para crear, auditar y publicar datasets de clonacion de voz usando **Qwen3-TTS**.

Permite que tu equipo genere miles de audios sinteticos a partir de un audio de referencia, los revise visualmente con un reproductor de waveform, y los publique directamente como dataset privado en HuggingFace Hub.

---

## Que hace esta herramienta

1. **Clonacion de voz automatizada** - A partir de un audio de referencia (`.wav`) y una lista de frases, genera audios sinteticos con la voz clonada usando el modelo Qwen3-TTS-12Hz-1.7B-Base.
2. **Auditoria visual** - Reproductor de audio con waveform integrado para escuchar, aprobar o rechazar cada muestra generada.
3. **Trabajo en equipo** - Sistema de login con roles (admin/miembro). El admin crea cuentas para sus companeros y todos pueden colaborar en la creacion de datasets.
4. **Publicacion a HuggingFace** - Conecta tu cuenta de HuggingFace con tu token y publica el dataset aprobado como repositorio **privado** directamente desde la interfaz.

---

## Requisitos

- Python 3.9+
- Node.js 18+ (para compilar el frontend)
- GPU con CUDA (necesaria para la generacion TTS)
- El modelo `Qwen3-TTS-12Hz-1.7B-Base` descargado localmente

---

## Instalacion rapida

```bash
cd finetuning/webapp
bash setup.sh
```

El script instala las dependencias Python, compila el frontend Vue, crea la base de datos SQLite y genera el usuario admin inicial.

## Instalacion manual

### 1. Dependencias Python

```bash
source venv_qwen/bin/activate
cd finetuning/webapp
pip install -r requirements.txt
```

### 2. Frontend

```bash
cd finetuning/webapp/frontend
npm install
npm run build
```

### 3. Iniciar servidor

```bash
cd finetuning/webapp
uvicorn backend.main:app --host 0.0.0.0 --port 8880
```

Abrir en el navegador: `http://localhost:8880`

---

## Credenciales por defecto

| Campo      | Valor      |
|------------|------------|
| Usuario    | `admin`    |
| Contrasena | `admin123` |

Despues del primer login, crea nuevas cuentas para tu equipo desde el panel de **Usuarios**.

---

## Como usar la plataforma

### Paso 1: Crear un proyecto

Al crear un proyecto debes configurar:

| Campo               | Descripcion                                                                     |
|---------------------|---------------------------------------------------------------------------------|
| **Nombre**          | Nombre del dataset (ej: `Dataset Lucia Cobranzas`)                              |
| **Audio de ref.**   | Un archivo `.wav` de la voz a clonar (ver requisitos abajo)                     |
| **Texto de ref.**   | La transcripcion exacta de lo que se dice en el audio de referencia              |
| **Idioma**          | El idioma del dataset (Spanish, English, etc.)                                  |
| **Etiqueta**        | Nombre identificador del speaker (ej: `lucia_cobranzas`)                        |

### Paso 2: Preparar el audio de referencia

El audio de referencia es fundamental para la calidad de la clonacion. Debe cumplir:

- **Formato**: WAV (no mp3, no ogg)
- **Duracion**: Entre 3 y 15 segundos (ideal: 5-10 seg)
- **Sin silencios** al inicio ni al final
- **Sin ruido de fondo** ni musica
- **Una sola voz** hablando de forma natural
- **Calidad**: Minimo 16kHz, idealmente 24kHz o superior
- **Contenido**: El hablante debe usar un tono natural, sin leer de forma robotica

### Paso 3: Preparar el archivo de frases (metadata)

Sube un archivo de texto plano (`.txt`) con **una frase por linea**. Sin encabezados, sin delimitadores, solo el texto que quieres sintetizar.

**Formato correcto:**

```
Buenos dias, este es un mensaje para el senor Eduardo Ortiz.
Queremos brindarle opciones de pago de sus obligaciones pendientes.
Nuestro horario de atencion es de lunes a viernes de ocho de la manana a cinco y treinta de la tarde.
Mensaje de interes para la senora Maria Oliva, mucho gusto nos comunicamos de Tigo telecomunicaciones.
```

**Recomendaciones para las frases:**

- Una frase por linea, sin caracteres especiales innecesarios
- Longitud ideal: entre 20 y 200 caracteres por frase
- Frases demasiado cortas (< 10 caracteres) pueden producir audios de baja calidad
- Frases demasiado largas (> 300 caracteres) pueden causar errores de memoria en la GPU
- Los numeros deben escribirse en texto: "mil doscientos" en vez de "1200"
- Evitar abreviaciones: "doctor" en vez de "Dr."
- Puedes incluir signos de pregunta e interrogacion para controlar la entonacion

### Paso 4: Generar audios

Dentro del proyecto, en la pestana **Generar**, sube tu archivo `.txt` y presiona "Iniciar Generacion". La generacion corre en segundo plano y puedes ver el progreso en tiempo real.

### Paso 5: Auditar los audios

En la pestana **Muestras** o en la seccion global de **Auditoria**:

- Escucha cada audio con el reproductor integrado (incluye waveform visual)
- Presiona el boton verde para **aprobar** o el rojo para **rechazar**
- Puedes filtrar por estado: pendientes, aprobados, rechazados
- Puedes aprobar/rechazar por lotes seleccionando multiples muestras

### Paso 6: Publicar en HuggingFace

1. Ve a la seccion **HuggingFace** en el menu lateral
2. Ingresa tu token de acceso (obtenlo en [huggingface.co/settings/tokens](https://huggingface.co/settings/tokens))
3. Selecciona el proyecto con muestras aprobadas
4. Escribe el nombre del repositorio (ej: `mi-dataset-tts`)
5. **El repositorio se crea como privado por defecto**
6. Presiona "Publicar en HuggingFace"

El dataset se sube con la siguiente estructura:

```
mi-dataset-tts/
├── README.md          # DatasetCard generada automaticamente
├── metadata.csv       # Archivo CSV con formato: file_name|text|speaker
└── wavs/
    ├── job1_00001.wav
    ├── job1_00002.wav
    └── ...
```

El formato del `metadata.csv` es compatible con la mayoria de pipelines de entrenamiento TTS:

```
file_name|text|speaker
wavs/job1_00001.wav|Buenos dias, este es un mensaje...|lucia_cobranzas
wavs/job1_00002.wav|Queremos brindarle opciones...|lucia_cobranzas
```

---

## Variables de entorno

| Variable              | Descripcion                          | Default                                    |
|-----------------------|--------------------------------------|--------------------------------------------|
| `VOICELAB_SECRET`     | Clave secreta para JWT               | `change-me-in-production-please`           |
| `VOICELAB_MODEL_PATH` | Ruta al modelo TTS                   | `./Qwen3-TTS-12Hz-1.7B-Base`              |
| `VOICELAB_ADMIN_USER` | Nombre del admin inicial             | `admin`                                    |
| `VOICELAB_ADMIN_PASS` | Contrasena del admin inicial         | `admin123`                                 |

---

## Desarrollo

Para desarrollo con hot-reload:

**Terminal 1 - Backend:**

```bash
source venv_qwen/bin/activate
cd finetuning/webapp
uvicorn backend.main:app --host 0.0.0.0 --port 8880 --reload
```

**Terminal 2 - Frontend:**

```bash
cd finetuning/webapp/frontend
npm run dev
```

El frontend en modo desarrollo se conecta al backend via proxy (configurado en `vite.config.js`).

---

## Estructura del proyecto

```
finetuning/webapp/
├── backend/              # API FastAPI
│   ├── main.py           # Entry point + SPA serving
│   ├── config.py         # Configuracion y variables de entorno
│   ├── database.py       # SQLite + SQLAlchemy async
│   ├── models.py         # Modelos: User, Project, AudioSample, GenerationJob
│   ├── auth.py           # JWT + bcrypt
│   ├── deps.py           # Dependencias: get_current_user, require_admin
│   ├── schemas.py        # Schemas Pydantic
│   ├── routes/           # Endpoints de la API
│   │   ├── auth.py       # Login, perfil
│   │   ├── users.py      # CRUD usuarios (solo admin)
│   │   ├── projects.py   # CRUD proyectos + stats
│   │   ├── generation.py # Lanzar y monitorear jobs de generacion
│   │   ├── audio.py      # Listar, aprobar, rechazar muestras
│   │   └── huggingface.py# Login HF + publicar datasets
│   └── services/
│       ├── tts_service.py # Generacion TTS con Qwen3TTSModel
│       └── hf_service.py  # Publicacion a HuggingFace Hub
├── frontend/             # Vue 3 SPA
│   └── src/
│       ├── views/        # Paginas: Login, Dashboard, Proyectos, Auditoria, HF, Admin
│       ├── components/   # Sidebar, Modal, WaveformPlayer
│       ├── stores/       # Estado global con Pinia
│       └── api/          # Cliente HTTP con Axios
├── data/                 # Audios generados + base de datos SQLite
├── requirements.txt      # Dependencias Python del backend
├── setup.sh              # Script de instalacion automatica
└── README.md             # Documentacion de la webapp
```

---

## API REST

La API esta disponible en `/api/`:

| Endpoint                          | Metodo   | Descripcion                           |
|-----------------------------------|----------|---------------------------------------|
| `/api/auth/login`                 | `POST`   | Autenticacion (devuelve JWT)          |
| `/api/auth/me`                    | `GET`    | Datos del usuario actual              |
| `/api/users/`                     | `GET`    | Listar usuarios (solo admin)          |
| `/api/users/`                     | `POST`   | Crear usuario (solo admin)            |
| `/api/users/{id}/toggle`          | `PATCH`  | Activar/desactivar usuario            |
| `/api/projects/`                  | `GET`    | Listar proyectos                      |
| `/api/projects/`                  | `POST`   | Crear proyecto (multipart con audio)  |
| `/api/projects/stats`             | `GET`    | Estadisticas del dashboard            |
| `/api/projects/{id}`              | `GET`    | Detalle de un proyecto                |
| `/api/generation/{id}/start`      | `POST`   | Iniciar generacion (subir .txt)       |
| `/api/generation/{id}/jobs`       | `GET`    | Listar jobs de un proyecto            |
| `/api/audio/project/{id}`         | `GET`    | Listar muestras de un proyecto        |
| `/api/audio/{id}/review`          | `PATCH`  | Aprobar o rechazar una muestra        |
| `/api/audio/batch-review`         | `PATCH`  | Aprobar/rechazar en lote              |
| `/api/huggingface/login`          | `POST`   | Conectar con token de HuggingFace     |
| `/api/huggingface/status`         | `GET`    | Estado de la conexion HF              |
| `/api/huggingface/publish`        | `POST`   | Publicar dataset aprobado en HF       |

---

## Notas tecnicas

- **Motor TTS**: Qwen3-TTS-12Hz-1.7B-Base con clonacion por voice clone (3 segundos de referencia)
- **Base de datos**: SQLite (archivo en `data/voicelab.db`), no requiere instalacion adicional
- **Generacion**: Corre en background threads, un audio a la vez por seguridad de GPU
- **Almacenamiento**: Los audios se guardan en `data/audio/{project_id}/wavs/`
- **Sin Docker**: Todo corre directamente en el sistema, solo necesitas Python y Node.js
