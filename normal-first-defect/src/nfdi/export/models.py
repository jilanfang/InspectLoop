from __future__ import annotations

from pathlib import Path


def yolo_export_command(model_path: str | Path, export_format: str = "onnx") -> list[str]:
    return ["yolo", "export", f"model={model_path}", f"format={export_format}"]


def export_yolo_model(model_path: str | Path, export_format: str = "onnx") -> object:
    from nfdi.yolo.runner import require_ultralytics

    require_ultralytics()
    from ultralytics import YOLO  # type: ignore

    model = YOLO(str(model_path))
    return model.export(format=export_format)
