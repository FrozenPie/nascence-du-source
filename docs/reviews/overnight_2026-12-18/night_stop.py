"""Overnight stop rule: the stop file, or no new unit from 07:30 on 12-19. Call should_stop() before each unit."""
import datetime as _d, os as _o

def should_stop() -> bool:
    return _o.path.exists("C:/Nascence/data/night/STOP") or _d.datetime.now() >= _d.datetime(2026, 12, 19, 7, 30)
