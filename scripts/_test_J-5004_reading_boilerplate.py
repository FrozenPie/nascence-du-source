"""J-5004: boilerplate ingress filter for reading fragments (F-5713 item 3). Flag default off; admission only."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import core
from core import ingress_boilerplate as b

K = "NASCENCE_INGRESS_READING_BOILERPLATE"
os.environ.pop(K, None)
GUT = "*** END OF THE PROJECT GUTENBERG EBOOK A STUDY IN SCARLET ***\nUpdated editions will replace the previous one."
PROSE = "The Emperor often said, in speaking of generals killed in the army, that glory was a heavy price to pay."
assert b.admit_reading_piece(GUT)                       # off: everything admitted
assert b.first_admitted([{"content": GUT}, {"content": PROSE}])["content"] == GUT
os.environ[K] = "1"
assert not b.admit_reading_piece(GUT)
assert not b.admit_reading_piece("E-text prepared by Marilynda Fraser-Cunliffe, Anne Storer, and the Online Distributed Proofreading Team")
assert b.admit_reading_piece(PROSE)
assert b.admit_reading_piece("The proofreader, on the other hand, is supposed to have corrected every typographical slip.")
# a book TITLE containing 'Project Gutenberg' does not condemn the passage (the stored prefix is ignored)
assert b.admit_reading_piece("[From 'Complete Project Gutenberg Collection of Memoirs of Napoleon'] " + PROSE)
assert not b.admit_reading_piece("[From 'X'] " + GUT)
assert b.first_admitted([{"content": GUT}, {"content": PROSE}])["content"] == PROSE
assert b.first_admitted([{"content": GUT}]) is None
# J-6677 (D-1717): a looked-up row bypasses the filter; a dropped piece is logged whole
assert b.admit_reading_piece("[Looked up: 'X' (asked by him: x)] " + GUT)
assert not b.admit_reading_piece(GUT)
import logging
got = []
h = logging.Handler(); h.emit = lambda r: got.append(r.getMessage())
b.logger.addHandler(h); b.logger.setLevel(logging.INFO)
LONG = GUT + " tail" * 200
assert not b.admit_reading_piece(LONG) and repr(LONG) in got[0]
print("J-5004 OK")
