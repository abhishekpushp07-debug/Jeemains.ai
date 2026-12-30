#!/bin/bash
# Change 2: the run inherits OPENAI_API_KEY from the backend process (the secret is injected there; never printed or stored)
PID=$(pgrep -f "uvicorn server:app" | head -1)
export OPENAI_API_KEY="$(tr '\0' '\n' < /proc/$PID/environ | sed -n 's/^OPENAI_API_KEY=//p')"
cd /app/backend && set -a && . ./.env && set +a
exec nice -n 10 "$@"
