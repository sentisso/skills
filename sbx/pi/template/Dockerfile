FROM docker.io/sbx/pi-image:latest

USER root
RUN apt-get update \
    && apt-get install -y --no-install-recommends build-essential libsecret-1-0 netcat-openbsd \
    && rm -rf /var/lib/apt/lists/*

USER agent
RUN npm i -g @ast-grep/cli \
    && npm i -g corepack@latest \
    && corepack enable --install-directory /usr/local/share/npm-global/bin
RUN curl -fsSL https://raw.githubusercontent.com/nvm-sh/nvm/v0.40.7/install.sh | bash

COPY --chmod=755 pi-start /usr/local/bin/pi-start
