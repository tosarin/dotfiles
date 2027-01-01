"""Offline regression tests. Run with python3 -B test_backup.py."""
import datetime,os,tempfile,unittest,plistlib
from pathlib import Path
from unittest.mock import patch
import transfer as t

class BackupTests(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        d=Path(temp.name)
        self.state=d/'state'
        self.state.mkdir()
        self.src=d/'src'
        self.remote=str(d/'drive')
        self.cur=d/'drive/Backup/Current'
        self.cur.mkdir(parents=True)
        for name in ['AGENTS.md','me/index.md','projects/tiur-system/index.md',
                     'templates/todo.md','.media/a.bin','.workspace/a','a/.agents-workspace/a']:
            f=self.src/name
            f.parent.mkdir(parents=True,exist_ok=True)
            f.write_bytes(b'one')

    def job(self,mode):
        return t.run(self.src,self.remote,self.state,mode)

    def test_integrity(self):
        self.job('dry-run')
        self.assertFalse(list(self.cur.iterdir()))
        self.job('backup')
        self.assertEqual(self.job('verify'),'files=5 md5=ok')
        self.assertFalse((self.cur/'.workspace').exists())
        self.assertFalse((self.cur/'a/.agents-workspace').exists())
        f=self.src/'.media/a.bin'
        old=f.stat().st_mtime_ns
        f.write_bytes(b'two')
        os.utime(f,ns=(old,old))
        self.job('backup')
        self.assertEqual((self.cur/'.media/a.bin').read_bytes(),b'one')
        with self.assertRaisesRegex(t.IntegrityError,'changed=1'):
            self.job('verify')
        self.assertEqual((self.cur/'.media/a.bin').read_bytes(),b'one')
        os.utime(f,ns=(old,old+3000000000))
        stamp=self.job('backup')
        self.assertEqual((self.cur.parent/'History'/stamp/'.media/a.bin').read_bytes(),b'one')
        self.assertEqual(self.job('verify'),'files=5 md5=ok')
        (self.cur/'.media/a.bin').unlink()
        with self.assertRaisesRegex(t.IntegrityError,'missing=1'):
            self.job('verify')

    def test_schedule(self):
        p=Path(__file__).with_name('local.tiur.backup.plist.template')
        cfg=plistlib.loads(p.read_bytes())
        self.assertEqual(cfg['StartCalendarInterval'],dict(Weekday=0,Hour=3,Minute=0))
        self.assertTrue(cfg['RunAtLoad'])
        self.assertEqual(cfg['StartInterval'],3600)
        slot=datetime.datetime(2027,1,3,3)
        sec=datetime.timedelta(seconds=1)
        def mark(name,dt):
            path=self.state/name
            path.touch()
            os.utime(path,(dt.timestamp(),dt.timestamp()))
        self.assertTrue(t.due(self.state,slot))
        mark('verify.success',slot-2*sec)
        self.assertFalse(t.due(self.state,slot-sec))
        self.assertTrue(t.due(self.state,slot))
        self.assertTrue(t.due(self.state,slot+86400*sec))
        mark('verify.failure',slot)
        self.assertFalse(t.due(self.state,slot+3600*sec))
        self.assertTrue(t.due(self.state,slot+86400*sec))
        mark('verify.success',slot+sec)
        self.assertFalse(t.due(self.state,slot+604799*sec))
        self.assertTrue(t.due(self.state,slot+604800*sec))

    def test_dispatch(self):
        (self.state/'enabled-backup').touch()
        with patch.object(t,'verify',wraps=t.verify) as verify:
            for _ in range(2):
                self.assertEqual(t.execute(self.src,self.remote,self.state,'backup'),0)
            verify.assert_called_once()
        self.assertTrue((self.state/'backup.success').exists())
        self.assertTrue((self.state/'verify.success').exists())

if __name__=='__main__':unittest.main()
