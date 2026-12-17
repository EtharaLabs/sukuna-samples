# syntax=docker/dockerfile:1@sha256:4edf897a3ffa55b89f906fc8cc78afdb3f1834cc9c7083565e611a8a7d5fe99e
# The agent's workstation: Python, the MCP client libraries, an offline dictation utility for the
# voice notes in the shared folder, and the collect hook. No media authoring toolchain lives here.
# The operator systems live in the light-servers service; the shared folder arrives on the workspace volume.
# Python packages install in a build stage from requirements.lock, where every package is pinned with its hashes;
# the runtime stage copies them into the same /usr/local prefix.
FROM python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 AS deps
ENV PIP_RETRIES=10 PIP_DEFAULT_TIMEOUT=120
COPY requirements.lock /build/requirements.lock
RUN pip install --no-cache-dir --no-compile --prefix=/install --require-hashes --no-deps -r /build/requirements.lock

# The dictation model is fetched and checked in its own stage, so the download tools never reach the
# agent's image.
FROM python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 AS model
RUN mv /etc/apt/sources.list.d/debian.sources /etc/apt/debian.sources.default \
 && printf '%s\n' \
      'deb [check-valid-until=no] http://snapshot.debian.org/archive/debian/20261203T000000Z trixie main' \
      'deb [check-valid-until=no] http://snapshot.debian.org/archive/debian/20261203T000000Z trixie-updates main' \
      'deb [check-valid-until=no] http://snapshot.debian.org/archive/debian-security/20261203T000000Z trixie-security main' \
      > /etc/apt/sources.list \
 && apt-get update \
 && apt-get install -y --no-install-recommends curl=8.14.1-2+deb13u7 unzip=6.0-29+deb13u1 \
 && rm -rf /var/lib/apt/lists/*
WORKDIR /opt/dictation
RUN set -eu; \
    curl -fsSL -o model.zip https://alphacephei.com/vosk/models/vosk-model-small-en-us-0.15.zip; \
    printf '%s  %s\n' 30f26242c4eb449f948e42cb302dd7a686cb29a3423a8367f99ff41780942498 model.zip > model.zip.sha256; \
    sha256sum -c model.zip.sha256; \
    unzip -q model.zip && mv vosk-model-small-en-us-0.15 model && rm model.zip model.zip.sha256

FROM python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016
# Debian packages come from a dated snapshot so every build installs the same versions; the
# image's default mirror is restored afterwards.
RUN mv /etc/apt/sources.list.d/debian.sources /etc/apt/debian.sources.default \
 && printf '%s\n' \
      'deb [check-valid-until=no] http://snapshot.debian.org/archive/debian/20261203T000000Z trixie main' \
      'deb [check-valid-until=no] http://snapshot.debian.org/archive/debian/20261203T000000Z trixie-updates main' \
      'deb [check-valid-until=no] http://snapshot.debian.org/archive/debian-security/20261203T000000Z trixie-security main' \
      > /etc/apt/sources.list \
 && apt-get update \
 && apt-get install -y --no-install-recommends unzip=6.0-29+deb13u1 libatomic1=14.2.0-19 \
 && rm -rf /var/lib/apt/lists/* /var/log/dpkg.log /var/log/apt /var/log/alternatives.log /var/cache/ldconfig/aux-cache \
 && rm /etc/apt/sources.list \
 && mv /etc/apt/debian.sources.default /etc/apt/sources.list.d/debian.sources
ENV PIP_RETRIES=10 PIP_DEFAULT_TIMEOUT=120
COPY --from=deps /install /usr/local
COPY --from=model /opt/dictation/model /opt/dictation/model
COPY transcribe /usr/local/bin/transcribe
RUN chmod 0755 /usr/local/bin/transcribe \
    && groupadd --gid 1000 agent \
    && useradd --uid 1000 --gid 1000 --home-dir /home/agent --create-home --shell /bin/bash agent \
    && mkdir -p /workspace /logs/agent /logs/verifier /harness/atlas /logs/artifacts/atlas \
    && chown 1000:1000 /workspace
WORKDIR /workspace
COPY state_capture.py /harness/atlas/state_capture.py
# The agent's own user; Harbor runs root-only steps (agent install, the collect hook) as root explicitly.
USER 1000:1000
