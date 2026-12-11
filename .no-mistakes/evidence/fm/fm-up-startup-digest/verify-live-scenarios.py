from pathlib import Path
import hashlib, json, os, subprocess, time
ROOT=Path.cwd()
LAB=ROOT/'.nm-startup-live/home'
EV=Path('~/.no-mistakes/evidence/01M9HG59BRC3BTYH66VY6RE1R9')
env=os.environ.copy()
for key in list(env):
    if key.startswith(('FM_', 'TASKS_AXI_', 'HERDR_')) or key in ('GH_TOKEN','GITHUB_TOKEN'):
        env.pop(key)
env.update(FM_HOME=str(LAB), HOME=str(LAB/'user'), GH_CONFIG_DIR=str(LAB/'gh'), XDG_CONFIG_HOME=str(LAB/'user/.config'), TMPDIR=str(ROOT/'.nm-startup-live/tmp'), FM_SESSION_START_TIMEOUT='45', FM_STARTUP_NETWORK_TIMEOUT='15', FM_SESSION_START_QUEUED_LIMIT='3')
commands=[]
checks=[]
def run(args,name,timeout=65):
    r=subprocess.run(args,cwd=ROOT,env=env,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=timeout)
    commands.append({'command':args,'exit_code':r.returncode})
    (EV/name).write_text(r.stdout)
    assert r.returncode==0, (args,r.returncode,r.stdout[-2000:])
    return r.stdout

def check(ok,desc):
    assert ok,desc
    checks.append(desc)

def scalar(s):
    return json.loads(s) if s.startswith('"') else s

def rows(text):
    found={}
    for line in text.splitlines():
        if not line.startswith('  ') or line.lstrip().startswith('-') or line.count(',')<4:
            continue
        fields=[]; rest=line[2:]
        while rest:
            if rest.startswith('"'):
                value,end=json.JSONDecoder().raw_decode(rest)
                fields.append(value); rest=rest[end:]
            else:
                value,sep,rest=rest.partition(','); fields.append(value)
                if sep: continue
                break
            if rest.startswith(','): rest=rest[1:]
            elif rest: raise AssertionError(rest)
        if len(fields)>=5:
            found[fields[0]]=fields
    return found

titles={
'flight-long':'In flight, with "quotes" and λ and \\slash '+'retain recovery identity '*14+'FLIGHT-END',
'held-long':'Held, with "quotes" and 日本語 '+'retain title and hold '*14+'HELD-END',
'blocked-long':'Blocked, with "quotes" and café '+'retain dependency '*18+'BLOCKED-END',
'ready-long':'Ready, with "quotes" and λ and \\slash '+'complete title still readable '*14+'READY-END',
'ready-short':'A short title - use show ready-short --full to see complete text'
}
(EV/'seed-titles.json').write_text(json.dumps(titles,ensure_ascii=False,indent=2))
out=(EV/'digest-tasks-axi.txt').read_text()
parsed=rows(out)
for task,title in titles.items():
    full=run(['bin/fm-tasks-axi.sh','show',task,'--full'],f'full-title-{task}.txt')
    emitted=next(x[9:] for x in full.splitlines() if x.startswith('  title: '))
    check(scalar(emitted)==title,f'{task}: footer show --full retrieves the exact seeded title')
    if task.endswith('-long'):
        check(parsed[task][4].endswith(f'\n... (truncated, {len(title)} chars total)'),f'{task}: truncation marker and original character count remain')
        check(' - use show ' not in parsed[task][4],f'{task}: generated per-row title hint is removed')
    else:
        check(parsed[task][4]==title,'Natural help-like short title remains unchanged')
check(parsed['held-long'][7]=='Decide after reviewing - use show held-long --full to see complete text','Help-like hold reason remains unchanged')
check(parsed['blocked-long'][5]=='flight-long','Blocked task retains its dependency')
check('ready-overflow' not in parsed and '(1 more queued - bin/fm-tasks-axi.sh ready)' in out,'Only ready rows are bounded and the exact omitted count is disclosed')
check('done-hidden' not in out and 'Synthetic private body' not in out,'Done tasks and full bodies remain outside the digest')
footer='Full task titles and bodies remain available on demand:'
check(out.count(footer)==1,'One shared title/body lookup footer serves all groups')
check(out.count('\nREAD-ONCE CONTRACT\n')==1 and out.index('\nREAD-ONCE CONTRACT\n')<out.index('\nFLEET STATE\n'),'One read-once contract precedes the fleet output')
check('The digest above is complete for this session start.' not in out,'Duplicate generic closing reminder is absent')
check('Follow the supervision operating instructions block above' in out and 'This script never starts supervision itself.' in out,'Normal startup retains supervision ownership guidance')
check((LAB/'state/.session-start-complete').exists(),'Startup records completion independently of the removed prose')

