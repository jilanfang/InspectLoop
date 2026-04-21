from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class AnomalyRunConfig:
    model: str
    dataset_root: Path
    category: str | None = None
    output_dir: Path = Path("outputs/runs/anomaly")


def require_anomalib() -> object:
    try:
        import anomalib  # type: ignore
    except ImportError as exc:
        raise RuntimeError(
            "anomalib is required for anomaly training. Install optional dependencies with "
            "`pip install -e '.[anomaly]'`."
        ) from exc
    return anomalib


def describe_run(config: AnomalyRunConfig) -> dict[str, str]:
    return {
        "model": config.model,
        "dataset_root": str(config.dataset_root),
        "category": config.category or "",
        "output_dir": str(config.output_dir),
    }


def train_anomaly(config: AnomalyRunConfig) -> object:
    require_anomalib()
    from anomalib.data import MVTecAD  # type: ignore
    from anomalib.engine import Engine  # type: ignore
    from anomalib.models import EfficientAd, Patchcore  # type: ignore

    datamodule = MVTecAD(root=config.dataset_root, category=config.category or "bottle")
    model = Patchcore() if config.model == "patchcore" else EfficientAd()
    engine = Engine(default_root_dir=config.output_dir)
    return engine.fit(model=model, datamodule=datamodule)
