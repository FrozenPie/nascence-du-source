"""Du's own copy of BossyBoots (core/errand_hand.py).

    python scripts/bossyboots_du.py pair ADDRESS CODE   one time: on your BossyBoots, sync, "receive"; give its address and code
    python scripts/bossyboots_du.py open                open Du's copy in the browser (review and sync his changes)
    python scripts/bossyboots_du.py status
"""
import json
import sys
import webbrowser
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from core import errand_hand as hand  # noqa: E402


def main(argv: list[str]) -> int:
    if not argv or argv[0] not in ("pair", "open", "status") or (argv[0] == "pair" and len(argv) != 3):
        print(__doc__)
        return 2
    try:
        hand.start_du_app()
        if argv[0] == "pair":
            url = hand.du_url() + "/api/device-sync"
            hand._call("POST", url + "/pair", json={"address": argv[1], "code": argv[2]})
            try:   # start from your data, so sync works from here
                hand._call("POST", url + "/copy", timeout=300)
            except hand.HandError:
                # An older BossyBoots has no copy step, and syncing without it would disturb the tablet's sync.
                hand._call("POST", url + "/forget")
                print("Your BossyBoots needs updating first. Du's pairing was undone; also remove 'Du' from its device list.")
                return 1
            print("Paired. Du's copy now matches yours.")
        elif argv[0] == "open":
            webbrowser.open(hand.du_url())
        else:
            state = hand._call("GET", hand.du_url() + "/api/device-sync")
            print(json.dumps({k: state.get(k) for k in ("peer", "last_sync")}, indent=2))
    except hand.HandError as exc:
        print(exc)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
