"""Read-only access to the stores. SQLite is opened with mode=ro; JSON files are opened for reading only.

No function here creates, writes or lists anything under the data folder: every path is named, never discovered.
"""
import json
import os
import sqlite3

DB_REL = os.path.join("memory", "nascence.db")


class Stores:
    """The stores under one data folder. A missing file reads as empty and is listed in `missing`."""

    def __init__(self, data_dir):
        self.data_dir = os.path.abspath(data_dir)
        self.missing = []
        self._db = None

    def path(self, rel):
        return os.path.join(self.data_dir, rel)

    def json(self, rel, default=None):
        p = self.path(rel)
        if not os.path.isfile(p):
            self.missing.append(rel)
            return default
        with open(p, "r", encoding="utf-8") as f:
            return json.load(f)

    def jsonl(self, rel):
        p = self.path(rel)
        if not os.path.isfile(p):
            self.missing.append(rel)
            return []
        out = []
        with open(p, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    try:
                        out.append(json.loads(line))
                    except ValueError:
                        pass
        return out

    def db(self):
        """One read-only connection (URI mode=ro). A write through it raises sqlite3.OperationalError."""
        if self._db is None:
            p = self.path(DB_REL)
            if not os.path.isfile(p):
                self.missing.append(DB_REL)
                self._db = sqlite3.connect(":memory:")
            else:
                uri = "file:" + p.replace("\\", "/").replace("?", "%3f").replace("#", "%23") + "?mode=ro"
                self._db = sqlite3.connect(uri, uri=True)
        return self._db

    def has_table(self, name):
        return bool(self.db().execute("select 1 from sqlite_master where type='table' and name=?", (name,)).fetchone())

    def q(self, sql, args=()):
        return self.db().execute(sql, args).fetchall()

    def close(self):
        if self._db is not None:
            self._db.close()
            self._db = None
