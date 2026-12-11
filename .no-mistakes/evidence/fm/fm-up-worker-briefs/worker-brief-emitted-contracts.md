# Emitted worker instructions

Paths are replaced with <disposable-lab> and <code-root>. All excerpts are emitted by the real product. No worker interpretation or shared-service lifecycle is claimed.

## Capability

Installed lavish-axi: 0.1.96. Real compatibility probe exited 0. Missing-capability runs use PATH=/usr/bin:/bin:/usr/sbin:/sbin, with no fake tool.

## No-mistakes diagnostics

```text
Before you append `blocked:` about the pipeline, run `no-mistakes daemon status` and `no-mistakes axi status`.
If the daemon socket refuses connections or is missing, append `blocked [at=<epoch>]: {the daemon error}` and stop even when the local run record still says running or fixing, because that record can be stale after the daemon exits.
A run record failed with a daemon error is also a real block.
Only after ruling out socket refusal, if the run is still running or fixing, reattach and keep going.
A drive-call error, timeout, slow read, or generic unreachability is NOT a daemon error: the daemon accepts `respond` immediately and runs the round in the background, so a killed or timed-out call was only waiting for a read while the run kept working.
```

## no-mistakes safety contract

```text
# Herdr lifecycle declaration - NOT ENABLED
If the task will start, stop, delete, restart, profile, or otherwise drive Herdr lifecycle behavior, stop and report to firstmate.
Do not add Herdr lifecycle commands to this unguarded brief by hand.

7. Never administer infrastructure that every lane shares. Two things are shared:
   - The `no-mistakes` daemon - one instance serving every lane/home, so stopping, restarting, or
     updating it kills other lanes' in-flight pipeline runs; only firstmate manages the daemon.
   - The worktree pool your own worktree came from, and the repository every lane's worktree
     shares. Never create, remove, return, prune, move, or reassign a worktree or pool slot, and
     never write into a sibling slot's directory. Rule 2 does not cover this: removing a worktree
     is administration rather than an edit outside your directory, and it lands on lanes that are
     running right now. The act is the rule and commands are only examples of it - `treehouse`
     get/return/remove/prune, the equivalent operations on any other worktree provider or runtime
     backend, and `git worktree add|remove|move|prune`. A slot that looks unused is not evidence
     that it is free, and returning your own worktree is firstmate's job at cleanup, not yours.
   If you genuinely need a second checkout, another slot, or the daemon touched, append
   `blocked [at=<epoch>]: {what you need}` and stop; firstmate arranges it.
```

## direct-PR safety contract

```text
# Herdr lifecycle declaration - NOT ENABLED
If the task will start, stop, delete, restart, profile, or otherwise drive Herdr lifecycle behavior, stop and report to firstmate.
Do not add Herdr lifecycle commands to this unguarded brief by hand.

7. Never administer infrastructure that every lane shares. Two things are shared:
   - The `no-mistakes` daemon - one instance serving every lane/home, so stopping, restarting, or
     updating it kills other lanes' in-flight pipeline runs; only firstmate manages the daemon.
   - The worktree pool your own worktree came from, and the repository every lane's worktree
     shares. Never create, remove, return, prune, move, or reassign a worktree or pool slot, and
     never write into a sibling slot's directory. Rule 2 does not cover this: removing a worktree
     is administration rather than an edit outside your directory, and it lands on lanes that are
     running right now. The act is the rule and commands are only examples of it - `treehouse`
     get/return/remove/prune, the equivalent operations on any other worktree provider or runtime
     backend, and `git worktree add|remove|move|prune`. A slot that looks unused is not evidence
     that it is free, and returning your own worktree is firstmate's job at cleanup, not yours.
   If you genuinely need a second checkout, another slot, or the daemon touched, append
   `blocked [at=<epoch>]: {what you need}` and stop; firstmate arranges it.
```

## local-only safety contract

```text
# Herdr lifecycle declaration - NOT ENABLED
If the task will start, stop, delete, restart, profile, or otherwise drive Herdr lifecycle behavior, stop and report to firstmate.
Do not add Herdr lifecycle commands to this unguarded brief by hand.

7. Never administer infrastructure that every lane shares. Two things are shared:
   - The `no-mistakes` daemon - one instance serving every lane/home, so stopping, restarting, or
     updating it kills other lanes' in-flight pipeline runs; only firstmate manages the daemon.
   - The worktree pool your own worktree came from, and the repository every lane's worktree
     shares. Never create, remove, return, prune, move, or reassign a worktree or pool slot, and
     never write into a sibling slot's directory. Rule 2 does not cover this: removing a worktree
     is administration rather than an edit outside your directory, and it lands on lanes that are
     running right now. The act is the rule and commands are only examples of it - `treehouse`
     get/return/remove/prune, the equivalent operations on any other worktree provider or runtime
     backend, and `git worktree add|remove|move|prune`. A slot that looks unused is not evidence
     that it is free, and returning your own worktree is firstmate's job at cleanup, not yours.
   If you genuinely need a second checkout, another slot, or the daemon touched, append
   `blocked [at=<epoch>]: {what you need}` and stop; firstmate arranges it.
```

