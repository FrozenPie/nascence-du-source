"""Own phi4 lab hub (ollama shape) on :11447: scripts/nascence_cpu_server.py with the data/logs window declaration off."""
import sys
sys.path.insert(0, "C:/Nascence/scripts")
import nascence_cpu_server as srv
srv._declare_ctx = lambda *a, **k: False
sys.argv = [sys.argv[0], "--model", "C:/Users/USER/.ollama/models/blobs/sha256-fd7b6731c33c57f61767612f56517460ec2d1e2e5a3f0163e0eb3d8d8cb5df20",
            "--alias", "phi4", "--port", "11447", "--threads", "14", "--ctx", "16384"]
srv.main()
