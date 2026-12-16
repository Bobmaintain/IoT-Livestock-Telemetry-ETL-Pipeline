import os
from pathlib import Path
from dataclasses import dataclass

ROOT = Path(__file__).resolve().parents[2]
@dataclass(frozen=True)

class Settings:
    input_path: Path = ROOT/'data/raw/raw_iot_collars.csv'
    output_dir: Path = ROOT/'data/processed'
    quarantine_dir: Path = ROOT/'data/quarantine'
    database_url: str = f"sqlite:///{ROOT/'data/livestock_telemetry.db'}"
    temperature_min_c: float = 35.0
    temperature_max_c: float = 42.0
    @classmethod
    def from_env(cls):
        d = cls()
        return cls(Path(os.getenv('INPUT_PATH', str(d.input_path))),
                   Path(os.getenv('OUTPUT_DIR', str(d.output_dir))),
                   Path(os.getenv('QUARANTINE_DIR', str(d.quarantine_dir))),
                   os.getenv('DATABASE_URL', d.database_url))
