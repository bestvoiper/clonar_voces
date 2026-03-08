# VoiceLab - Webapp

Directorio de la webapp. Para la documentacion completa, ver el [README principal](../../README.md).

## Inicio rapido

```bash
bash setup.sh
```

O manualmente:

```bash
# Backend
source ../../venv_qwen/bin/activate
pip install -r requirements.txt

# Frontend
cd frontend && npm install && npm run build && cd ..

# Servidor
uvicorn backend.main:app --host 0.0.0.0 --port 8880
```

Credenciales: `admin` / `admin123`

## Formato del archivo de frases

Archivo `.txt` con una frase por linea:

```
Buenos dias, este es un mensaje para el senor Eduardo Ortiz.
Queremos brindarle opciones de pago de sus obligaciones pendientes.
Nuestro horario de atencion es de lunes a viernes de ocho de la manana.
```

## Audio de referencia

- Formato: **WAV** (no mp3, no ogg)
- Duracion: 3-15 segundos
- Sin silencios al inicio/final
- Sin ruido de fondo
- Una sola voz, tono natural

## Publicacion a HuggingFace

Los datasets se publican como repositorios **privados** por defecto. El formato del metadata es:

```
file_name|text|speaker
wavs/job1_00001.wav|Frase generada...|nombre_speaker
```
