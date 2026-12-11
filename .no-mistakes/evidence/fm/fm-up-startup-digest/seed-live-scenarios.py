from pathlib import Path
import json, os, subprocess
ROOT = Path.cwd()
LAB = ROOT / '.nm-startup-live/home'
EVIDENCE = Path('~/.no-mistakes/evidence/01M9HG59BRC3BTYH66VY6RE1R9')
env = os.environ.copy()
for key in list(env):
    if key.startswith(('FM_', 'TASKS_AXI_', 'HERDR_')) or key in ('GH_TOKEN', 'GITHUB_TOKEN'):
        env.pop(key)
env.update(FM_HOME=str(LAB), HOME=str(LAB/'user'), GH_CONFIG_DIR=str(LAB/'gh'), XDG_CONFIG_HOME=str(LAB/'user/.config'), TMPDIR=str(ROOT/'.nm-startup-live/tmp'), FM_SESSION_START_TIMEOUT='90', FM_STARTUP_NETWORK_TIMEOUT='20', FM_SESSION_START_QUEUED_LIMIT='3')
for d in ('user', 'gh'):
    (LAB/d).mkdir(exist_ok=True)
Path(env['TMPDIR']).mkdir(exist_ok=True)
(LAB/'config/supervision-host-off').touch()
commands=[]
def run(args, name=None, timeout=110):
    r = subprocess.run(args, env=env, cwd=ROOT, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=timeout)
    commands.append({'command':args, 'exit_code':r.returncode})
    if name:
        (EVIDENCE/name).write_text(r.stdout)
    if r.returncode:
        raise RuntimeError(f'{args} exit={r.returncode}: {r.stdout[-3000:]}')
    return r.stdout

titles={
    'flight-long': 'In flight, with "quotes" and λ and \\slash ' + 'retain recovery identity ' * 14 + 'FLIGHT-END',
    'held-long': 'Held, with "quotes" and 日本語 ' + 'retain title and hold ' * 14 + 'HELD-END',
    'blocked-long': 'Blocked, with "quotes" and café ' + 'retain dependency ' * 18 + 'BLOCKED-END',
    'ready-long': 'Ready, with "quotes" and λ and \\slash ' + 'complete title still readable ' * 14 + 'READY-END',
    'ready-short': 'A short title - use show ready-short --full to see complete text',
    'ready-extra': 'Another dispatchable task',
    'ready-overflow': 'This ready row is outside the bound',
    'done-hidden': 'Completed item must stay out of startup'
}
for task,title in titles.items():
    args=['bin/fm-tasks-axi.sh','add',task,title,'--kind','ship','--repo','startup-fixture','--body','Synthetic private body that the compact digest must omit.']
    run(args)
run(['bin/fm-tasks-axi.sh','start','flight-long'])
run(['bin/fm-tasks-axi.sh','hold','held-long','--kind','captain','--reason','Decide after reviewing - use show held-long --full to see complete text'])
run(['bin/fm-tasks-axi.sh','block','blocked-long','--by','flight-long'])
run(['bin/fm-tasks-axi.sh','done','done-hidden'])
raw=run(['bin/fm-tasks-axi.sh','list','--state','in_flight','--fields','blocked_by,hold_kind,hold_reason'],'tasks-axi-raw-flight.txt')
run(['bin/fm-tasks-axi.sh','ready'],'tasks-axi-raw-ready.txt')
(LAB/'state/flight-long.meta').write_text('project=startup-fixture\nkind=ship\ndelivery_mode=local-only\nworktree='+str(LAB/'projects/startup-fixture')+'\n')
(LAB/'state/flight-long.status').write_text('2026-12-10T00:00:00Z working: synthetic recovery event\n')
out=run(['bin/fm-session-start.sh','--source','startup'],'digest-tasks-axi.txt')
print(out)
run(['bin/fm-startup-network.sh','wait','30'],'network-result.txt',timeout=40)
for task in ('flight-long','held-long','blocked-long','ready-long','ready-short'):
    full=run(['bin/fm-tasks-axi.sh','show',task,'--full'],f'full-title-{task}.txt')
    assert titles[task] in full, f'Full title lookup lost {task}'
(EVIDENCE/'seed-titles.json').write_text(json.dumps(titles,ensure_ascii=False,indent=2))
(EVIDENCE/'live-commands.json').write_text(json.dumps(commands,indent=2))
