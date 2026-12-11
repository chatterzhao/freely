#!/usr/bin/env python3
"""RED/GREEN contract for FREELY_HOME relocation fallback.

After a project path migration, .freely/config.toml still points FREELY_HOME
at the stale absolute path. owner_lane._managers() must fall back to the
PROJECT_ROOT when the configured home has no agent-table.toml, otherwise
identity resolution fail-closes (pr-review-guarded cannot resolve manager).
"""
import importlib.util
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
MODULE = ROOT / "docs/system/workspace/scripts/runtime/owner_lane.py"


def load():
    spec = importlib.util.spec_from_file_location("owner_lane", MODULE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class RelocationFallbackTests(unittest.TestCase):
    def setUp(self):
        self.subject = load()
        self.tmp = tempfile.TemporaryDirectory()
        self.project = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def _write_config(self, freely_home):
        freely = self.project / ".freely"
        freely.mkdir(parents=True, exist_ok=True)
        (freely / "config.toml").write_text(
            f'FREELY_HOME = "{freely_home}"\n', encoding="utf-8"
        )

    def _fake_agent_table(self, root, manager_id="manager_01"):
        (root / ".freely").mkdir(parents=True, exist_ok=True)
        (root / ".freely" / "agent-table.toml").write_text(
            f'[[agents]]\nrole = "manager"\nmanager_id = "{manager_id}"\n',
            encoding="utf-8",
        )
        query = root / "bin" / "agent-table-query"
        query.parent.mkdir(parents=True, exist_ok=True)
        query.write_text(
            "#!/usr/bin/env bash\necho manager_01\n", encoding="utf-8"
        )
        query.chmod(0o755)

    def test_stale_freely_home_falls_back_to_project(self):
        """RED: stale FREELY_HOME with no table -> managers resolved from project."""
        stale = str(self.project / "does-not-exist")
        self._write_config(stale)
        self._fake_agent_table(self.project)
        managers = self.subject._managers(str(self.project))
        self.assertEqual(
            managers, ["manager_01"],
            f"_managers must fall back to project when FREELY_HOME is stale, got {managers}",
        )

    def test_valid_freely_home_is_respected(self):
        """Regression: a valid FREELY_HOME with agent-table still wins."""
        home = self.project.parent / (self.project.name + "-owner")
        home.mkdir(parents=True, exist_ok=True)
        self._fake_agent_table(home, manager_id="manager_home")
        # make the home query echo a distinct id so we can tell which was used
        query = home / "bin" / "agent-table-query"
        query.write_text("#!/usr/bin/env bash\necho manager_home\n", encoding="utf-8")
        query.chmod(0o755)
        self._write_config(str(home))
        # project also has a table, but home must win
        self._fake_agent_table(self.project, manager_id="manager_project")
        managers = self.subject._managers(str(self.project))
        self.assertEqual(managers, ["manager_home"])

    def test_no_table_anywhere_returns_empty(self):
        """Regression: no agent-table in home or project -> no managers (fail-closed)."""
        stale = str(self.project / "does-not-exist")
        self._write_config(stale)
        self.assertEqual(self.subject._managers(str(self.project)), [])


if __name__ == "__main__":
    unittest.main()
