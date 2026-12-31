# Notice of modification (Winthos distribution, 2026-12-14): Modified from upstream Apache-2.0 source for the Winthos free-only distribution (generator content rewrite). See MODIFICATIONS.md and THIRD_PARTY_NOTICES.md (Apache-2.0 section 4(b)).
"""Offline regression tests for persist-skill.sh (no Cloudflare credentials)."""

import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "persist-skill.sh"


class PersistSkillTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.project = self.root / "project"
        self.project.mkdir()
        self.bin = self.root / "bin"
        self.bin.mkdir()
        # Supply a minimal cloned bundle without contacting GitHub.
        git = self.bin / "git"
        git.write_text('''#!/usr/bin/env bash
set -eu
if [[ "$*" == *sparse-checkout* ]]; then
  exit 0
fi
for destination; do :; done
mkdir -p "$destination/skills/turnstile-spin/scripts"
printf 'fixture skill\\n' > "$destination/skills/turnstile-spin/SKILL.md"
printf '#!/usr/bin/env bash\\n' > "$destination/skills/turnstile-spin/scripts/helper.sh"
''')
        git.chmod(0o755)
        self.env = {**os.environ, "PATH": str(self.bin) + os.pathsep + os.environ["PATH"]}

    def run_script(self, target):
        result = subprocess.run(
            ["bash", str(SCRIPT), "--path", str(target / "SKILL.md")],
            cwd=self.project,
            env=self.env,
            capture_output=True,
            text=True,
        )
        return result, json.loads(result.stdout)

    def test_copy_failure_is_reported(self):
        # A file where the parent directory should be prevents installation.
        parent = self.project / ".claude"
        parent.write_text("keep this file\n")
        result, output = self.run_script(parent / "skills" / "turnstile-spin")
        self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(output, {"status": "error", "reason": "copy_failed"})
        self.assertEqual(parent.read_text(), "keep this file\n")

    def test_copy_to_new_or_empty_directory(self):
        for existing in (False, True):
            with self.subTest(existing=existing):
                target = self.project / str(existing) / "turnstile-spin"
                if existing:
                    target.mkdir(parents=True)
                result, output = self.run_script(target)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(output["status"], "ok")
                self.assertEqual((target / "SKILL.md").read_text(), "fixture skill\n")
                self.assertTrue(os.access(target / "scripts" / "helper.sh", os.X_OK))

    def test_nonempty_destination_is_preserved(self):
        target = self.project / "turnstile-spin"
        target.mkdir()
        existing = target / "SKILL.md"
        existing.write_text("existing skill\n")
        result = self.run_script(target)
        self.assertNotEqual(result[0].returncode, 0)
        self.assertEqual(result[1]["reason"], "target_not_empty")
        self.assertEqual(existing.read_text(), "existing skill\n")

    def test_symlink_swap_of_ancestor_during_sparse_checkout_is_rejected(self):
        outside = self.root / "outside"
        outside.mkdir()
        target = self.project / ".claude" / "skills" / "turnstile-spin"
        (self.project / ".claude").mkdir()
        git = self.bin / "git"
        git.write_text(f"""#!/usr/bin/env bash
set -eu
if [[ "$*" == *sparse-checkout* ]]; then
  mv "{self.project / '.claude'}" "{self.project / '.claude-moved'}"
  ln -s "{outside}" "{self.project / '.claude'}"
  exit 0
fi
for destination; do :; done
mkdir -p "$destination/skills/turnstile-spin/scripts"
printf 'fixture skill\\n' > "$destination/skills/turnstile-spin/SKILL.md"
printf '#!/usr/bin/env bash\\n' > "$destination/skills/turnstile-spin/scripts/helper.sh"
""")
        git.chmod(0o755)
        result, output = self.run_script(target)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(output["reason"], "copy_failed")
        self.assertEqual(list(outside.iterdir()), [])

    def test_file_added_to_destination_before_publication_is_preserved(self):
        target = self.project / ".claude" / "skills" / "turnstile-spin"
        target.mkdir(parents=True)
        user_file = target / "keep.txt"
        git = self.bin / "git"
        git.write_text(f"""#!/usr/bin/env bash
set -eu
if [[ "$*" == *sparse-checkout* ]]; then
  printf 'keep' > "{user_file}"
  exit 0
fi
for destination; do :; done
mkdir -p "$destination/skills/turnstile-spin/scripts"
printf 'fixture skill\\n' > "$destination/skills/turnstile-spin/SKILL.md"
printf '#!/usr/bin/env bash\\n' > "$destination/skills/turnstile-spin/scripts/helper.sh"
""")
        git.chmod(0o755)
        result, output = self.run_script(target)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(output["reason"], "copy_failed")
        self.assertEqual(user_file.read_bytes(), b"keep")
        self.assertEqual(list(target.parent.glob(".turnstile-spin-*")), [])

    def test_source_symlink_and_fifo_are_rejected_and_staging_cleaned(self):
        outside_secret = self.root / "secret.txt"
        outside_secret.write_text("do-not-copy\n")
        for bad_kind in ("symlink", "fifo"):
            with self.subTest(bad_kind=bad_kind):
                target = self.project / f"dest-{bad_kind}" / "turnstile-spin"
                extra_cmd = (
                    f'ln -s "{outside_secret}" "$destination/skills/turnstile-spin/leak.txt"'
                    if bad_kind == "symlink"
                    else 'mkfifo "$destination/skills/turnstile-spin/pipe.fifo"'
                )
                git = self.bin / "git"
                git.write_text(f"""#!/usr/bin/env bash
set -eu
if [[ "$*" == *sparse-checkout* ]]; then
  exit 0
fi
for destination; do :; done
mkdir -p "$destination/skills/turnstile-spin/scripts"
printf 'fixture skill\\n' > "$destination/skills/turnstile-spin/SKILL.md"
{extra_cmd}
""")
                git.chmod(0o755)
                result, output = self.run_script(target)
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(output["reason"], "copy_failed")
                self.assertFalse((target / "SKILL.md").exists())
                self.assertEqual(list(target.parent.glob(".turnstile-spin-*")), [])


if __name__ == "__main__":
    unittest.main()
