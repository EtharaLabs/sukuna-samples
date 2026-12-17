# syntax=docker/dockerfile:1@sha256:4edf897a3ffa55b89f906fc8cc78afdb3f1834cc9c7083565e611a8a7d5fe99e
# The agent's workstation: Python, a PDF reader library and the collect hook.
# The plant systems live in the light-servers service; the shared folder arrives on the workspace volume.
# Python packages install in a build stage from requirements.lock, where every package is pinned with its hashes;
# the runtime stage copies them into the same /usr/local prefix.
FROM python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 AS deps
ENV PIP_RETRIES=10 PIP_DEFAULT_TIMEOUT=120
COPY requirements.lock /build/requirements.lock
RUN pip install --no-cache-dir --no-compile --prefix=/install --require-hashes --no-deps -r /build/requirements.lock

FROM python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016
ENV PIP_RETRIES=10 PIP_DEFAULT_TIMEOUT=120
COPY --from=deps /install /usr/local
RUN groupadd --gid 1000 agent \
    && useradd --uid 1000 --gid 1000 --home-dir /home/agent --create-home --shell /bin/bash agent \
    && mkdir -p /workspace /logs/agent /logs/verifier /harness/atlas /logs/artifacts/atlas \
    && chown 1000:1000 /workspace
WORKDIR /workspace
COPY state_capture.py /harness/atlas/state_capture.py
# The agent's own user; Harbor runs root-only steps (agent install, the collect hook) as root explicitly.
USER 1000:1000
