FROM docker.io/library/python:3.12-slim-bookworm
ENV PLAYWRIGHT_BROWSERS_PATH=/ms-playwright PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
RUN apt-get update && apt-get install -y --no-install-recommends git ca-certificates && rm -rf /var/lib/apt/lists/*
RUN git init /dex && git -C /dex fetch --depth 1 https://github.com/Steelman-Labs/dexter.git 959f53a545d23359ad28ee374ba9b7fcd1718692 && git -C /dex checkout FETCH_HEAD -- interfaces
WORKDIR /opt/ux
COPY requirements-browser.txt ./
RUN pip install --no-cache-dir -r requirements-browser.txt /dex/interfaces && python -m playwright install --with-deps --only-shell chromium && chmod -R a+rX /ms-playwright
RUN useradd -m -u 10001 tester && install -d -o tester -g tester /results /site /input
COPY scripts/*.py ./scripts/
COPY examples/demo.html ./examples/
COPY tests/test_adapters.py tests/test_lab.py ./tests/
COPY examples/compare.json examples/lab-combined.json examples/lab-demo.json examples/lab-nextdraw.json ./examples/
RUN chmod -R a+rX /opt/ux
ENV HOME=/home/tester
USER tester
RUN python scripts/adapters.py probe && UX_LAB_TESTS=1 UX_BROWSER_TESTS=1 UX_DEXTER_TESTS=1 python -m unittest discover -s tests