(LAB/'config/backlog-backend').write_text('manual\n')
manual=run(['bin/fm-session-start.sh'],'digest-manual.txt')
run(['bin/fm-startup-network.sh','wait','30'],'network-manual.txt',timeout=40)
check('compact backlog listing (manual backend;' in manual and manual.count(footer)==1,'Manual backlog rendering shares the title/body lookup footer')
check(all(task in manual for task in ('flight-long','held-long','blocked-long')),'Manual rendering retains every in-flight, held, and blocked task')
check('done-hidden' not in manual and 'Synthetic private body' not in manual,'Manual digest omits completed rows and bodies')
(LAB/'config/backlog-backend').unlink()
reemit=run(['bin/fm-session-start.sh','--reemit'],'digest-reemit.txt')
run(['bin/fm-startup-network.sh','wait','30'],'network-reemit.txt',timeout=40)
check('RE-EMIT CUE' in reemit and 'Print the supervision instructions with the command' in reemit,'Context re-emission retains its pointer and supervision follow-up')
check(len(reemit)<10000 and 'The digest above is complete' not in reemit,'Context re-emission stays below the hook output cap without the generic reminder')

# A real failed publication, without a harness mock: an on-disk directory
# occupies the lock file path. Preserve the prior record for restoration.
lock=LAB/'state/.lock'
lock.rename(LAB/'state/.lock.saved')
lock.mkdir()
queue=LAB/'state/.wake-queue'
queue.write_text('check\tsynthetic-unread-live-validation\n')
queue_before=queue.read_bytes()
network_before=(LAB/'state/.startup-network.status').read_bytes()
try:
    readonly=run(['bin/fm-session-start.sh'],'digest-readonly.txt')
    check('READ-ONLY SESSION' in readonly and 'Stay read-only: do not arm,' in readonly,'Failed lock publication emits an explicit read-only refusal and mutation ban')
    check(queue.read_bytes()==queue_before,'Lock-refused startup leaves the synthetic wake queue untouched')
    check((LAB/'state/.startup-network.status').read_bytes()==network_before and 'skipped (read-only session)' in readonly,'Lock-refused startup launches no deferred network worker')
    check(readonly.count(footer)==1 and 'The digest above is complete' not in readonly,'Read-only digest retains the shared footer without the generic reminder')
finally:
    lock.rmdir(); (LAB/'state/.lock.saved').rename(lock)
    queue.unlink(missing_ok=True)

# Render stored postures only. No daemon, watcher, or relay is started.
for posture in ('away','quiet','relay'):
    flag=LAB/'state/.afk'; cadence=LAB/'config/x-mode.env'
    if posture in ('away','quiet'):
        flag.write_text(('quiet\n' if posture=='quiet' else '')+str(int(time.time()))+'\n')
    else:
        cadence.write_text('export FM_CHECK_INTERVAL=30\n')
    try:
        rendered=run(['bin/fm-session-start.sh','--reemit'],f'digest-{posture}.txt')
        run(['bin/fm-startup-network.sh','wait','30'],f'network-{posture}.txt',timeout=40)
        if posture=='away':
            check('Away mode is active.' in rendered and 'load /afk and ensure the daemon is running' in rendered,'Stored away posture retains its daemon ownership next step')
        elif posture=='quiet':
            check('Quiet mode is active.' in rendered and 'only an\nexplicit /quiet off does.' in rendered and 'load /quiet' in rendered,'Stored quiet posture retains its daemon ownership and explicit-only exit rule')
        else:
            check('X mode is active, so the emitted block\'s cadence instruction applies.' in rendered,'Stored Relay cadence retains its supervision next step')
        check('The digest above is complete' not in rendered,f'{posture}: duplicate generic reminder is absent')
    finally:
        flag.unlink(missing_ok=True); cadence.unlink(missing_ok=True)

(EV/'live-commands.json').write_text(json.dumps(commands,indent=2))
(EV/'live-assertions.json').write_text(json.dumps({'oracle':'Authoritative startup-digest intent and independently seeded titles, dependency, queue limit, and hold reason. Public generated TOON output is parsed; implementation source is not asserted.','checks':checks},ensure_ascii=False,indent=2))
print('\n'.join(checks))
print('All recorded live scenarios passed.')
