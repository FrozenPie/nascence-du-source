"""Own gemma4:12b lab hub (ollama shape) on :11449, CPU, for NIGHT-LB labs (J-5099, J-5130, J-5103)."""
import sys
sys.path.insert(0, "C:/Nascence/scripts")
import nascence_cpu_server as srv
srv._declare_ctx = lambda *a, **k: False
sys.argv = [sys.argv[0], "--model", "C:/Users/USER/.ollama/models/blobs/sha256-1278394b693672ac2799eadc9a83fd98259a6a88a40acfb1dcaa6c6fc895a606",
            "--alias", "gemma4:12b", "--port", sys.argv[1] if len(sys.argv) > 1 else "11449", "--threads", "14", "--ctx", "8192"]
srv.main()
