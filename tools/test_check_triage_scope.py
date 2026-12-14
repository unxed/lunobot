import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest import mock

import check_triage


class TriageScopeExclusionsTest(unittest.TestCase):
    def test_reads_explicit_issue_exclusions_for_the_project_repository(self):
        with tempfile.TemporaryDirectory() as temp:
            project = Path(temp) / "projects" / "mcommander"
            project.mkdir(parents=True)
            (project / "PROJECT.md").write_text(
                "- TRIAGE exclusions: https://github.com/blue-panels/mcommander/issues/494 — out of scope\n",
                encoding="utf-8",
            )
            with mock.patch.object(check_triage, "ROOT", Path(temp)):
                self.assertEqual(
                    check_triage.triage_scope_exclusions("mcommander", "blue-panels/mcommander"),
                    {494},
                )

    def test_rejects_exclusion_for_a_different_repository(self):
        with tempfile.TemporaryDirectory() as temp:
            project = Path(temp) / "projects" / "mcommander"
            project.mkdir(parents=True)
            (project / "PROJECT.md").write_text(
                "- TRIAGE exclusions: https://github.com/other/repo/issues/494 — out of scope\n",
                encoding="utf-8",
            )
            with mock.patch.object(check_triage, "ROOT", Path(temp)):
                with self.assertRaisesRegex(RuntimeError, "неверный формат"):
                    check_triage.triage_scope_exclusions("mcommander", "blue-panels/mcommander")

    def test_exclusion_suppresses_only_missing_out_of_scope_issue(self):
        issues = {
            494: {"title": "out of scope"},
            495: {"title": "in scope"},
        }
        with mock.patch.object(check_triage.sys, "argv", ["check_triage.py", "mcommander"]), \
                mock.patch.object(check_triage, "repository", return_value="blue-panels/mcommander"), \
                mock.patch.object(check_triage, "triage_scope_exclusions", return_value={494}), \
                mock.patch.object(check_triage, "read_triage", return_value=({}, [])), \
                mock.patch.object(check_triage, "open_issues_snapshot", return_value=issues), \
                redirect_stdout(StringIO()) as output:
            result = check_triage.main()

        self.assertEqual(result, 1)
        self.assertIn("[вне TRIAGE scope] #494", output.getvalue())
        self.assertIn("пропущен открытый тикет #495", output.getvalue())


if __name__ == "__main__":
    unittest.main()
