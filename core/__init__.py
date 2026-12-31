# J-6471: a test process (entry script _test_*.py / test_*.py, or pytest) may not write Du's live data/.
# For Du's own boot this is one string compare. Off switch: NASCENCE_TEST_FENCE=0. See core/test_fence.py.
try:
    from core import test_fence as _test_fence
    _test_fence.install()
except Exception:      # the fence must never stop core from importing
    pass
