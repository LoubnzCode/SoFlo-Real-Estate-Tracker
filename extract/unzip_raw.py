from pathlib import Path
from dataclasses import dataclass
import shutil
import zipfile
import yaml

ROOT = Path(__file__).resolve().parents[1]   # project root, no matter where you run from
ZIP_DIR = ROOT / "data" / "raw" / "zips"
RAW_DIR = ROOT / "data" / "raw"
CONFIG = ROOT / "config" / "counties.yaml"

@dataclass
class Config:
    counties: dict[str, str]

def load_counties() -> set[str]:
    #open CONFIG and return the county numbers as a set
    with open(CONFIG) as f:
        config = Config(**yaml.safe_load(f))
    return set(config.counties.values())

def classify(filename: str) -> str | None:
    #return "nal" or "sdf" based on the file name, otherwise None
    return next((k for k in ("nal", "sdf") if filename.lower().startswith(k)), None)
    
def county_of(filename: str) -> str:
    #return the 2-digit county number, e.g. "16"  
    return filename[3:5]


def extract_zip(zip_path: Path, counties: set[str]) -> list[Path]:
    """Extract matching CSVs from one zip. Returns the paths written."""
    written = []   
    with zipfile.ZipFile(zip_path) as zf:
        for member in zf.infolist():
            name = Path(member.filename).name
            if not name.lower().endswith(".csv"):
                continue

            kind = classify(name)
            if kind is None:
                print(f"skip (unknown type): {name}")
                continue

            county = county_of(name)
            if county not in counties:
                print(f"skip (county {county}): {name}")
                continue

            dest_dir = RAW_DIR / kind
            dest_dir.mkdir(parents=True, exist_ok=True)
            dest = dest_dir / name

            with zf.open(member) as src, open(dest, "wb") as dst:
                shutil.copyfileobj(src, dst)

            written.append(dest)
            print(f"wrote {dest}")
    return written


def main():
    counties = load_counties()
    zips = sorted(ZIP_DIR.glob("*.zip"))
    if not zips:
        print(f"No zip files found in {ZIP_DIR}")
        return
    for zip in zips:
        extract_zip(zip,counties)  
  

if __name__ == "__main__":
    main()