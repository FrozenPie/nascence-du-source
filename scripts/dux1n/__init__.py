"""DuX1 native format N1, lab build (job J-5950, spec docs/reviews/jsondu_format_spec.md section 4)."""


def open_volume(path, reader, registry=None, others=None):
    """Open a volume for reading. `reader` is "du" (a DuView) or "lab" (a LabView). Spec 4.5 item 2."""
    if reader == "du":
        from .duview import DuView
        return DuView(path, registry=registry, others=others)
    if reader == "lab":
        import importlib
        return importlib.import_module(__name__ + ".lab").LabView(path, registry=registry, others=others)
    raise ValueError("reader must be 'du' or 'lab'")
