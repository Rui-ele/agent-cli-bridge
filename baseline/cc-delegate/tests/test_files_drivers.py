import contextlib
import io
import json
import os
from pathlib import Path
import shlex
import sys
import unittest
from unittest.mock import patch

import cc_delegate as cc
from tests import temp_workspace


class FileWorkspaceDrivers(unittest.TestCase):
    def setUp(self):
        self.root = temp_workspace(self)
        self.project = self.root / "notes"
        self.project.mkdir()
        self.stack = contextlib.ExitStack()
        self.addCleanup(self.stack.close)
        env = dict(HOME=str(self.root), PATH=os.defpath, TMPDIR=str(self.project),
                   CC_DELEGATE_HOME=str(self.root / "state"), GIT_CEILING_DIRECTORIES=str(self.root),
                   GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull)
        for key in ("XDG_CONFIG_HOME", "XDG_DATA_HOME", "XDG_STATE_HOME", "XDG_CACHE_HOME", "XDG_RUNTIME_DIR"):
            env[key] = str(self.root / key.lower())
        self.stack.enter_context(patch.dict(os.environ, env, clear=True))
        self.stack.enter_context(patch.object(cc.shutil, "which", return_value=str(self.root / "fake-cli")))
        self.stack.enter_context(patch.object(cc.ClaudeSDK, "interpreter", return_value=sys.executable))

    def preview(self, worker, backend):
        args = ["run", "--caller", "codex", "--to", worker, "--backend", backend,
                "--mode", "write", "--workspace", "files", "--task", "fixture", "--model", "test",
                "--project-dir", str(self.project), "--dry-run"]
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(cc.main(args), 0, out.getvalue())
        return Path(json.loads(out.getvalue().splitlines()[-1].partition("=")[2]))

    def test_codex_exec_and_daemon(self):
        for backend in ("exec", "daemon"):
            with self.subTest(backend=backend):
                d = self.preview("codex", backend)
                cmd = shlex.split((d / "command.txt").read_text())
                cwd_flag = "-C" if backend == "exec" else "--cwd"
                self.assertEqual(Path(cmd[cmd.index(cwd_flag) + 1]), d / "work")
                if backend == "exec":
                    self.assertEqual(cmd[cmd.index("-s") + 1], "danger-full-access")
                else:
                    self.assertEqual([cmd[i + 1] for i, v in enumerate(cmd) if v == "--writable"],
                                     [str(d / "scratch")])
                self.assertNotIn(str(self.project), cmd)

    def test_agy_and_claude_use_staging_without_seatbelt(self):
        for worker, backend in (("agy", "exec"), ("agy", "acp"), ("claude", "print"), ("claude", "sdk")):
            with self.subTest(worker=worker, backend=backend):
                d = self.preview(worker, backend)
                cmd = shlex.split((d / "command.txt").read_text())
                work, scratch = d / "work", d / "scratch"
                self.assertFalse((d / "sandbox.sb").exists())
                self.assertNotIn("--sandbox", cmd)
                self.assertNotIn(str(self.project), cmd)
                self.assertIn("只在副本中修改", (d / "package.md").read_text())
                if backend in ("sdk", "acp"):
                    self.assertEqual(Path(cmd[cmd.index("--cwd") + 1]), work)
                if backend == "sdk":
                    self.assertEqual(cmd[cmd.index("--cli-path") + 1], str(self.root / "fake-cli"))
                elif backend == "acp":
                    self.assertEqual(cmd[-3:], ["agy", "acp", "--dangerously-skip-permissions"])
                elif worker == "agy":
                    self.assertEqual(cmd[0], "agy")
                    self.assertIn("--dangerously-skip-permissions", cmd)
                else:
                    self.assertEqual(cmd[0], "claude")
                    self.assertIn("bypassPermissions", cmd)
                if worker == "agy" and backend == "exec":
                    self.assertEqual(Path(cmd[cmd.index("--log-file") + 1]).parent, scratch)
                env = cc.driver_for(worker, backend).environment((scratch,), "files")
                self.assertEqual((env["HOME"], env["TMPDIR"]), (str(self.root), str(scratch)))
                self.assertEqual({k: v for k, v in env.items() if k.startswith("XDG_")},
                                 {k: v for k, v in os.environ.items() if k.startswith("XDG_")})
                if worker == "claude":
                    self.assertNotIn("CLAUDE_CONFIG_DIR", env)
                    self.assertEqual(env["CLAUDE_CODE_TMPDIR"], str(scratch))
