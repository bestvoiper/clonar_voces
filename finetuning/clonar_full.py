import torch
import soundfile as sf
import os
import math
import time
import multiprocessing
import warnings
import logging

# ==========================================
# 0. OPTIMIZACIÓN DE MEMORIA CUDA
# ==========================================
# Ayuda a evitar la fragmentación en tarjetas Blackwell grandes
os.environ["PYTORCH_ALLOC_CONF"] = "expandable_segments:True"

from qwen_tts import Qwen3TTSModel

# ==========================================
# 1. CONFIGURACIÓN PARA BLACKWELL (95GB ÚTILES)
# ==========================================
# Cada proceso consume ~6GB en picos de generación. 
# 15 workers * 6GB = 90GB (Margen de seguridad de 5GB).
NUM_WORKERS = 8

MODEL_PATH = "./Qwen3-TTS-12Hz-1.7B-Base"
INPUT_TXT = "/workspace/metadata.txt"
REF_AUDIO = "/workspace/jhonattan.wav"
REF_TEXT = "Queremos contarte que tenemos nuevas soluciones diseñadas para optimizar tu operación y reducir costos. Nuestro equipo puede asesorarte para encontrar la opción que mejor se adapte a tu negocio."

OUTPUT_ROOT = "/workspace/Dataset_Sintetico_Paralelo"
OUTPUT_WAVS_DIR = os.path.join(OUTPUT_ROOT, "wavs")

# Silenciar ruidos de logs
warnings.filterwarnings("ignore")
logging.getLogger("transformers").setLevel(logging.ERROR)

# ==========================================
# 2. FUNCIÓN DEL TRABAJADOR (WORKER)
# ==========================================

def worker_process(worker_id, lines_chunk, device_id):
    """
    Cada worker usa SDPA (Flash Attention nativo de Torch 2.8)
    """
    torch.set_grad_enabled(False)
    
    try:
        # Carga del modelo optimizada para Blackwell
        model = Qwen3TTSModel.from_pretrained(
            MODEL_PATH,
            device_map=device_id,
            torch_dtype=torch.bfloat16,
            attn_implementation="sdpa" 
        )
        
        worker_meta_path = os.path.join(OUTPUT_ROOT, f"metadata_part_{worker_id}.csv")
        os.makedirs(OUTPUT_WAVS_DIR, exist_ok=True)

        processed_count = 0
        
        with open(worker_meta_path, "a", encoding="utf-8") as meta_file:
            for idx, (global_index, text) in enumerate(lines_chunk):
                filename = f"{global_index}.wav"
                file_path = os.path.join(OUTPUT_WAVS_DIR, filename)

                # Saltar si ya existe y no es basura (OOM previo)
                if os.path.exists(file_path) and os.path.getsize(file_path) > 2000:
                    continue

                try:
                    # Limpiar fragmentación antes de síntesis pesada
                    torch.cuda.empty_cache()

                    wavs, sr = model.generate_voice_clone(
                        text=text.strip(),
                        language="Spanish",
                        ref_audio=REF_AUDIO,
                        ref_text=REF_TEXT,
                    )
                    
                    sf.write(file_path, wavs[0], sr)
                    
                    # Formato metadata: path|texto|label
                    meta_file.write(f"wavs/{filename}|{text.strip()}|carolina_sintetica\n")
                    meta_file.flush()
                    
                    processed_count += 1
                    if processed_count % 20 == 0:
                        print(f"🔥 [Worker {worker_id}] -> {idx+1}/{len(lines_chunk)} frases")

                except Exception as e:
                    if "memory" in str(e).lower():
                        print(f"🚨 [Worker {worker_id}] OOM Detectado en {filename}. Reintentando...")
                        torch.cuda.empty_cache()
                        time.sleep(1)
                    else:
                        print(f"⚠️ Error en {filename}: {e}")

    except Exception as e:
        print(f"💀 Fallo fatal en Worker {worker_id}: {e}")

# ==========================================
# 3. ORQUESTADOR PRINCIPAL
# ==========================================

def main():
    start_time = time.time()
    if not os.path.exists(OUTPUT_ROOT): os.makedirs(OUTPUT_ROOT)

    # --- LIMPIEZA PREVENTIVA ---
    # Borrar archivos de 0 bytes o corruptos por el error anterior
    if os.path.exists(OUTPUT_WAVS_DIR):
        print("🧹 Limpiando archivos corruptos de sesiones anteriores...")
        for f in os.listdir(OUTPUT_WAVS_DIR):
            fpath = os.path.join(OUTPUT_WAVS_DIR, f)
            if os.path.getsize(fpath) < 1000: # Menos de 1KB es basura
                os.remove(fpath)

    # Leer dataset
    print(f"📂 Cargando: {INPUT_TXT}")
    with open(INPUT_TXT, 'r', encoding='utf-8') as f:
        all_lines = [line.strip() for line in f if line.strip()]

    total_lines = len(all_lines)
    indexed_lines = list(enumerate(all_lines, 1))
    chunk_size = math.ceil(total_lines / NUM_WORKERS)
    chunks = [indexed_lines[i:i + chunk_size] for i in range(0, total_lines, chunk_size)]
    
    print(f"🚀 INICIANDO MODO BLACKWELL STABLE | {NUM_WORKERS} WORKERS")
    print(f"📊 Procesando {total_lines} frases en total...")

    multiprocessing.set_start_method('spawn', force=True)
    processes = []

    for i in range(len(chunks)):
        p = multiprocessing.Process(target=worker_process, args=(i, chunks[i], "cuda:0"))
        processes.append(p)
        p.start()

    for p in processes:
        p.join()

    # Consolidar Metadata final
    print("\n🔗 Unificando archivos metadata...")
    full_meta_path = os.path.join(OUTPUT_ROOT, "metadata.csv")
    unique_lines = set() # Para evitar duplicados si reanudaste
    
    with open(full_meta_path, 'w', encoding='utf-8') as outfile:
        for i in range(NUM_WORKERS):
            part_path = os.path.join(OUTPUT_ROOT, f"metadata_part_{i}.csv")
            if os.path.exists(part_path):
                with open(part_path, 'r', encoding='utf-8') as infile:
                    for line in infile:
                        if line not in unique_lines:
                            outfile.write(line)
                            unique_lines.add(line)

    elapsed = (time.time() - start_time) / 60
    print(f"\n✅ PROCESO COMPLETADO")
    print(f"⏱️ Tiempo total: {elapsed:.2f} minutos")
    print(f"⚡ Velocidad: {total_lines/elapsed:.2f} frases/min")

if __name__ == "__main__":
    main()
