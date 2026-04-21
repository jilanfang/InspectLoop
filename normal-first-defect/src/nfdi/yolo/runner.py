from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class YoloRunConfig:
    task: str
    model: str
    data_yaml: Path
    output_dir: Path = Path("outputs/runs/yolo")
    epochs: int = 50
    imgsz: int = 640


def require_ultralytics() -> object:
    try:
        import ultralytics  # type: ignore
    except ImportError as exc:
        raise RuntimeError(
            "ultralytics is required for YOLO training. Install optional dependencies with "
            "`pip install -e '.[yolo]'`."
        ) from exc
    return ultralytics


def build_train_command(config: YoloRunConfig) -> list[str]:
    return [
        "yolo",
        config.task,
        "train",
        f"model={config.model}",
        f"data={config.data_yaml}",
        f"epochs={config.epochs}",
        f"imgsz={config.imgsz}",
        f"project={config.output_dir}",
    ]


def train_yolo(config: YoloRunConfig) -> object:
    require_ultralytics()
    from ultralytics import YOLO  # type: ignore

    model = YOLO(config.model)
    return model.train(
        data=str(config.data_yaml),
        epochs=config.epochs,
        imgsz=config.imgsz,
        project=str(config.output_dir),
    )
