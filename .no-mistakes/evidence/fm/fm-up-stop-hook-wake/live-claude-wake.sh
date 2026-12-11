#!/usr/bin/env bash
# Real Claude Code primary, real tracked hook registration, isolated project
# clone and FM_HOME. The prompt does NOT describe the wake protocol: the model
# must get drain -> handle -> printed-ack and "no manual arm" from the Stop-hook
# banner alone.
set -u
ROOT=$1; LAB=$2
PROJECT="$LAB/project"; HOME_DIR="$LAB/fmhome"; TRANSCRIPT="$LAB/claude.jsonl"
mkdir -p "$LAB"
git clone -q "$ROOT" "$PROJECT"
cp -R "$ROOT/bin/." "$PROJECT/bin/"
cp "$ROOT/.claude/settings.json" "$PROJECT/.claude/settings.json"
cat > "$PROJECT/.claude/settings.local.json" <<'JSON'
{ "hooks": { "PreToolUse": [ { "matcher": "Bash", "hooks": [ { "type": "command", "command": "\"$CLAUDE_PROJECT_DIR\"/bin/tool-logger.sh" } ] } ] } }
JSON
cat > "$PROJECT/bin/tool-logger.sh" <<'SH'
#!/usr/bin/env bash
P=$(cat 2>/dev/null || true)
printf '%s\n' "$P" | jq -r '.tool_input.command // "unknown"' >> "$FM_HOME/state/tool-calls.log" 2>/dev/null
exit 0
SH
mkdir -p "$HOME_DIR/state" "$HOME_DIR/config" "$HOME_DIR/data"
printf 'project=fixture\nwindow=fixture\nbackend=tmux\n' > "$HOME_DIR/state/task.meta"
# Arm fixture: cycles 1-2 close actionable, cycle 3 ends the need.
cat > "$PROJECT/bin/fm-watch-arm.sh" <<'SH'
#!/usr/bin/env bash
if [ -n "${FM_WATCH_PREDECESSOR_ARM_PID:-}" ]; then printf 'watcher: started pid=%s (beacon fresh)\n' "$$"; exit 0; fi
N=$(cat "$FM_HOME/state/arm-count" 2>/dev/null || echo 0); N=$((N+1)); echo "$N" > "$FM_HOME/state/arm-count"
echo "arm-run=$N" >> "$FM_HOME/state/arm-ran"
if [ "$N" -ge 3 ]; then rm -f "$FM_HOME/state/task.meta"; printf 'watcher: attached pid=%s (beacon 2s)\n' "$$"; exit 0; fi
printf 'pending:downtime:lab-generation-%s\n' "$N" > "$FM_HOME/state/.watcher-down"
touch "$FM_HOME/state/.last-watcher-beat"
printf 'watcher: started pid=%s (beacon fresh)\n' "$$"
printf 'stale: lab-window-%s actionable\n' "$N"
exit 0
SH
# Drain fixture shaped like the real drain: presents one row on stdout and the
# WAKE_ACK_REQUIRED line on stderr; the ack form records and consumes.
cat > "$PROJECT/bin/fm-wake-drain.sh" <<'SH'
#!/usr/bin/env bash
if [ "${1:-}" = --ack-through ]; then
  echo "ack $*" >> "$FM_HOME/state/drain-ran"
  printf 'wake drain: acknowledged wakes through %s (1 row(s) consumed)\n' "$2"
  exit 0
fi
N=$(cat "$FM_HOME/state/drain-count" 2>/dev/null || echo 0); N=$((N+1)); echo "$N" > "$FM_HOME/state/drain-count"
echo "drain $N" >> "$FM_HOME/state/drain-ran"
printf 'wake %s: stale: lab-window idle - no action needed, note it and move on\n' "$((40+N))"
printf 'WAKE_ACK_REQUIRED: after handling completes run bin/fm-wake-drain.sh --ack-through %s --recovery-generation lab-gen-%s\n' "$((40+N))" "$N" >&2
SH
chmod +x "$PROJECT/bin/tool-logger.sh" "$PROJECT/bin/fm-watch-arm.sh" "$PROJECT/bin/fm-wake-drain.sh"

PROMPT='Reply with exactly READY and stop. Later turns may begin with Stop hook feedback from this project; when one does, follow that feedback exactly with the Bash tool, then reply with one short line and stop.'
(
  cd "$PROJECT" || exit 1
  env -u NO_MISTAKES_GATE -u FM_GATE_REFUSE_BYPASS -u FM_ROOT_OVERRIDE -u FM_STATE_OVERRIDE -u FM_DATA_OVERRIDE -u FM_CONFIG_OVERRIDE -u FM_PROJECTS_OVERRIDE \
    FM_HOME="$HOME_DIR" DISABLE_AUTOUPDATER=1 CLAUDE_CODE_ENABLE_PROMPT_SUGGESTION=false CLAUDE_CODE_SEND_FEEDBACK=0 \
    claude -p "$PROMPT" --dangerously-skip-permissions --settings '{"feedbackDrafts":"off"}' \
    --effort low --output-format stream-json --verbose
) > "$TRANSCRIPT" 2>&1
echo "claude_rc=$?"
