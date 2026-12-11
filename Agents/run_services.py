"""Launch all 5 MediBook Flask microservices together."""
import os
import signal
import subprocess
import sys
import threading
import time

SERVICES = [
    ("appointment", 5001),
    ("doctor", 5002),
    ("billing", 5003),
    ("patient", 5004),
    ("notification", 5005),
]


def _stream_output(name, pipe):
    for line in iter(pipe.readline, ""):
        print(f"[{name}] {line}", end="", flush=True)
    pipe.close()


def main():
    env = os.environ.copy()
    env.setdefault("FLASK_DEBUG", "0")
    env["PYTHONUNBUFFERED"] = "1"

    processes = []
    for name, port in SERVICES:
        proc = subprocess.Popen(
            [sys.executable, "-m", f"services.{name}.main"],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            env=env,
        )
        processes.append((name, port, proc))
        threading.Thread(
            target=_stream_output, args=(name, proc.stdout), daemon=True
        ).start()
        print(f"Started {name} service on http://localhost:{port} (pid={proc.pid})", flush=True)

    def _shutdown(*_):
        for _, _, proc in processes:
            if proc.poll() is None:
                proc.terminate()
        sys.exit(0)

    signal.signal(signal.SIGINT, _shutdown)
    signal.signal(signal.SIGTERM, _shutdown)

    try:
        while True:
            for name, _, proc in processes:
                code = proc.poll()
                if code is not None:
                    print(f"[{name}] exited unexpectedly with code {code}", flush=True)
                    _shutdown()
            time.sleep(1)
    except KeyboardInterrupt:
        _shutdown()


if __name__ == "__main__":
    main()
