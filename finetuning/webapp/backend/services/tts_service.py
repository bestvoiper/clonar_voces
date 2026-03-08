import os
import math
import time
import logging
import threading
import datetime
import warnings
import multiprocessing
from pathlib import Path

import torch
import soundfile as sf

from ..config import DATA_DIR, DEFAULT_MODEL_PATH

logger = logging.getLogger("voicelab.tts")
warnings.filterwarnings("ignore")

_model = None
_model_lock = threading.Lock()


def _get_model(model_path: str = None):
    global _model
    if _model is not None:
        return _model
    with _model_lock:
        if _model is not None:
            return _model
        path = model_path or DEFAULT_MODEL_PATH
        logger.info("Loading TTS model from %s ...", path)
        os.environ.setdefault("PYTORCH_ALLOC_CONF", "expandable_segments:True")
        from qwen_tts import Qwen3TTSModel
        _model = Qwen3TTSModel.from_pretrained(
            path,
            device_map="cuda:0" if torch.cuda.is_available() else "cpu",
            torch_dtype=torch.bfloat16 if torch.cuda.is_available() else torch.float32,
            attn_implementation="sdpa",
        )
        logger.info("TTS model loaded successfully")
        return _model


def generate_single(text: str, ref_audio: str, ref_text: str, language: str = "Spanish", model_path: str = None):
    """Generate a single audio clip. Returns (wav_array, sample_rate)."""
    model = _get_model(model_path)
    torch.set_grad_enabled(False)
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
    wavs, sr = model.generate_voice_clone(
        text=text.strip(),
        language=language,
        ref_audio=ref_audio,
        ref_text=ref_text,
    )
    return wavs[0], sr


def enqueue_job(job_id: int, project_id: int, lines: list, user_id: int, num_workers: int = 1):
    """Run generation in a background thread. Updates DB with progress."""
    thread = threading.Thread(
        target=_run_job,
        args=(job_id, project_id, lines, user_id, num_workers),
        daemon=True,
    )
    thread.start()


def _run_job(job_id: int, project_id: int, lines: list, user_id: int, num_workers: int):
    import asyncio
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    loop.run_until_complete(_run_job_async(job_id, project_id, lines, user_id, num_workers))
    loop.close()


def _worker_process(worker_id, lines_chunk, model_path, ref_audio, ref_text, language, audio_dir, job_id, log_queue):
    """Each worker loads the model and processes its chunk of lines."""
    torch.set_grad_enabled(False)
    os.environ.setdefault("PYTORCH_ALLOC_CONF", "expandable_segments:True")
    warnings.filterwarnings("ignore")
    logging.getLogger("transformers").setLevel(logging.ERROR)

    try:
        from qwen_tts import Qwen3TTSModel
        log_queue.put(f"[Worker {worker_id}] Cargando modelo...")
        model = Qwen3TTSModel.from_pretrained(
            model_path,
            device_map="cuda:0" if torch.cuda.is_available() else "cpu",
            torch_dtype=torch.bfloat16 if torch.cuda.is_available() else torch.float32,
            attn_implementation="sdpa",
        )
        log_queue.put(f"[Worker {worker_id}] Modelo cargado. Procesando {len(lines_chunk)} frases...")

        for idx, (global_index, text) in enumerate(lines_chunk):
            filename = f"job{job_id}_{global_index:05d}.wav"
            file_path = os.path.join(audio_dir, filename)

            if os.path.exists(file_path) and os.path.getsize(file_path) > 2000:
                log_queue.put(f"[Worker {worker_id}] SKIP {filename} (ya existe)")
                continue

            try:
                if torch.cuda.is_available():
                    torch.cuda.empty_cache()

                wavs, sr = model.generate_voice_clone(
                    text=text.strip(),
                    language=language,
                    ref_audio=ref_audio,
                    ref_text=ref_text,
                )
                sf.write(file_path, wavs[0], sr)
                duration = round(len(wavs[0]) / sr, 2)

                log_queue.put(("OK", global_index, text, filename, file_path, duration))

                if (idx + 1) % 10 == 0:
                    log_queue.put(f"[Worker {worker_id}] {idx+1}/{len(lines_chunk)} frases completadas")

            except Exception as e:
                log_queue.put(("ERROR", global_index, text, filename, file_path, str(e)))
                if "memory" in str(e).lower() and torch.cuda.is_available():
                    torch.cuda.empty_cache()
                    time.sleep(2)

        log_queue.put(f"[Worker {worker_id}] Finalizado.")

    except Exception as e:
        log_queue.put(f"[Worker {worker_id}] ERROR FATAL: {e}")


