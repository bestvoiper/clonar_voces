import csv
import tempfile
import shutil
from pathlib import Path
from typing import List

from huggingface_hub import HfApi, DatasetCard, DatasetCardData


def push_dataset(token: str, repo_id: str, private: bool, project, samples: List) -> str:
    """
    Build a dataset folder and push it to HuggingFace Hub.
    Returns the URL of the created dataset repository.
    """
    api = HfApi(token=token)

    api.create_repo(repo_id=repo_id, repo_type="dataset", private=private, exist_ok=True)

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        wavs_dir = tmp / "wavs"
        wavs_dir.mkdir()

        metadata_path = tmp / "metadata.csv"
        with open(metadata_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f, delimiter="|")
            writer.writerow(["file_name", "text", "speaker"])
            for sample in samples:
                src = Path(sample.file_path)
                if src.exists():
                    dst = wavs_dir / sample.filename
                    shutil.copy2(src, dst)
                    writer.writerow([f"wavs/{sample.filename}", sample.text, project.label])

        card_data = DatasetCardData(
            language=["es"] if project.language.lower().startswith("span") else [project.language.lower()[:2]],
            license="cc-by-4.0",
            task_categories=["text-to-speech"],
            tags=["tts", "voice-cloning", "voicelab"],
        )
        card = DatasetCard.from_template(
            card_data,
            template_str=(
                "---\n{{ card_data }}\n---\n\n"
                f"# {project.name}\n\n"
                f"{project.description or 'Voice cloning dataset generated with VoiceLab.'}\n\n"
                f"- **Language**: {project.language}\n"
                f"- **Speaker label**: {project.label}\n"
                f"- **Total samples**: {len(samples)}\n"
                f"- **Model used**: `{project.model_path}`\n\n"
                "## Format\n\n"
                "CSV metadata with `|` delimiter: `file_name|text|speaker`\n"
            ),
        )
        card.save(tmp / "README.md")

        api.upload_folder(
            folder_path=str(tmp),
            repo_id=repo_id,
            repo_type="dataset",
        )

    return f"https://huggingface.co/datasets/{repo_id}"