## Compatible scout: emitted pointer and exact target

```text
If your deliverable is a visual artifact the captain will review and iterate on, read and follow `<disposable-lab>/head/data/scout-board/lavish-board.dh4G3B`.
```

The target resolves within the same task directory. Its full contents:

```text
Arm your board with bin/fm-procevent-lavish.sh arm <artifact.html> --for <task-id>; never run lavish-axi poll yourself.
Re-arm with the reply after each nonterminal round to acknowledge it, route the board feedback through your steering inbox, write needs-decision [key=board-review] with the live board URL when the captain owes a decision, and stop at session_ended or an empty End without re-arming - acknowledge that final round with bin/fm-procevent.sh handled <source-id> <sequence> to conclude and retire your board.
```

## Missing-capability scout

```text
Lavish is unavailable (lavish-axi is missing or below its supported version floor), so deliver your findings as a text report without Lavish, even for a visual deliverable. If unexpected visual work needs a human decision, follow rule 6.
```

## Explicit Herdr declaration

```text
# Herdr isolation - HARD SAFETY CONTRACT
This brief was explicitly scaffolded with `--herdr-lab` because the task will drive Herdr lifecycle behavior.
On Herdr 0.7.3 the API socket is not relocatable by `HERDR_CONFIG_PATH`, `XDG_CONFIG_HOME`, or `HOME`.
A named non-`default` session plus an explicit `--session <name>` Herdr option on every call is the only viable local isolation.

For tmux-based lab primaries, `bin/fm-lab-home.sh` owns the short private socket directory; do not place `TMUX_TMPDIR` under the lab home or worktree.
Use `LAB_HOME_HELPER='<code-root>/bin/fm-lab-home.sh'`, then `LAB_TMUX_DIR=$("$LAB_HOME_HELPER" tmux-dir "$FM_HOME")` and launch tmux with `TMUX_TMPDIR="$LAB_TMUX_DIR"`.
Your single EXIT cleanup trap must kill only that server, by its explicit socket (`tmux -S "$LAB_TMUX_DIR/tmux-$(id -u)/<socket-name>" kill-server`) and only while that socket exists, never through `TMUX_TMPDIR` alone, which silently falls back to the default tmux server once the directory is gone; it must also call `"$LAB_HOME_HELPER" teardown "$FM_HOME"` and the Herdr teardown below; do not install a second trap that replaces either cleanup.

1. Set `HERDR_LAB_HELPER='<code-root>/bin/fm-herdr-lab.sh'` and generate the session name with `HERDR_LAB_SESSION=$("$HERDR_LAB_HELPER" name herdr-scout)`.
   Install the combined EXIT cleanup before provisioning, then provision only with `"$HERDR_LAB_HELPER" provision "$HERDR_LAB_SESSION"`.
2. Run every task-specific non-lifecycle Herdr command through `"$HERDR_LAB_HELPER" run "$HERDR_LAB_SESSION" <arguments...>`.
   The helper supplies the required `--session "$HERDR_LAB_SESSION"` as a Herdr option, before any `--` delimiter; `HERDR_SESSION` alone is never accepted as isolation.
3. Teardown only through `"$HERDR_LAB_HELPER" teardown "$HERDR_LAB_SESSION"`.
   It re-checks refuse-default immediately before stop and again immediately before delete, and fails closed on ambiguity.
4. If an experiment requires a deliberate mid-run session stop, use only `"$HERDR_LAB_HELPER" stop "$HERDR_LAB_SESSION"`; it performs the same immediate refuse-default check.
5. Forbidden commands: direct `herdr server stop`, every other server-global operation such as `herdr server live-handoff` or reload/update operations, direct `herdr session stop`, direct `herdr session delete`, and any Herdr call scoped only by ambient or inline `HERDR_SESSION`.
6. See the `bin/fm-herdr-lab.sh` header for the fleet-state tripwire and `FM_HERDR_LAB_FLEET_SESSION` rule.
   A missing, stopped, or changed fleet session is a hard tripwire failure, never a cleanup warning to ignore.

Never bypass the helper, even for a read-only lifecycle probe or cleanup after failure.
```

## Promoted no-mistakes worker: emitted diagnostics

```text
Before you append `blocked:` about the pipeline, run `no-mistakes daemon status` and `no-mistakes axi status`.
If the daemon socket refuses connections or is missing, append `blocked [at=<epoch>]: {the daemon error}` and stop even when the local run record still says running or fixing, because that record can be stale after the daemon exits.
A run record failed with a daemon error is also a real block.
Only after ruling out socket refusal, if the run is still running or fixing, reattach and keep going.
A drive-call error, timeout, slow read, or generic unreachability is NOT a daemon error: the daemon accepts `respond` immediately and runs the round in the background, so a killed or timed-out call was only waiting for a read while the run kept working.
```
