FROM docker.io/library/python:3.13-slim-bookworm
RUN apt-get update && apt-get install -y --no-install-recommends git ca-certificates build-essential libgl1 libglib2.0-0 && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir uv
RUN git init /dex && git -C /dex fetch --depth 1 https://github.com/Steelman-Labs/dexter.git 959f53a545d23359ad28ee374ba9b7fcd1718692 && git -C /dex checkout FETCH_HEAD -- interfaces server
WORKDIR /dex/server
RUN uv sync --locked --no-dev --python 3.13 && uv cache clean
ENV HF_HOME=/models HF_HUB_DISABLE_TELEMETRY=1 PYTHONUNBUFFERED=1
CMD ["/dex/server/.venv/bin/dexter-server","serve","--host","127.0.0.1","--port","8765","--device","cuda:0"]
