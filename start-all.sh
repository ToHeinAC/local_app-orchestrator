#!/bin/bash
# Start the orchestrator and every app it lists, detached (setsid + nohup), so
# they survive closing the terminal. Idempotent: an app whose port is already
# listening is left alone. No Cloudflare tunnels — the nginx proxy on
# ai.brenk.com provides the permanent URLs (docs/reverse-proxy.md).
#
# This is an operator script run from a terminal. The orchestrator *app* still
# never starts or stops anything (AGENTS.md §5.4).
#
# Usage: ./start-all.sh        Stop an app: ./tunnel.sh stop in its own directory.

ROOT="$(cd "$(dirname "$0")/.." && pwd)"   # sibling app directories live here
WAIT=60                                    # seconds to wait for each app

# dir | port | baseUrlPath | log | command
APPS=(
  "local_app-orchestrator|8550||/tmp/orchestrator-app.log|uv run streamlit run src/app.py --server.port 8550 --server.headless true"
  "KB_BS_local-hybrid-researcher|8511|brain|/tmp/hybrid-researcher-app.log|uv run streamlit run src/ui/app.py --server.port 8511 --server.headless true"
  "KB_BS_local-wiki-he|8520|wiwi|/tmp/wiki-app.log|uv run python scripts/run_app.py --port 8520"
  "local_summarizer|8530|smrz|/tmp/summarizer-app.log|uv run streamlit run src/app.py --server.port 8530 --server.headless true"
  "local_translator|8560|trns|/tmp/translator-app.log|uv run streamlit run src/app/ui.py --server.port 8560 --server.headless true"
  # env sets the GPU: nohup runs the word-split command, so a bare VAR=1 prefix would not work.
  "local_tablehandler|8570|tbl|/tmp/tablehandler-app.log|env CUDA_VISIBLE_DEVICES=1 uv run streamlit run src/app/ui.py --server.port 8570 --server.headless true"
)

listening() { ss -ltn | grep -q ":$1 "; }

start_app() {
  local dir=$1 port=$2 log=$3 cmd=$4
  if listening "$port"; then
    echo "  $dir (:$port) läuft bereits"
    return
  fi
  if [ ! -d "$ROOT/$dir" ]; then
    echo "  $dir: Verzeichnis $ROOT/$dir fehlt" >&2
    return
  fi
  echo "  $dir (:$port) wird gestartet, Log: $log"
  # shellcheck disable=SC2086  # $cmd is meant to word-split
  (cd "$ROOT/$dir" && setsid nohup $cmd < /dev/null > "$log" 2>&1 &)
}

check_app() {
  local dir=$1 port=$2 base=$3 log=$4
  # The app's own page, not /_stcore/health: the wiki may run on NiceGUI.
  local url="http://localhost:$port/${base:+$base/}"
  for _ in $(seq "$WAIT"); do
    # -m 2: a foreign process holding the port may accept but never answer; don't hang on it.
    if curl -sf -m 2 -o /dev/null "$url"; then
      echo "  OK      $dir (:$port)"
      return 0
    fi
    sleep 1
  done
  echo "  FEHLER  $dir (:$port) antwortet nicht — siehe $log" >&2
  return 1
}

echo "Starte Apps:"
for entry in "${APPS[@]}"; do
  IFS='|' read -r dir port _ log cmd <<< "$entry"
  start_app "$dir" "$port" "$log" "$cmd"
done

echo "Prüfe Erreichbarkeit (bis zu ${WAIT} Versuche je App):"
failed=0
for entry in "${APPS[@]}"; do
  IFS='|' read -r dir port base log _ <<< "$entry"
  check_app "$dir" "$port" "$base" "$log" || failed=1
done
exit "$failed"
