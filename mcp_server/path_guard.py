from pathlib import Path


def resolve_inside(root: Path, relative: str) -> Path:
    root = root.resolve()
    target = (root / relative).resolve()  # resolves .. and symlinks
    if target != root and root not in target.parents:
        raise PermissionError(f"path escapes the sandbox: {relative}")
    return target
