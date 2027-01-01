"""Mac -> Current with previous versions in History. Production requires explicit local enablement."""
from pathlib import Path as P
import os,subprocess,sys,datetime,uuid,fcntl,json,re
RC='/opt/homebrew/bin/rclone'
FILTER=P(__file__).with_name('filters.txt')
def rc(*args):
    options=['--log-level','ERROR','--drive-skip-shortcuts']
    if any(str(arg).startswith('tiur:') for arg in args):
        # Let rclone pace and retry transient Drive quota errors within one locked job.
        options+=['--fast-list','--low-level-retries','14','--retries','3','--retries-sleep','45s']
    else:
        options+=['--retries','1']
    return subprocess.run([RC,*map(str,args),*options],capture_output=True,check=True).stdout
def verify_target(root,state):
    # Pin the private Backup directory so an account or path change cannot redirect a job.
    pinned=(state/'backup-folder-id').read_text().strip()
    if not pinned:raise ValueError('destination not registered')
    parent=root.split(':')[0]+':'
    for name in ['Tiur','Backup']:
        entries=json.loads(rc('lsjson',parent,'--dirs-only','--include','/'+name+'/'))
        matches=[x for x in entries if x['Name']==name]
        if len(matches)!=1:raise ValueError('missing or ambiguous directory')
        parent=parent.rstrip('/')+('' if parent.endswith(':') else '/')+name
    if matches[0].get('ID')!=pinned:raise ValueError('destination changed')
    entries=json.loads(rc('lsjson',parent))
    for name in ['Current','History']:
        matches=[x for x in entries if x['Name']==name]
        if len(matches)!=1 or not matches[0]['IsDir']:raise ValueError('backup subfolder missing or ambiguous')
