FROM docker/sandbox-templates:claude-code-docker

# Startup-command executors and login shells read PATH from /etc/environment;
# the image installs claude to /home/agent/.local/bin, which is not on it.
USER root
RUN sed -i 's|PATH="|PATH="/home/agent/.local/bin:|' /etc/environment

USER agent

# nvm — must run as agent so it lands in /home/agent/.nvm. The installer
# appends its source lines to ~/.bashrc; nvm is a shell function, so it is
# only available in shells that read that file (not the startup-command
# executor, which doesn't run a shell).
ENV NVM_DIR=/home/agent/.nvm
RUN curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.40.5/install.sh | bash
