"""Count meaningful application source-code lines separately from tests and generated artifacts."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE_DIRS = [ROOT / "backend" / "apps", ROOT / "backend" / "common", ROOT / "backend" / "config", ROOT / "frontend" / "src", ROOT / "ml"]
EXCLUDED_PARTS = {"migrations", "tests", "__pycache__", "node_modules", "dist", ".venv"}
EXTS = {".py", ".ts", ".tsx", ".css"}


def count_lines(dirs: list[Path]) -> dict[str, int]:
    counts: dict[str, int] = {"python": 0, "typescript": 0, "css": 0, "files": 0}
    for base in dirs:
        if not base.exists():
            continue
        for path in base.rglob("*"):
            if not path.is_file() or path.suffix not in EXTS:
                continue
            if any(part in EXCLUDED_PARTS for part in path.parts):
                continue
            counts["files"] += 1
            lines = [ln for ln in path.read_text(encoding="utf-8", errors="ignore").splitlines() if ln.strip()]
            if path.suffix == ".py":
                counts["python"] += len(lines)
            elif path.suffix in (".ts", ".tsx"):
                counts["typescript"] += len(lines)
            elif path.suffix == ".css":
                counts["css"] += len(lines)
    counts["total_loc"] = counts["python"] + counts["typescript"] + counts["css"]
    return counts


if __name__ == "__main__":
    summary = count_lines(SOURCE_DIRS)
    print(f"Source files: {summary['files']}")
    print(f"Python LOC:   {summary['python']}")
    print(f"TS/TSX LOC:   {summary['typescript']}")
    print(f"CSS LOC:      {summary['css']}")
    print(f"Total LOC:    {summary['total_loc']}")
