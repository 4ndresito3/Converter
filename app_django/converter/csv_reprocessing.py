"""Return imports blocked by missing aliases to the watchfolder queue."""

from pathlib import Path

from .models import WatchFolder


def reactivate_csv(filename, folders):
    # Pending entries contain filenames, never paths supplied by the browser.
    name = Path(filename)
    if "/" in filename or "\\" in filename or name.suffix.lower() not in {".csvprocesado", ".csv"}:
        raise ValueError(f"Nombre de CSV pendiente no válido: {filename}.")
    matches = []
    for folder in folders:
        source = folder / name.with_suffix(".csvprocesado")
        target = folder / name.with_suffix(".csv")
        if source.exists() or target.exists():
            if source.is_symlink() or target.is_symlink():
                raise ValueError(f"No se puede reactivar un enlace simbólico: {filename}.")
            matches.append((source, target))
    if not matches:
        raise ValueError(f"No se encuentra {filename} en las carpetas vigiladas.")
    if len(matches) != 1:
        raise ValueError(f"{filename} aparece en varias carpetas vigiladas; no se puede identificar el original.")
    source, target = matches[0]
    if source.exists():
        if target.exists():
            raise ValueError(f"Ya existe {target.name}; no se ha sobrescrito el archivo.")
        if not source.is_file():
            raise ValueError(f"{filename} no es un archivo.")
        source.rename(target)
    elif not target.is_file():
        raise ValueError(f"{target.name} no es un archivo.")
    # A file already named .csv is already queued (e.g. after an interrupted save).


def reactivate_pending_csvs(pending):
    """Keep failed filenames so the administrator can retry without losing them."""
    # Legacy lists have no associated filenames to reactivate.
    if not isinstance(pending, dict):
        return {}, []
    folders = {Path(path).resolve() for path in WatchFolder.objects.values_list("ruta", flat=True)}
    remaining = dict(pending)
    errors = []
    for filename in pending:
        try:
            if filename:
                reactivate_csv(filename, folders)
            remaining.pop(filename)
        except (OSError, ValueError) as error:
            errors.append(str(error))
    return remaining, errors
