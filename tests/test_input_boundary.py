"""CLI file boundary regressions; synthetic data only, no external dependency."""
import importlib.util
import os
from pathlib import Path
import stat
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
SCRIPT=ROOT/'skills/cinematic-prompt-contract/scripts/compile_prompt.py'
EXAMPLE=ROOT/'skills/cinematic-prompt-contract/assets/railway-station.json'
spec=importlib.util.spec_from_file_location('compile_prompt_boundary', SCRIPT)
mod=importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

class TestInputBoundary(unittest.TestCase):
    def run_cli(self,p,mode='validate'):
        return subprocess.run([sys.executable,'-B',str(SCRIPT),mode,str(p)],capture_output=True,timeout=3)
    def test_exact_limit_valid(self):
        raw=EXAMPLE.read_bytes()
        with tempfile.TemporaryDirectory() as d:
            p=Path(d,'max.json');p.write_bytes(raw+b' '*(mod.MAX_BRIEF_BYTES-len(raw)))
            r=self.run_cli(p)
            self.assertEqual(r.returncode,0,r.stderr)
            self.assertEqual(r.stdout,b'Valid structural contract.\n')
    def test_limit_plus_one(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d,'large.json');p.write_bytes(b' '*(mod.MAX_BRIEF_BYTES+1))
            r=self.run_cli(p)
            self.assertEqual(r.returncode,2)
            self.assertIn(b'brief exceeds 1 MB',r.stderr)
            self.assertEqual(r.stdout,b'')
    def test_invalid_utf8(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d,'bad.json');p.write_bytes(b'\xff')
            r=self.run_cli(p)
            self.assertEqual(r.returncode,2)
            self.assertEqual(r.stdout,b'')
    def test_directory_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            r=self.run_cli(Path(d))
            self.assertEqual(r.returncode,2)
            self.assertIn(b'regular file',r.stderr)
    @unittest.skipUnless(hasattr(os,'mkfifo'),'POSIX FIFO available')
    def test_fifo_no_writer_promptly_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d,'pipe');os.mkfifo(p)
            r=self.run_cli(p)
            self.assertEqual(r.returncode,2)
            self.assertIn(b'regular file',r.stderr)
            self.assertEqual(r.stdout,b'')
    def test_regular_symlink_preserved(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d,'link')
            try:p.symlink_to(EXAMPLE)
            except (OSError,NotImplementedError):self.skipTest('symlink unsupported')
            self.assertEqual(self.run_cli(p).returncode,0)
    @unittest.skipUnless(hasattr(os,'mkfifo') and getattr(os,'O_NONBLOCK',0),'POSIX nonblocking FIFO')
    def test_replacement_to_fifo_same_descriptor(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d,'brief.json');p.write_bytes(EXAMPLE.read_bytes())
            pipe=Path(d,'pipe');os.mkfifo(pipe)
            original=os.open
            def swap(path,flags,*args,**kwargs):
                self.assertTrue(flags & os.O_NONBLOCK)
                os.replace(pipe,p)
                return original(path,flags,*args,**kwargs)
            with patch.object(mod.os,'open',side_effect=swap):
                with self.assertRaisesRegex(mod.ContractError,'regular file'):
                    mod.read_brief(p)
    def test_file_grows_after_fstat_bounded_read(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d,'brief.json');p.write_bytes(EXAMPLE.read_bytes())
            real_fstat=os.fstat
            seen=[]
            def grow(fd,*args,**kwargs):
                info=real_fstat(fd,*args,**kwargs)
                if stat.S_ISREG(info.st_mode) and not seen:
                    seen.append(info)
                    with p.open('ab') as f:f.write(b' '*mod.MAX_BRIEF_BYTES)
                return info
            with patch.object(mod.os,'fstat',side_effect=grow):
                with self.assertRaisesRegex(mod.ContractError,'exceeds 1 MB'):
                    mod.read_brief(p)
            self.assertTrue(seen)
    def test_bounded_read_count_and_same_descriptor(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d,'brief.json');p.write_bytes(EXAMPLE.read_bytes())
            real_fstat=os.fstat;real_fdopen=os.fdopen;observed=[]
            class Wrapper:
                def __init__(self,f):self.f=f
                def __enter__(self):return self
                def __exit__(self,*args):self.f.close()
                def read(self,count):
                    self_count=count
                    observed.append(('read',self.f.fileno(),self_count))
                    return self.f.read(count)
            def fstat(fd):observed.append(('fstat',fd));return real_fstat(fd)
            def fdopen(fd,*args,**kwargs):return Wrapper(real_fdopen(fd,*args,**kwargs))
            with patch.object(mod.os,'fstat',side_effect=fstat),patch.object(mod.os,'fdopen',side_effect=fdopen):
                self.assertEqual(mod.read_brief(p),EXAMPLE.read_bytes().decode('utf-8'))
            self.assertEqual(observed,[('fstat',observed[0][1]),('read',observed[0][1],mod.MAX_BRIEF_BYTES+1)])
    def test_no_nonblock_flag_fallback_regular(self):
        # Mock a platform without O_NONBLOCK; not a Windows runtime test.
        with patch.object(mod.os,'O_NONBLOCK',0,create=True):
            self.assertEqual(mod.read_brief(EXAMPLE),EXAMPLE.read_bytes().decode('utf-8'))
    def test_no_nonblock_flag_fallback_directory(self):
        with tempfile.TemporaryDirectory() as d,patch.object(mod.os,'O_NONBLOCK',0,create=True):
            with self.assertRaisesRegex(mod.ContractError,'regular file'):mod.read_brief(Path(d))
    def test_missing_file(self):
        with tempfile.TemporaryDirectory() as d:
            r=self.run_cli(Path(d,'missing'))
            self.assertEqual(r.returncode,2)
            self.assertEqual(r.stdout,b'')
if __name__=='__main__':unittest.main()
