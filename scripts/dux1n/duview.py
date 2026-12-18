"""The Du view (spec 4.5). It has no argument, attribute or method that widens what it sees: its engine is built
with the Du mask on and there is no way to ask for another. This module must not import `lab`."""
from .engine import Engine
from .views import Questions


class DuView(Questions):
    _quiet_damage = True                 # hidden, missing, quarantined and unavailable all answer the same

    def __init__(self, path, registry=None, others=None, _engine=None):
        for o in (others or {}).values():
            if not isinstance(o, DuView):
                raise TypeError("a Du view resolves cross-volume ends only through other Du views")
        self._e = _engine if _engine is not None else Engine(path, True, registry=registry, others=others)
        if not self._e._du:
            raise TypeError("a Du view needs a Du engine")

    def as_of(self, seq):
        """The same view as the volume stood at sequence number `seq`."""
        return DuView(None, _engine=self._e.as_of(seq))
