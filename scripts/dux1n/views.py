"""The questions both views answer (spec 4.2.10), in terms of id strings. The Du-ness lives in the engine a view
holds, not here; this module never imports `lab`."""
import numpy as np

from .engine import Engine, Rows, SegmentDamaged, log
from .model import MEMBER_OF


_RD_COLS = ("seq", "rid", "rater", "method", "verdict", "space", "num", "taken", "numkind", "snap", "n", "conf", "pin")
_RD_OBJ = ("rater", "method", "verdict", "space", "numkind")


def _empty_on_damage(empty):
    def deco(fn):
        def wrapped(self, *a, **kw):
            try:
                return fn(self, *a, **kw)
            except SegmentDamaged as e:
                if not self._quiet_damage:
                    raise
                log.warning("DuX1 N1: %s (answered as absent)", e)
                return empty()
        wrapped.__name__, wrapped.__doc__ = fn.__name__, fn.__doc__
        return wrapped
    return deco


class Questions:
    _quiet_damage = False

    def _rid(self, id):
        return int(self._e.rids_of([id])[0])

    def ids(self, rids):
        """Id strings for an array of rids taken from a result."""
        return self._e.ids_of(rids)

    @property
    def last_seq(self):
        return self._e.last_seq if self._e.limit is None else min(self._e.last_seq, self._e.limit)

    @_empty_on_damage(lambda: Rows(seq=np.zeros(0, np.int64), rid=np.zeros(0, "<u4"), role=np.zeros(0, object),
                                   type=np.zeros(0, object), _ui=np.zeros(0, np.int64), _j=np.zeros(0, np.int64)))
    def links(self, id, type=None, role=None):
        """All current links that have `id` at an end, whatever its role (both directions). One row per end hit:
        seq, rid (the link), role (the role `id` plays), type."""
        return self._e.links_on(self._rid(id), type, role)

    def ends(self, links):
        """Every end of the links in a `links` result: owner, rid, role, ord, pin, vol."""
        return self._e.ends_of(links)

    @_empty_on_damage(list)
    def neighbors(self, id, type=None, role=None):
        """Ids at the other ends of the links on `id` (one hop)."""
        rid = self._rid(id)
        ln = self._e.links_on(rid, type, role)
        if not len(ln):
            return []
        e = self._e.ends_of(ln)
        return self._e.ids_of(np.unique(e.rid[e.rid != rid]))

    @_empty_on_damage(lambda: Rows(**{k: np.zeros(0, object if k in _RD_OBJ else np.float64) for k in _RD_COLS}))
    def readings(self, id, rater=None, space=None):
        """Readings about a link or record, one row per reading; grouped by rater at most, never combined."""
        return self._e.readings_on(self._rid(id), rater, space)

    @_empty_on_damage(lambda: False)
    def pair_read(self, a, b, rater):
        """Has a link joining `a` and `b` been read by `rater`. A Du view counts only readings it may see."""
        ra, rb = self._e.rids_of([a, b]).tolist()
        return self._e.pair_read(ra, rb, rater)

    @_empty_on_damage(list)
    def fetch(self, ids):
        """Current records for these ids that the view may see, in order; anything else is simply absent."""
        return self._e.fetch_rids(self._e.rids_of(list(ids)))

    @_empty_on_damage(list)
    def scan(self, kind=None, type=None):
        """Ids of current records of a kind and/or type (from the bitmap sets)."""
        return self._e.ids_of(self._e.scan_rids(kind, type))

    @_empty_on_damage(lambda: 0)
    def count(self, kind=None, type=None):
        return int(len(self._e.scan_rids(kind, type)))

    @_empty_on_damage(lambda: None)
    def weight(self, link, rater, space, T):
        """Current value of a changing weight (4.1.5): latest snapshot at or before T, decayed by the type's rule."""
        return self._e.weight(self._rid(link), rater, space, T)

    @_empty_on_damage(list)
    def members(self, bracket):
        """Member ids of a bracket, by `ord` then arrival (membership is a MEMBER_OF/1 link, 4.1.6)."""
        ln = self._e.links_on(self._rid(bracket), MEMBER_OF, "group")
        if not len(ln):
            return []
        e = self._e.ends_of(ln)
        m = e.role == "member"
        o = np.lexsort((ln.seq[e.owner[m]], e.ord[m]))
        return self._e.ids_of(e.rid[m][o])

    @_empty_on_damage(list)
    def groups(self, member):
        ln = self._e.links_on(self._rid(member), MEMBER_OF, "member")
        if not len(ln):
            return []
        e = self._e.ends_of(ln)
        return self._e.ids_of(np.unique(e.rid[e.role == "group"]))

    def close(self):
        self._e.close()

    def __enter__(self):
        return self

    def __exit__(self, *a):
        self.close()
