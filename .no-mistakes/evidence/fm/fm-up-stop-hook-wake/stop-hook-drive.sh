#!/usr/bin/env bash
# Drive the real bin/fm-claude-stop-autoarm.sh in disposable FM_HOMEs.
set -u
ROOT=$1; LAB=$2
mkdir -p "$LAB/fakebin"; ln -sf /bin/bash "$LAB/fakebin/claude"; FAKE_CLAUDE="$LAB/fakebin/claude"
export GIT_AUTHOR_NAME=lab GIT_AUTHOR_EMAIL=lab@example.invalid GIT_COMMITTER_NAME=lab GIT_COMMITTER_EMAIL=lab@example.invalid
mkhome() {
  local d=$1; mkdir -p "$d/state" "$d/config" "$d/bin"
  git init -q "$d"; git -C "$d" commit -q --allow-empty -m init; : > "$d/AGENTS.md"
  for f in fm-claude-stop-autoarm.sh fm-primary-scope-lib.sh fm-supervision-lib.sh fm-wake-lib.sh fm-path-lib.sh fm-session-lock-lib.sh fm-omp-process-lib.sh fm-agy-process-lib.sh fm-cursor-lib.sh fm-hook-host-lib.sh fm-lock.sh fm-lease-lib.sh fm-afk-contract.sh fm-classify-lib.sh fm-timeout-lib.sh fm-supervision-engine-lib.sh; do cp "$ROOT/bin/$f" "$d/bin/$f"; done
  chmod +x "$d/bin/"*.sh
  : > "$d/state/task.meta"
}
run_hook() {
  local d=$1 rc=0
  printf '%s\n' '{"session_id":"lab-session","stop_hook_active":false}' \
    | env -u FM_ROOT_OVERRIDE -u FM_STATE_OVERRIDE FM_HOME="$d" "$FAKE_CLAUDE" -c 'printf "%s\n" "$$" > "$FM_HOME/state/.lock"; "$FM_HOME/bin/fm-claude-stop-autoarm.sh"' \
      >"$d/hook.stdout" 2>"$d/hook.stderr" || rc=$?
  echo "$rc"
}
show() { local name=$1 d=$2 rc=$3; printf '=== %s ===\nexit=%s (2 = Claude asyncRewake wakes the model)\n--- hook stderr (delivered to Claude as Stop hook feedback) ---\n' "$name" "$rc"; cat "$d/hook.stderr"; printf -- '--- end ---\n\n'; }

# 1. Ordinary wake, plain arm (supervision host opted out).
H=$LAB/ordinary; mkhome "$H"; : > "$H/config/supervision-host-off"
cat > "$H/bin/fm-watch-arm.sh" <<'SH'
#!/usr/bin/env bash
if [ -n "${FM_WATCH_PREDECESSOR_ARM_PID:-}" ]; then printf 'watcher: started pid=%s (beacon fresh)\n' "$$"; exit 0; fi
echo "$$" >> "$FM_HOME/state/arm-ran"
printf 'pending:downtime:lab-generation\n' > "$FM_HOME/state/.watcher-down"
touch "$FM_HOME/state/.last-watcher-beat"
printf 'watcher: started pid=%s (beacon fresh)\n' "$$"
printf 'stale: lab-window actionable\n'
exit 0
SH
chmod +x "$H/bin/fm-watch-arm.sh"
rc=$(run_hook "$H"); show "ordinary wake (plain arm)" "$H" "$rc"

# 2. Handling successor fails to confirm a watcher.
H=$LAB/successor-fail; mkhome "$H"; : > "$H/config/supervision-host-off"; : > "$H/state/successor-fail"
cat > "$H/bin/fm-watch-arm.sh" <<'SH'
#!/usr/bin/env bash
if [ -n "${FM_WATCH_PREDECESSOR_ARM_PID:-}" ]; then
  echo "$$" >> "$FM_HOME/state/successor-ran"
  printf 'watcher: FAILED - no live watcher with a fresh beacon\n'; exit 1
fi
echo "$$" >> "$FM_HOME/state/arm-ran"
printf 'watcher: attached pid=%s (beacon 2s)\n' "$$"
printf 'pending:downtime:lab-generation\n' > "$FM_HOME/state/.watcher-down"
printf 'signal: task.status done: lab peer cycle ended\n'
exit 0
SH
chmod +x "$H/bin/fm-watch-arm.sh"
rc=$(run_hook "$H"); show "ordinary wake whose handling successor failed" "$H" "$rc"

# 3. Supervision host hands a wake back under the away-posture record.
H=$LAB/away; mkhome "$H"; : > "$H/state/.afk-contract"
cat > "$H/bin/fm-supervision-host.sh" <<'SH'
#!/usr/bin/env bash
echo "$$" >> "$FM_HOME/state/host-ran"
printf 'pending:downtime:lab-generation\n' > "$FM_HOME/state/.watcher-down"
touch "$FM_HOME/state/.last-watcher-beat"
printf 'signal: lab.status\n'
printf 'supervision-host: the away session could not take this wake: lab; this wake is yours\n'
exit 0
SH
chmod +x "$H/bin/fm-supervision-host.sh"
rc=$(run_hook "$H"); show "host hand-back under the away-posture record" "$H" "$rc"