async def _run_job_async(job_id: int, project_id: int, lines: list, user_id: int, num_workers: int):
    from sqlalchemy import select as sa_select
    from ..database import async_session
    from ..models import GenerationJob, AudioSample, Project

    async with async_session() as db:
        result = await db.execute(sa_select(GenerationJob).where(GenerationJob.id == job_id))
        job = result.scalar_one()

        result = await db.execute(sa_select(Project).where(Project.id == project_id))
        project = result.scalar_one()

        audio_dir = str(DATA_DIR / "audio" / str(project_id) / "wavs")
        os.makedirs(audio_dir, exist_ok=True)

        async def append_log(msg):
            job.logs = (job.logs or "") + msg + "\n"
            await db.commit()

        await append_log(f"=== Job #{job_id} iniciado ===")
        await append_log(f"Frases: {len(lines)} | Workers: {num_workers}")
        await append_log(f"Modelo: {project.model_path}")
        await append_log(f"Ref audio: {project.ref_audio_path}")
        await append_log("")

        job.status = "running"
        await db.commit()

        if num_workers <= 1:
            # Single-worker mode: sequential in this thread
            completed = 0
            failed = 0
            for idx, text in enumerate(lines):
                filename = f"job{job_id}_{idx + 1:05d}.wav"
                file_path = os.path.join(audio_dir, filename)

                try:
                    wav, sr = generate_single(
                        text=text,
                        ref_audio=project.ref_audio_path,
                        ref_text=project.ref_text,
                        language=project.language,
                        model_path=project.model_path,
                    )
                    sf.write(file_path, wav, sr)
                    duration = round(len(wav) / sr, 2)

                    sample = AudioSample(
                        project_id=project_id, text=text, filename=filename,
                        file_path=file_path, duration=duration,
                        generated_by=user_id, job_id=job_id,
                    )
                    db.add(sample)
                    completed += 1
                    job.completed_items = completed

                    if completed % 5 == 0 or completed == len(lines):
                        await append_log(f"[{completed}/{len(lines)}] {filename} ({duration}s)")

                    await db.commit()

                except Exception as e:
                    failed += 1
                    job.failed_items = failed
                    await append_log(f"[ERROR] {filename}: {e}")
                    await db.commit()
                    if "memory" in str(e).lower() and torch.cuda.is_available():
                        torch.cuda.empty_cache()
                        time.sleep(2)

        else:
            # Multi-worker mode using multiprocessing
            await append_log(f"Iniciando {num_workers} workers en paralelo...")

            indexed_lines = list(enumerate(lines, 1))
            chunk_size = math.ceil(len(indexed_lines) / num_workers)
            chunks = [indexed_lines[i:i + chunk_size] for i in range(0, len(indexed_lines), chunk_size)]

            try:
                multiprocessing.set_start_method('spawn', force=True)
            except RuntimeError:
                pass

            log_queue = multiprocessing.Queue()
            processes = []

            for i, chunk in enumerate(chunks):
                p = multiprocessing.Process(
                    target=_worker_process,
                    args=(i, chunk, project.model_path, project.ref_audio_path,
                          project.ref_text, project.language, audio_dir, job_id, log_queue),
                )
                processes.append(p)
                p.start()

            completed = 0
            failed = 0
            alive_count = len(processes)

            while alive_count > 0 or not log_queue.empty():
                while not log_queue.empty():
                    msg = log_queue.get_nowait()
                    if isinstance(msg, tuple):
                        status_type = msg[0]
                        global_index, text, filename, file_path = msg[1], msg[2], msg[3], msg[4]
                        if status_type == "OK":
                            duration = msg[5]
                            sample = AudioSample(
                                project_id=project_id, text=text, filename=filename,
                                file_path=file_path, duration=duration,
                                generated_by=user_id, job_id=job_id,
                            )
                            db.add(sample)
                            completed += 1
                            job.completed_items = completed
                            if completed % 10 == 0:
                                await append_log(f"[{completed}/{len(lines)}] {filename} ({duration}s)")
                        else:
                            error_detail = msg[5]
                            failed += 1
                            job.failed_items = failed
                            await append_log(f"[ERROR] {filename}: {error_detail}")
                        await db.commit()
                    else:
                        await append_log(str(msg))

                alive_count = sum(1 for p in processes if p.is_alive())
                if alive_count > 0:
                    import asyncio
                    await asyncio.sleep(1)

            # Drain remaining messages
            while not log_queue.empty():
                msg = log_queue.get_nowait()
                if isinstance(msg, tuple):
                    status_type = msg[0]
                    global_index, text, filename, file_path = msg[1], msg[2], msg[3], msg[4]
                    if status_type == "OK":
                        duration = msg[5]
                        sample = AudioSample(
                            project_id=project_id, text=text, filename=filename,
                            file_path=file_path, duration=duration,
                            generated_by=user_id, job_id=job_id,
                        )
                        db.add(sample)
                        completed += 1
                        job.completed_items = completed
                    else:
                        failed += 1
                        job.failed_items = failed
                    await db.commit()
                else:
                    await append_log(str(msg))

            for p in processes:
                p.join(timeout=5)

        job.status = "completed"
        job.finished_at = datetime.datetime.utcnow()
        elapsed = (job.finished_at - job.created_at).total_seconds() / 60
        await append_log("")
        await append_log(f"=== Job #{job_id} completado ===")
        await append_log(f"Generados: {job.completed_items} | Errores: {job.failed_items} | Tiempo: {elapsed:.1f} min")
        await db.commit()
