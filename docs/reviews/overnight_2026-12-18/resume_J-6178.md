# J-6178 resume
Start own hub: `python docs/lab/J-6082_data/hub_probe.py --model ~/.ollama/models/blobs/sha256-3717a52b... --alias falcon3:7b --port 11461 --threads 14 --ctx 8192`
Then: `LAB_SESSION=NIGHT-LABS python docs/lab/J-6082_data/replay.py cancel --url http://127.0.0.1:11461 --tag j6178-` (skips keys already in results.jsonl). Stop the hub by its pid after.
Code already on master (4b5849d3). Left: the run, finding, close.