def sync(v,root,dry=False):
    for path in ['AGENTS.md','me/index.md','projects/tiur-system/index.md','templates/todo.md']:
        if not (v/path).is_file() or not (v/path).stat().st_size:raise ValueError('incomplete source')
    rules=['--filter-from',FILTER,'--ignore-case']
    if v.is_symlink():raise ValueError('source is a symlink')
    src=set(rc('lsf',v,'-R','--files-only',*rules).splitlines())
    cur=root+'/Backup/Current'
    if len(src)<5:raise ValueError('source too small')
    if b'Current/' in rc('lsf',root+'/Backup','--dirs-only').splitlines():
        paths=rc('lsf',cur,'-R','--files-only',*rules).splitlines()
        old=set(paths)
        if len(old)!=len(paths):raise ValueError('duplicate destination path')
        if len(old-src)>min(10,max(1,len(old)//5)):raise ValueError('too many deletions')
    def sensitive(x):
        if isinstance(x,list):return any(map(sensitive,x))
        if not isinstance(x,dict):return False
        return any((bool(val) and re.fullmatch('api_?key|password|token|access_?token|refresh_?token|client_?secret',key,re.I)) or sensitive(val) for key,val in x.items())
    for config in (v/'.obsidian').rglob('*.json'):
        if str(config.relative_to(v)).encode() in src and sensitive(json.loads(config.read_text())):
            raise ValueError('check plugin settings')
    for rel in src:
        p=v/os.fsdecode(rel)
        if p.suffix.lower() in ('.json','.md','.yaml','.yml','.txt','.toml','.conf','.ini'):
            with p.open('rb') as f:
                for line in f:
                    if re.search(rb'PRIVATE KEY-----|(?:api[_-]?key|access[_-]?token|refresh[_-]?token|client_secret|password)["\x27 ]*\s*[:=]\s*["\x27 ]*[a-z0-9_/-]{6,}',line,re.I):
                        raise ValueError('check credentials')
    stamp=datetime.datetime.now().strftime('%Y%m%dT%H%M%S')+'-'+uuid.uuid4().hex
    rc('sync',v,cur,'--create-empty-src-dirs','--delete-after','--max-delete','10',
       '--backup-dir',root+'/Backup/History/'+stamp,*rules,*(['--dry-run'] if dry else []))
    return stamp

class IntegrityError(Exception):
    """Only aggregate counts are included in the failure record."""

def inventory(path):
    files=json.loads(rc('lsjson',path,'-R','--files-only','--hash-type','md5',
                        '--filter-from',FILTER,'--ignore-case'))
    result={}
    for item in files:
        key=item['Path']
        digest=item.get('Hashes',{}).get('md5','')
        if key in result:
            raise IntegrityError('duplicate path')
        if not re.fullmatch('[0-9a-fA-F]{32}',digest):
            raise IntegrityError('missing checksum')
        result[key]=(item['Size'],digest.lower())
    return result

def verify(v,root):
    local=inventory(v)
    remote=inventory(root+'/Backup/Current')
    if len(local)<5:
        raise IntegrityError('incomplete source')
    if local!=remote:
        missing=len(local.keys()-remote.keys())
        extra=len(remote.keys()-local.keys())
        changed=sum(local[k]!=remote[k] for k in local.keys() & remote.keys())
        raise IntegrityError(f'missing={missing} extra={extra} changed={changed}')
    return f'files={len(local)} md5=ok'

def due(state,now):
    # Local Sunday 03:00. Catch up after sleep/logout, without repeating a
    # successful scan. Throttle failed scans until the next day.
    slot=now.replace(hour=3,minute=0,second=0,microsecond=0)
    slot-=datetime.timedelta(days=(now.weekday()+1)%7)
    if slot>now:
        slot-=datetime.timedelta(days=7)
    good=state/'verify.success'
    bad=state/'verify.failure'
    if good.exists() and good.stat().st_mtime>=slot.timestamp():
        return False
    return not bad.exists() or bad.stat().st_mtime<slot.timestamp() or now.timestamp()-bad.stat().st_mtime>=86400

def record(state,name,detail):
    path=state/name
    tmp=state/(name+'.'+uuid.uuid4().hex)
    tmp.write_text(datetime.datetime.now().isoformat()+' '+detail+'\n')
    tmp.replace(path)

def run(v,root,state,mode):
    state.mkdir(parents=True,exist_ok=True,mode=0o700)
    with (state/'lock').open('a') as f:
        fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
        if mode not in ('backup','dry-run','verify'):raise ValueError('unknown mode')
        if root=='tiur:Tiur':verify_target(root,state)
        if mode=='verify':return verify(v,root)
        return sync(v,root,mode=='dry-run')

def execute(v,root,state,mode):
    try:
        if mode=='backup' and not (state/'enabled-backup').is_file():
            raise ValueError('disabled')
        result=run(v,root,state,mode)
        record(state,mode+'.success',result)
        if mode=='backup':
            mode='verify'
            if due(state,datetime.datetime.now()):
                record(state,'verify.success',run(v,root,state,'verify'))
    except Exception as e:
        reason=type(e).__name__
        if isinstance(e,IntegrityError):reason+=' '+str(e)
        if isinstance(e,subprocess.CalledProcessError):
            reason+=' '+e.cmd[1]+' exit='+str(e.returncode)
            if b'rateLimitExceeded' in e.stderr or b'RATE_LIMIT_EXCEEDED' in e.stderr:reason+=' drive-rate-limit'
        record(state,mode+'.failure',reason)
        print('Tiur '+mode+' failed: '+reason,file=sys.stderr)
        message='完全性検査に失敗。verify.failure を確認してください' if mode=='verify' else '転送停止。状態ファイルを確認してください'
        subprocess.run(['/usr/bin/osascript','-e',f'display notification "{message}" with title "Tiur"'],capture_output=True)
        return 1
    return 0

if __name__=='__main__':
    os.umask(0o077)
    state=P.home()/'.local/state/tiur'
    state.mkdir(parents=True,exist_ok=True)
    if len(sys.argv)!=2 or sys.argv[1] not in ('backup','dry-run','verify'):sys.exit(2)
    sys.exit(execute(P.home()/'Tiur','tiur:Tiur',state,sys.argv[1]))
