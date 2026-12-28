import contextlib
import os
import io
import subprocess
import unittest
from datetime import datetime, timedelta, timezone
from unittest import mock

import train


def _proc(code=0, out="", err=""):
    return subprocess.CompletedProcess([], code, out, err)


class ApiRetryTest(unittest.TestCase):
    """Обрыв связи посреди ответа не должен ронять круг: 15-10-2026 `tick-all` остановил vtui на
    `unexpected end of JSON input` от `gh api compare`, второй запуск прошёл."""

    def test_transient_read_error_is_retried(self):
        runs = [_proc(1, "", "unexpected end of JSON input"), _proc(0, '{"a": 1}')]
        with mock.patch.object(train, "run", side_effect=runs) as run, mock.patch.object(train.time, "sleep"):
            self.assertEqual(train.api("repos/o/r/compare/a...b"), {"a": 1})
        self.assertEqual(run.call_count, 2)

    def test_bare_go_client_eof_is_retried(self):
        eof = _proc(1, "", 'Get "https://api.github.com/repos/o/r/compare/a...b": EOF')
        with mock.patch.object(train, "run", side_effect=[eof, _proc(0, '{"a": 1}')]) as run, \
                mock.patch.object(train.time, "sleep"):
            self.assertEqual(train.api("repos/o/r/compare/a...b"), {"a": 1})
        self.assertEqual(run.call_count, 2)

    def test_gateway_5xx_is_retried(self):
        timeout = _proc(1, "", "gh: We couldn't respond to your request in time. Sorry about that. (HTTP 504)")
        with mock.patch.object(train, "run", side_effect=[timeout, _proc(0, '{"a": 1}')]) as run, \
                mock.patch.object(train.time, "sleep"):
            self.assertEqual(train.api("repos/o/r/actions/workflows/quick.yml/runs?per_page=100"), {"a": 1})
        self.assertEqual(run.call_count, 2)

    def test_gives_up_after_the_limit_and_reports_the_error(self):
        err = _proc(1, "", "stream error: INTERNAL_ERROR")
        with mock.patch.object(train, "run", return_value=err) as run, \
                mock.patch.object(train.time, "sleep") as sleep:
            with self.assertRaises(SystemExit) as cm:
                train.api("repos/o/r/compare/a...b")
        self.assertEqual(run.call_count, train.API_RETRIES)
        # Паузы только между попытками (2 и 4 с), после последней не спим.
        self.assertEqual([c.args[0] for c in sleep.call_args_list], [2, 4])
        self.assertIn("stream error", str(cm.exception))

    def test_other_errors_are_not_retried(self):
        with mock.patch.object(train, "run", return_value=_proc(1, "", "HTTP 404: Not Found")) as run:
            with self.assertRaises(SystemExit):
                train.api("repos/o/r/git/ref/heads/x")
        self.assertEqual(run.call_count, 1)

    def test_check_false_returns_the_body_without_exit(self):
        with mock.patch.object(train, "run", return_value=_proc(1, '{"message": "Not Found"}', "HTTP 404")):
            self.assertEqual(train.api("repos/o/r/x", check=False), {"message": "Not Found"})

    def test_writes_are_never_repeated(self):
        err = _proc(1, "", "unexpected end of JSON input")
        for args in (("-X", "POST"), ("-X", "PUT"), ("-f", "ref=refs/heads/x")):
            with mock.patch.object(train, "run", return_value=err) as run:
                with self.assertRaises(SystemExit):
                    train.api("repos/o/r/git/refs", *args)
            self.assertEqual(run.call_count, 1, args)

    def test_query_fields_keep_the_request_a_read(self):
        self.assertTrue(train.api_is_read(["-X", "GET", "-f", "branch=lunobot/staging"]))


class ExistingRefTest(unittest.TestCase):
    def test_404_json_is_not_a_ref(self):
        # `gh api` prints the 404 body to stdout; api() parses it into a dict.
        body = {"message": "Not Found", "status": "404"}
        with mock.patch.object(train, "api", return_value=body):
            self.assertIsNone(train.existing_ref("repos/o/r/git/ref/heads/x"))

    def test_empty_answer_is_not_a_ref(self):
        with mock.patch.object(train, "api", return_value=None):
            self.assertIsNone(train.existing_ref("repos/o/r/git/ref/heads/x"))

    def test_real_ref_is_returned(self):
        ref = {"ref": "refs/heads/x", "object": {"sha": "abc"}}
        with mock.patch.object(train, "api", return_value=ref):
            self.assertEqual(train.existing_ref("repos/o/r/git/ref/heads/x"), ref)


class CoveredTest(unittest.TestCase):
    def test_verdict_names_the_requested_commit_and_covering_run(self):
        sha = "0123456789abcdef"
        run = {
            "status": "completed",
            "conclusion": "failure",
            "created_at": "2026-10-15T00:00:00Z",
            "head_sha": "fedcba9876543210",
            "html_url": "https://github.com/o/r/actions/runs/1",
        }
        output = io.StringIO()
        with mock.patch.object(train, "api", side_effect=[
            {"workflow_runs": [run]}, {"status": "ahead"},
        ]), \
                contextlib.redirect_stdout(output):
            self.assertEqual(train.covered("o/r", sha), 1)
        self.assertIn("КРАСНЫЙ для 012345678: https://github.com/o/r/actions/runs/1", output.getvalue())
        self.assertIn("прогон на fedcba9", output.getvalue())


class RefCreatedTest(unittest.TestCase):
    def test_422_json_is_not_success(self):
        body = {"message": "Reference already exists", "status": "422"}
        self.assertFalse(train.ref_created(body))

    def test_none_and_empty_are_not_success(self):
        self.assertFalse(train.ref_created(None))
        self.assertFalse(train.ref_created({}))

    def test_created_ref_is_success(self):
        self.assertTrue(train.ref_created({"ref": "refs/heads/x", "object": {"sha": "abc"}}))


class FreezeTest(unittest.TestCase):
    LINE = "30-09-2026 20:20:00 Я Лунобот-1 (node 91d86915909d88ed7991a74c; LNX), объявляю заморозку land проекта f4 до нарезки поезда\n"

    def now(self, hh, mm):
        from datetime import datetime, timezone
        return datetime(2026, 9, 30, hh, mm, 0, tzinfo=timezone.utc)

    def test_fresh_freeze_is_active(self):
        self.assertEqual(train.active_freeze(self.LINE, "f4", self.now(20, 30)), "30-09-2026 20:20:00")

    def test_expired_freeze_is_ignored(self):
        self.assertIsNone(train.active_freeze(self.LINE, "f4", self.now(20, 46)))

    def test_other_project_is_ignored(self):
        self.assertIsNone(train.active_freeze(self.LINE, "vtui", self.now(20, 30)))

    def test_impossible_date_is_ignored(self):
        line = self.LINE.replace("30-09-2026", "31-02-2026")
        self.assertIsNone(train.active_freeze(line, "f4", self.now(20, 30)))

    def test_future_stamp_is_ignored(self):
        self.assertIsNone(train.active_freeze(self.LINE, "f4", self.now(20, 10)))


class VendorHashTest(unittest.TestCase):
    @staticmethod
    def commit(sha, msg, parents=1):
        return {"sha": sha, "commit": {"message": msg}, "parents": [{}] * parents}

    VENDOR = ("build(nix): update vendorHash [ci]\n\nLunobot-Task: vendorhash-autosync\n"
              "Fixes-Staging: https://github.com/o/r/actions/runs/1\n")

    def test_vendorhash_commit_does_not_block_the_cut(self):
        self.assertFalse(train.blocks_cut(self.commit("a", self.VENDOR)))

    def test_real_fix_still_blocks_the_cut(self):
        self.assertTrue(train.blocks_cut(self.commit("a", "fix\n\nFixes-Staging: https://x\n")))
        self.assertTrue(train.blocks_cut(self.commit("a", "revert\n\nStaging-Revert: abc\n")))

    def test_cut_extends_over_directly_following_vendorhash_commits(self):
        after = [self.commit("v1", self.VENDOR), self.commit("v2", self.VENDOR),
                 self.commit("w", "work\n\nTouch: #1\n"), self.commit("v3", self.VENDOR)]
        self.assertEqual(train.extend_over_vendorhash("green", after), "v2")

    def test_cut_stays_when_next_commit_is_not_vendorhash(self):
        after = [self.commit("w", "work\n\nTouch: #1\n"), self.commit("v", self.VENDOR)]
        self.assertEqual(train.extend_over_vendorhash("green", after), "green")


class VendorsyncToRevertTest(unittest.TestCase):
    """heal откатывает vendorhash-autosync вместе с виновником, правившим go.mod (поезд #1968)."""

    @staticmethod
    def commit(sha, msg):
        return {"sha": sha, "commit": {"message": msg}, "parents": [{}]}

    VENDOR = VendorHashTest.VENDOR

    def test_autosync_after_a_reverted_gomod_change_is_reverted_too(self):
        after = [self.commit("bump", "bump\n\nTouch: #1\n"), self.commit("v1", self.VENDOR),
                 self.commit("w", "work\n\nTouch: #2\n"), self.commit("v2", self.VENDOR)]
        self.assertEqual(train.vendorsync_to_revert(after, ["bump"], ["bump"]), ["v2", "v1"])

    def test_nothing_when_no_culprit_touched_gomod(self):
        after = [self.commit("w", "work\n\nTouch: #2\n"), self.commit("v1", self.VENDOR)]
        self.assertEqual(train.vendorsync_to_revert(after, ["w"], []), [])

    def test_nothing_when_a_kept_commit_also_changed_gomod(self):
        after = [self.commit("a", "a\n\nTouch: #1\n"), self.commit("b", "b\n\nTouch: #2\n"),
                 self.commit("v1", self.VENDOR)]
        self.assertEqual(train.vendorsync_to_revert(after, ["a"], ["a", "b"]), [])


class PickGreenTest(unittest.TestCase):
    """Поезд режется только от зелёного коммита, который уже содержит main."""

    def pick(self, runs, behind):
        def compare(repo, base, head):
            if base == "main":
                return {"ahead_by": 3, "behind_by": behind[head]}
            return {"status": "ahead"}
        with mock.patch.object(train, "compare", side_effect=compare), \
                mock.patch.object(train, "api", return_value={"parents": [{"sha": "p"}]}):
            return train.pick_green("o/r", "main", "tip", runs)

    def test_green_commit_behind_main_is_skipped(self):
        runs = [{"conclusion": "success", "head_sha": "old"}]
        self.assertIsNone(self.pick(runs, {"old": 5}))

    def test_green_commit_with_main_is_taken(self):
        runs = [{"conclusion": "failure", "head_sha": "red"},
                {"conclusion": "success", "head_sha": "new"},
                {"conclusion": "success", "head_sha": "old"}]
        self.assertEqual(self.pick(runs, {"red": 0, "new": 0, "old": 5})["head_sha"], "new")

    def test_newer_green_behind_main_does_not_hide_older_one_with_main(self):
        runs = [{"conclusion": "success", "head_sha": "a"}, {"conclusion": "success", "head_sha": "b"}]
        self.assertEqual(self.pick(runs, {"a": 2, "b": 0})["head_sha"], "b")


class StagingHealthTest(unittest.TestCase):
    """После красного quick только бот-коммит vendorHash — не «healing» (land не разрешён)."""

    @staticmethod
    def commit(sha, msg):
        return {"sha": sha, "commit": {"message": msg}, "parents": [{}]}

    def health(self, after):
        red = {"conclusion": "failure", "head_sha": "red", "created_at": "2026-01-01T00:00:00Z"}
        with mock.patch.object(train, "api", return_value={"commit": {"sha": "tip"}}), \
                mock.patch.object(train, "quick_runs", return_value=[red]), \
                mock.patch.object(train, "compare", return_value={"commits": after}):
            return train.staging_health("o/r")[0]

    def test_only_a_vendorhash_commit_after_a_red_quick_stays_red(self):
        self.assertEqual(self.health([self.commit("v", VendorHashTest.VENDOR)]), "red")

    def test_a_real_fix_after_a_red_quick_is_healing(self):
        fix = self.commit("f", "fix\n\nFixes-Staging: https://x\n")
        self.assertEqual(self.health([fix]), "healing")

    def test_a_real_fix_next_to_a_vendorhash_commit_is_healing(self):
        after = [self.commit("v", VendorHashTest.VENDOR), self.commit("f", "revert\n\nStaging-Revert: abc\n")]
        self.assertEqual(self.health(after), "healing")

    def test_plain_work_after_a_red_quick_stays_red(self):
        self.assertEqual(self.health([self.commit("w", "work\n\nTouch: #1\n")]), "red")


class StuckTest(unittest.TestCase):
    @staticmethod
    def commit(sha, message, when):
        return {"sha": sha, "parents": [{}], "commit": {
            "message": message,
            "committer": {"date": when.isoformat().replace("+00:00", "Z")},
        }}

    def check_stuck(self, commits, train_pr=None, rollup=None, ahead=None, push_time=None):
        def compare(repo, base, head):
            if base == "main":
                return {"commits": commits}
            return ahead if ahead is not None else {"status": "diverged", "commits": []}

        with mock.patch.object(train, "api", side_effect=[
                {"commit": {"sha": "main"}}, {"commit": {"sha": "staging"}}]), \
                mock.patch.object(train, "train_pr", return_value=train_pr), \
                mock.patch.object(train, "rollup", return_value=rollup or ([], [], [], [])), \
                mock.patch.object(train, "staging_push_time", return_value=push_time), \
                mock.patch.object(train, "compare", side_effect=compare), \
                contextlib.redirect_stdout(io.StringIO()) as output:
            result = train.stuck("o/r")
        return result, output.getvalue()

    def test_old_commit_reverted_on_staging_does_not_trigger_stuck(self):
        now = datetime.now(timezone.utc)
        commits = [
            self.commit("a" * 40, "old work", now - timedelta(hours=7)),
            self.commit("b" * 40, 'Revert "old work"\n\nThis reverts commit ' + "a" * 40 + ".",
                        now - timedelta(minutes=10)),
        ]
        result, output = self.check_stuck(commits)
        self.assertEqual(result, 0)
        self.assertIn("1 коммит(ов) ждут main", output)
        self.assertNotIn("ИНЦИДЕНТ ПРОЦЕССА", output)

    def test_new_ordinary_commit_is_still_counted_for_stuck(self):
        now = datetime.now(timezone.utc)
        commits = [self.commit("c" * 40, "new work", now - timedelta(minutes=10))]
        result, output = self.check_stuck(commits)
        self.assertEqual(result, 0)
        self.assertIn("1 коммит(ов) ждут main", output)

    def test_exact_staging_push_time_beats_rewritten_committer_date(self):
        # unxed/vtui#205: f514057 was committed at 03:28 but pushed with the exact
        # staging quick run 39211840597 at 06:46; it was only minutes old at health 07:03.
        now = datetime.now(timezone.utc)
        old = self.commit("f5140571f7c245a0f0c9847df92a5e7646eb1c21", "landed work",
                          now - timedelta(hours=4))
        result, output = self.check_stuck([old], push_time=now - timedelta(minutes=10))
        self.assertEqual(result, 0)
        self.assertIn("старший — 0.2 ч", output)
        self.assertNotIn("ИНЦИДЕНТ ПРОЦЕССА", output)

    def test_staging_push_time_requires_exact_push_run(self):
        sha = "f5140571f7c245a0f0c9847df92a5e7646eb1c21"
        timestamp = "2026-10-19T06:46:15Z"
        runs = [
            {"head_branch": train.STAGING, "head_sha": sha, "event": "push",
             "created_at": timestamp},
            {"head_branch": train.STAGING, "head_sha": "other", "event": "push",
             "created_at": "2026-10-19T06:40:00Z"},
            {"head_branch": train.STAGING, "head_sha": sha, "event": "workflow_dispatch",
             "created_at": "2026-10-19T06:30:00Z"},
        ]
        with mock.patch.object(train, "api", return_value={"workflow_runs": runs}):
            self.assertEqual(train.staging_push_time("unxed/vtui", sha),
                             datetime.fromisoformat(timestamp.replace("Z", "+00:00")))

    def test_push_time_covers_commits_without_their_own_quick_run(self):
        # quick создаётся на вершину push'а: у остальных коммитов того же land собственного прогона
        # нет (unxed/f4, 60 из 78 коммитов многокоммитных push'ей за 18-20-10-2026). Старые даты
        # коммиттера таких коммитов не должны возвращать ложный инцидент (unxed/vtui#205).
        tip = "f5140571f7c245a0f0c9847df92a5e7646eb1c21"
        runs = [{"head_branch": train.STAGING, "head_sha": tip, "event": "push",
                 "created_at": "2026-10-19T06:46:15Z"}]
        with mock.patch.object(train, "api", return_value={"workflow_runs": runs}) as api:
            got = train.staging_push_time("unxed/vtui", ["a" * 40, "b" * 40, tip])
        self.assertEqual(got, datetime(2026, 10, 19, 6, 46, 15, tzinfo=timezone.utc))
        self.assertIn("quick.yml/runs?branch=lunobot/staging&event=push", api.call_args.args[0])

    def test_push_time_is_the_earliest_push_of_the_waiting_commits(self):
        # Накопление: старый push ещё не уехал в main, свежий land не обнуляет возраст.
        runs = [
            {"head_branch": train.STAGING, "head_sha": "d" * 40, "event": "push",
             "created_at": "2026-10-19T06:46:15Z"},
            {"head_branch": train.STAGING, "head_sha": "c" * 40, "event": "push",
             "created_at": "2026-10-19T03:00:00Z"},
        ]
        with mock.patch.object(train, "api", return_value={"workflow_runs": runs}):
            got = train.staging_push_time("unxed/vtui", ["c" * 40, "d" * 40])
        self.assertEqual(got, datetime(2026, 10, 19, 3, 0, tzinfo=timezone.utc))

    def test_push_time_api_error_or_no_run_gives_none(self):
        for body in ({"message": "API rate limit exceeded"}, {"workflow_runs": []}, None):
            with mock.patch.object(train, "api", return_value=body):
                self.assertIsNone(train.staging_push_time("unxed/vtui", ["a" * 40]))

    def test_oldest_arrival_falls_back_to_committer_date_without_push_run(self):
        now = datetime.now(timezone.utc)
        commits = [self.commit("a" * 40, "docs", now - timedelta(hours=3)),
                   self.commit("b" * 40, "docs", now - timedelta(hours=1))]
        with mock.patch.object(train, "api", return_value={"workflow_runs": []}):
            self.assertEqual(train.oldest_staging_arrival("o/r", commits), now - timedelta(hours=3))

    def test_old_commits_of_one_multi_commit_land_use_push_time_and_no_incident(self):
        now = datetime.now(timezone.utc)
        commits = [self.commit("a" * 40, "parked", now - timedelta(hours=20)),
                   self.commit("b" * 40, "parked", now - timedelta(hours=19)),
                   self.commit("c" * 40, "parked", now - timedelta(hours=18))]
        result, output = self.check_stuck(commits, push_time=now - timedelta(minutes=10))
        self.assertEqual(result, 0)
        self.assertIn("3 коммит(ов) ждут main; старший — 0.2 ч", output)
        self.assertNotIn("ИНЦИДЕНТ ПРОЦЕССА", output)

    def test_without_push_run_old_committer_date_still_triggers_incident(self):
        now = datetime.now(timezone.utc)
        commits = [self.commit("a" * 40, "old", now - timedelta(hours=4))]
        result, output = self.check_stuck(commits, push_time=None)
        self.assertEqual(result, 1)
        self.assertIn("ИНЦИДЕНТ ПРОЦЕССА", output)

    def test_recent_train_in_flight_does_not_trigger_old_staging_incident(self):
        now = datetime.now(timezone.utc)
        commits = [self.commit("d" * 40, "old work", now - timedelta(hours=4))]
        pr = {"number": 12, "head": {"sha": "staging"},
              "created_at": (now - timedelta(minutes=15)).isoformat()}
        result, output = self.check_stuck(commits, pr, ([{"status": "IN_PROGRESS"}],
                                                         [{"status": "IN_PROGRESS"}], [], []))
        self.assertEqual(result, 0)
        self.assertIn("поезд #12 проверяется", output)
        self.assertNotIn("ИНЦИДЕНТ ПРОЦЕССА", output)

    def test_train_in_flight_over_two_hours_triggers_incident(self):
        now = datetime.now(timezone.utc)
        commits = [self.commit("e" * 40, "old work", now - timedelta(hours=4))]
        pr = {"number": 13, "head": {"sha": "staging"},
              "created_at": (now - timedelta(hours=3)).isoformat()}
        result, output = self.check_stuck(commits, pr, ([{"status": "IN_PROGRESS"}],
                                                         [{"status": "IN_PROGRESS"}], [], []))
        self.assertEqual(result, 1)
        self.assertIn("проверяется 3.0 ч", output)
        self.assertIn("ИНЦИДЕНТ ПРОЦЕССА", output)

    def test_failed_or_cancelled_train_still_triggers_incident(self):
        now = datetime.now(timezone.utc)
        commits = [self.commit("f" * 40, "old work", now - timedelta(hours=4))]
        pr = {"number": 14, "head": {"sha": "staging"},
              "created_at": (now - timedelta(minutes=5)).isoformat()}
        for rollup in (([{}], [{"status": "IN_PROGRESS"}], [{"conclusion": "FAILURE"}], []),
                       ([{}], [{"status": "IN_PROGRESS"}], [], [{"conclusion": "CANCELLED"}])):
            result, output = self.check_stuck(commits, pr, rollup)
            self.assertEqual(result, 1)
            self.assertIn("ИНЦИДЕНТ ПРОЦЕССА", output)

    def test_train_for_other_head_or_no_train_still_triggers_incident(self):
        now = datetime.now(timezone.utc)
        commits = [self.commit("9" * 40, "old work", now - timedelta(hours=4))]
        pr = {"number": 15, "head": {"sha": "older-staging"},
              "created_at": (now - timedelta(minutes=5)).isoformat()}
        pending = ([{"status": "IN_PROGRESS"}], [{"status": "IN_PROGRESS"}], [], [])
        for train_pr in (None, pr):
            result, output = self.check_stuck(commits, train_pr, pending)
            self.assertEqual(result, 1)
            self.assertIn("ИНЦИДЕНТ ПРОЦЕССА", output)

    PENDING = ([{"status": "IN_PROGRESS"}], [{"status": "IN_PROGRESS"}], [], [])

    def test_land_during_flight_does_not_count_train_commits(self):
        # 18-10-2026, unxed/f4#2085: поезд 14 минут в пути, в staging после него два свежих
        # land, а старший коммит staging (2 ч) едет в самом поезде.
        now = datetime.now(timezone.utc)
        in_train = self.commit("1" * 40, "old work", now - timedelta(hours=2, minutes=1))
        fresh = self.commit("2" * 40, "fresh work", now - timedelta(minutes=2))
        pr = {"number": 2085, "head": {"sha": "train-head"},
              "created_at": (now - timedelta(minutes=14)).isoformat()}
        result, output = self.check_stuck([in_train, fresh], pr, self.PENDING,
                                          ahead={"status": "ahead", "commits": [fresh]})
        self.assertEqual(result, 0)
        self.assertIn("1 коммит(ов) ждут main впереди поезда #2085", output)
        self.assertNotIn("ИНЦИДЕНТ ПРОЦЕССА", output)

    def test_nothing_ahead_of_train_head_is_normal_flight(self):
        now = datetime.now(timezone.utc)
        old = self.commit("3" * 40, "old work", now - timedelta(hours=5))
        pr = {"number": 7, "head": {"sha": "train-head"},
              "created_at": (now - timedelta(minutes=14)).isoformat()}
        result, output = self.check_stuck([old], pr, self.PENDING,
                                          ahead={"status": "identical", "commits": []})
        self.assertEqual(result, 0)
        self.assertIn("поезд #7 проверяется 0.2 ч; ожидание штатное", output)
        self.assertNotIn("ИНЦИДЕНТ ПРОЦЕССА", output)

    def test_old_commit_ahead_of_train_head_still_triggers_incident(self):
        now = datetime.now(timezone.utc)
        old = self.commit("4" * 40, "stale work", now - timedelta(hours=3))
        pr = {"number": 8, "head": {"sha": "train-head"},
              "created_at": (now - timedelta(minutes=14)).isoformat()}
        result, output = self.check_stuck([old], pr, self.PENDING,
                                          ahead={"status": "ahead", "commits": [old]})
        self.assertEqual(result, 1)
        self.assertIn("ИНЦИДЕНТ ПРОЦЕССА", output)

    def test_train_over_two_hours_behind_staging_tip_triggers_incident(self):
        now = datetime.now(timezone.utc)
        old = self.commit("5" * 40, "old work", now - timedelta(hours=4))
        fresh = self.commit("6" * 40, "fresh work", now - timedelta(minutes=2))
        pr = {"number": 9, "head": {"sha": "train-head"},
              "created_at": (now - timedelta(hours=3)).isoformat()}
        result, output = self.check_stuck([old, fresh], pr, self.PENDING,
                                          ahead={"status": "ahead", "commits": [fresh]})
        self.assertEqual(result, 1)
        self.assertIn("проверяется 3.0 ч", output)
        self.assertIn("ИНЦИДЕНТ ПРОЦЕССА", output)

    GREEN = ([{"conclusion": "SUCCESS"}], [], [], [])

    def test_green_unmerged_train_with_land_after_it_is_normal(self):
        # 21-10-2026, unxed/f4#2121: поезд зелёный, ещё не влит tick'ом; после нарезки в staging
        # два свежих land, а старший коммит staging (2.3 ч) едет в самом поезде.
        now = datetime.now(timezone.utc)
        in_train = self.commit("a1" * 20, "old work", now - timedelta(hours=2, minutes=18))
        fresh = self.commit("a2" * 20, "fresh work", now - timedelta(minutes=2))
        pr = {"number": 2121, "head": {"sha": "train-head"},
              "created_at": (now - timedelta(minutes=11)).isoformat()}
        result, output = self.check_stuck([in_train, fresh], pr, self.GREEN,
                                          ahead={"status": "ahead", "commits": [fresh]})
        self.assertEqual(result, 0)
        self.assertIn("1 коммит(ов) ждут main впереди зелёного поезда #2121", output)
        self.assertNotIn("ИНЦИДЕНТ ПРОЦЕССА", output)

    def test_green_unmerged_train_without_commits_ahead_is_normal(self):
        now = datetime.now(timezone.utc)
        old = self.commit("a3" * 20, "old work", now - timedelta(hours=5))
        # поезд моложе 2 ч, его коммиты (5 ч) в возраст не входят, впереди головы ничего нет
        pr = {"number": 21, "head": {"sha": "train-head"},
              "created_at": (now - timedelta(minutes=40)).isoformat()}
        for ahead in ({"status": "identical", "commits": []}, {"status": "ahead", "commits": []}):
            result, output = self.check_stuck([old], pr, self.GREEN, ahead=ahead)
            self.assertEqual(result, 0)
            self.assertIn("поезд #21 зелёный, ждёт влития tick — ожидание штатное", output)
            self.assertNotIn("ИНЦИДЕНТ ПРОЦЕССА", output)

    def test_old_green_unmerged_train_is_incident(self):
        # review unxed/lunobot#222: tick не вливает зелёный поезд (нет права merge, отказ API) —
        # впереди головы ничего нет, но main стоит: поезд старше 2 ч — инцидент.
        now = datetime.now(timezone.utc)
        old = self.commit("a4" * 20, "old work", now - timedelta(hours=5))
        pr = {"number": 23, "head": {"sha": "train-head"},
              "created_at": (now - timedelta(hours=3)).isoformat()}
        for ahead in ({"status": "identical", "commits": []}, {"status": "ahead", "commits": []}):
            result, output = self.check_stuck([old], pr, self.GREEN, ahead=ahead)
            self.assertEqual(result, 1)
            self.assertIn("поезд #23 зелёный, но не влит 3.0 ч", output)
            self.assertIn("ИНЦИДЕНТ ПРОЦЕССА", output)

    def test_green_train_on_staging_tip_is_checked_for_age(self):
        # review unxed/lunobot#222: голова зелёного поезда — точная вершина staging (после нарезки
        # ничего не приземлили). Молодой поезд — ожидание штатное; старше 2 ч — инцидент: tick не
        # вливает, main стоит. Раньше ранний выход «staging tip уже покрыт зелёным поездом» давал 0.
        now = datetime.now(timezone.utc)
        old = self.commit("a5" * 20, "old work", now - timedelta(hours=5))
        for age, code in ((timedelta(minutes=30), 0), (timedelta(hours=3), 1)):
            pr = {"number": 24, "head": {"sha": "staging"},
                  "created_at": (now - age).isoformat()}
            result, output = self.check_stuck([old], pr, self.GREEN)
            self.assertEqual(result, code)
            if code:
                self.assertIn("поезд #24 зелёный, но не влит 3.0 ч", output)
                self.assertIn("ИНЦИДЕНТ ПРОЦЕССА", output)
            else:
                self.assertIn("поезд #24 зелёный, ждёт влития tick — ожидание штатное", output)

    def test_old_commit_ahead_of_green_train_still_triggers_incident(self):
        now = datetime.now(timezone.utc)
        old = self.commit("a6" * 20, "stale work", now - timedelta(hours=3))
        pr = {"number": 22, "head": {"sha": "train-head"},
              "created_at": (now - timedelta(minutes=14)).isoformat()}
        result, output = self.check_stuck([old], pr, self.GREEN,
                                          ahead={"status": "ahead", "commits": [old]})
        self.assertEqual(result, 1)
        self.assertIn("ИНЦИДЕНТ ПРОЦЕССА", output)

    def test_red_train_or_train_head_not_ancestor_keeps_old_behaviour(self):
        now = datetime.now(timezone.utc)
        old = self.commit("7" * 40, "old work", now - timedelta(hours=4))
        pr = {"number": 10, "head": {"sha": "train-head"},
              "created_at": (now - timedelta(minutes=5)).isoformat()}
        failed = ([{}], [{"status": "IN_PROGRESS"}], [{"conclusion": "FAILURE"}], [])
        for rollup, ahead in ((failed, {"status": "ahead", "commits": []}),
                              (self.PENDING, {"status": "diverged", "commits": []})):
            result, output = self.check_stuck([old], pr, rollup, ahead=ahead)
            self.assertEqual(result, 1)
            self.assertIn("ИНЦИДЕНТ ПРОЦЕССА", output)


class TrainStepCancellationTest(unittest.TestCase):
    def test_cancelled_checks_are_restarted_while_other_checks_are_queued(self):
        pr = {"number": 197, "head": {"sha": "head"}}
        cancelled = [{"conclusion": "CANCELLED",
                      "detailsUrl": "https://github.com/o/r/actions/runs/42"}]
        pending = [{"status": "QUEUED"}]
        with mock.patch.object(train, "train_pr", return_value=pr), \
                mock.patch.object(train, "rollup", return_value=(pending + cancelled,
                                                                    pending, [], cancelled)), \
                mock.patch.object(train, "rerun") as rerun:
            self.assertEqual(train.train_step("o/r", "sign"), 0)
        rerun.assert_called_once_with(cancelled)


class EjectConflictDiagnosticsTest(unittest.TestCase):
    def test_revert_conflict_preserves_error_and_paths_without_mutating_refs(self):
        sha = "db720328" + "a" * 32
        conflict = _proc(1, "", "CONFLICT (modify/delete): internal/app/actions_table.go\n"
                                  "error: could not revert " + sha[:7])
        paths = _proc(0, "internal/app/actions_table.go\ninternal/panel/frame.go\n")
        calls = []

        def run(*cmd, **kwargs):
            calls.append((cmd, kwargs))
            if cmd[:2] == ("git", "clone"):
                return _proc()
            if cmd[:2] == ("git", "revert"):
                return conflict
            if cmd[:2] == ("git", "diff"):
                return paths
            self.fail(f"unexpected command after failed revert: {cmd}")

        output = io.StringIO()
        with mock.patch.object(train, "train_pr", return_value={"number": 7}), \
                mock.patch.object(train, "run", side_effect=run), \
                mock.patch.object(train, "close_train") as close_train, \
                contextlib.redirect_stdout(output):
            self.assertEqual(train.eject("o/r", [sha], "failed check"), 1)

        message = output.getvalue()
        self.assertIn(conflict.stderr, message)
        self.assertIn("internal/app/actions_table.go", message)
        self.assertIn("internal/panel/frame.go", message)
        self.assertIn("Удалённые refs staging и поезда не изменены (push не выполнялся)", message)
        self.assertEqual([cmd[0][1] for cmd in calls if cmd[0][:2] == ("git", "revert")], ["revert"])
        self.assertFalse(any(cmd[:2] == ("git", "push") for cmd, _ in calls))
        close_train.assert_not_called()


class EjectStagingRevertTrailerTest(unittest.TestCase):
    """04-11-2026 unxed/f4#2263 и #2264: откат от eject не нёс Staging-Revert:, blocks_cut его не видел,
    и поезд резался до откатанного коммита (quick на откате ещё шёл) и вёз его снова."""

    def test_eject_commit_carries_staging_revert_trailer_that_blocks_cut(self):
        sha = "90307a13" + "b" * 32
        amended = []

        def run(*cmd, **kwargs):
            if cmd[:2] == ("git", "log"):
                return _proc(0, 'Revert "x"\n\nThis reverts commit ' + sha + ".\n")
            if cmd[:3] == ("git", "commit", "-q"):
                amended.append(cmd[-1] if cmd[-2] == "-m" else cmd[-3])
            return _proc()

        pr = {"number": 7, "html_url": "https://github.com/o/r/pull/7"}
        with mock.patch.object(train, "train_pr", return_value=pr), \
                mock.patch.object(train, "run", side_effect=run), \
                mock.patch.object(train, "close_train"), \
                contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(train.eject("o/r", [sha], "failed check"), 0)

        self.assertEqual(len(amended), 1)
        self.assertIn("Выкинут из поезда: failed check", amended[0])
        self.assertIn("\nStaging-Revert: https://github.com/o/r/pull/7", amended[0])
        self.assertTrue(train.blocks_cut({"commit": {"message": amended[0]}}))


class HealRerunTest(unittest.TestCase):
    def test_red_staging_rerun_uses_checked_rest_endpoint(self):
        last = {"html_url": "https://github.com/o/r/actions/runs/42",
                "head_sha": "abcdef123", "id": 42, "run_attempt": 1}
        with mock.patch.object(train, "staging_health", return_value=("red", {"last": last})), \
                mock.patch.object(train, "api") as api:
            self.assertEqual(train.heal("o/r"), 0)
        api.assert_called_once_with("repos/o/r/actions/runs/42/rerun-failed-jobs", "-X", "POST")


class RerunRaceTest(unittest.TestCase):
    def test_already_running_is_not_an_error(self):
        err = SystemExit("gh api repos/o/r/actions/runs/7/rerun-failed-jobs -X POST: "
                         "gh: This workflow is already running (HTTP 403)")
        with mock.patch.object(train, "api", side_effect=err) as api:
            train.rerun_failed_jobs("o/r", 7)
        api.assert_called_once_with("repos/o/r/actions/runs/7/rerun-failed-jobs", "-X", "POST")

    def test_other_errors_still_stop_tick(self):
        with mock.patch.object(train, "api", side_effect=SystemExit("gh: Not Found (HTTP 404)")):
            with self.assertRaises(SystemExit):
                train.rerun_failed_jobs("o/r", 7)


class DispatchFormatWarnTest(unittest.TestCase):
    """14-10-2026: 5b329822 превратил захваты dn в строки формата CI.md; dispatch-lint упал один раз,
    следующие пуши зелёные (гейт видит только добавленные строки) — health/tick-all должны это видеть."""
    CI_LINE = ("14-10-2026 06:26:30 Лунобот-1 (node 801452e4fd3b9a26f8e6f02c; LNX), тикет "
               "https://github.com/unxed/dn/issues/36, PR [#45](https://github.com/unxed/dn/pull/45), "
               "коммит `0fe1a68`\n")
    STALE_OK = ("01-01-2026 00:00:00 Я Лунобот-1 (node 801452e4fd3b9a26f8e6f02c; LNX) взял "
                "https://github.com/unxed/dn/issues/7 [land]\n")

    def run_warn(self, files):
        import os
        import tempfile
        with tempfile.TemporaryDirectory() as root:
            for name, text in files.items():
                os.makedirs(os.path.join(root, "projects", name))
                with open(os.path.join(root, "projects", name, "DISPATCH.md"), "w", encoding="utf-8") as f:
                    f.write(text)
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                train.dispatch_format_warn(root)
            return out.getvalue()

    def test_ci_md_line_in_dispatch_warns(self):
        out = self.run_warn({"dn": "# DISPATCH\n\n" + self.CI_LINE, "f4": "# DISPATCH\n"})
        self.assertIn("ПРЕДУПРЕЖДЕНИЕ: DISPATCH.md dn: формат", out)
        self.assertNotIn("DISPATCH.md f4", out)

    def test_stale_but_well_formed_claim_is_silent(self):
        self.assertEqual(self.run_warn({"dn": "# DISPATCH\n\n" + self.STALE_OK}), "")

    def test_health_warns_without_changing_rc(self):
        with mock.patch.object(train, "staging_health", return_value=("green", {"last": None})), \
                mock.patch.object(train, "stuck", return_value=0), \
                mock.patch.object(train, "main_ci", return_value=0), \
                mock.patch.object(train, "transit_warn"), \
                mock.patch.object(train, "dispatch_format_warn") as warn, \
                contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(train.health("o/r"), 0)
        warn.assert_called_once_with()


class CancelRunTest(unittest.TestCase):
    def test_cancel_uses_rest_endpoint(self):
        with mock.patch.object(train, "api") as api:
            train.cancel_run("o/r", 42)
        api.assert_called_once_with("repos/o/r/actions/runs/42/cancel", "-X", "POST")

    def test_completed_run_race_is_not_a_tick_failure(self):
        error = SystemExit("gh api: Cannot cancel a workflow run that is completed. (HTTP 409)")
        with mock.patch.object(train, "api", side_effect=error), \
                contextlib.redirect_stdout(io.StringIO()) as output:
            self.assertIsNone(train.cancel_run("o/r", 42))
        self.assertIn("#42 уже завершён", output.getvalue())

    def test_unexpected_cancel_error_still_fails(self):
        error = SystemExit("gh api: Resource not accessible by integration (HTTP 403)")
        with mock.patch.object(train, "api", side_effect=error):
            with self.assertRaises(SystemExit):
                train.cancel_run("o/r", 42)


class BisectDispatchTest(unittest.TestCase):
    COMMITS = [{"sha": "a" * 40}, {"sha": "b" * 40}]
    PR = {"number": 7, "base": {"sha": "c" * 40}}

    def test_workflow_cli_failure_falls_back_to_checked_rest_dispatch(self):
        def run(*args, **kwargs):
            if args[0:3] == ("gh", "workflow", "run"):
                return subprocess.CompletedProcess(args, 1, "", "GraphQL unavailable")
            return subprocess.CompletedProcess(args, 0, "", "")

        with mock.patch.object(train, "train_commits", return_value=self.COMMITS), \
                mock.patch.object(train, "api"), \
                mock.patch.object(train, "sandbox_cmd", return_value="go test ./..."), \
                mock.patch.object(train, "run", side_effect=run) as mocked_run:
            self.assertIsNone(train.bisect("o/r", self.PR, "ubuntu-latest", "go test ./...",
                                           good=-1, bad=0))

        fallbacks = [call.args for call in mocked_run.call_args_list
                     if call.args[0:3] == ("gh", "api", "-X")]
        self.assertEqual(len(fallbacks), 2)
        self.assertEqual(fallbacks[0], (
            "gh", "api", "-X", "POST", "repos/o/r/actions/workflows/sandbox.yml/dispatches",
            "-f", "ref=bisect/7/base-ccccccccc", "-f", "inputs[os]=ubuntu-latest",
            "-f", "inputs[command]=go test ./..."))

    def test_failed_rest_dispatch_is_reported(self):
        def run(*args, **kwargs):
            return subprocess.CompletedProcess(args, 1, "", "HTTP 403")

        with mock.patch.object(train, "train_commits", return_value=self.COMMITS), \
                mock.patch.object(train, "api"), \
                mock.patch.object(train, "sandbox_cmd", return_value="go test ./..."), \
                mock.patch.object(train, "run", side_effect=run):
            with self.assertRaisesRegex(SystemExit, "не удалось запустить sandbox.yml.*HTTP 403"):
                train.bisect("o/r", self.PR, "ubuntu-latest", "go test ./...",
                             good=-1, bad=0)


class NightlyTryNoteTest(unittest.TestCase):
    """nightly_try_note: the reminder for the one who posts «Пробуйте!» exists only for projects
    that ship builds through the floating nightly release (unxed/f4#1758, 17-10-2026)."""

    def test_project_with_nightly_gets_the_note_with_the_release_link(self):
        note = train.nightly_try_note("unxed/f4")
        self.assertIn("https://github.com/unxed/f4/releases/tag/nightly", note)
        self.assertIn("Пробуйте!", note)

    def test_project_without_nightly_gets_no_note(self):
        self.assertEqual(train.nightly_try_note("unxed/vtui"), "")


class NightlyStaleTest(unittest.TestCase):
    """nightly_is_stale / should_cancel_main_run: the main run after a fast-forward is kept
    only while the floating nightly of a project that has one is old (or unknown)."""

    def _release(self, hours_old):
        when = train.datetime.now(train.timezone.utc) - train.timedelta(hours=hours_old)
        return {"published_at": when.strftime("%Y-%m-%dT%H:%M:%SZ")}

    def test_project_without_nightly_is_never_stale_and_api_is_not_called(self):
        with mock.patch.object(train, "api") as api:
            self.assertFalse(train.nightly_is_stale("unxed/vtui"))
        api.assert_not_called()

    def test_fresh_nightly_is_not_stale(self):
        with mock.patch.object(train, "api", return_value=self._release(1)):
            self.assertFalse(train.nightly_is_stale("unxed/f4"))

    def test_old_nightly_is_stale(self):
        with mock.patch.object(train, "api", return_value=self._release(train.NIGHTLY_MAX_AGE_H + 1)):
            self.assertTrue(train.nightly_is_stale("unxed/f4"))

    def test_z_suffix_timestamp_is_parsed(self):
        rel = {"published_at": "2020-01-01T00:00:00Z"}
        with mock.patch.object(train, "api", return_value=rel):
            self.assertTrue(train.nightly_is_stale("unxed/f4"))

    def test_404_body_none_and_broken_answers_are_stale_not_a_crash(self):
        for answer in ({"message": "Not Found", "status": "404"}, None, {"published_at": "not a date"}, []):
            with mock.patch.object(train, "api", return_value=answer):
                self.assertTrue(train.nightly_is_stale("unxed/f4"), answer)

    def test_gh_failure_exits_are_caught(self):
        # api() -> run(check=True) ends in sys.exit(); tick must survive it right after the merge.
        with mock.patch.object(train, "api", side_effect=SystemExit("gh api: 502")):
            self.assertTrue(train.nightly_is_stale("unxed/f4"))
        with mock.patch.object(train, "api", side_effect=RuntimeError("boom")):
            self.assertTrue(train.nightly_is_stale("unxed/f4"))

    def test_api_is_called_without_check(self):
        with mock.patch.object(train, "api", return_value=self._release(1)) as api:
            train.nightly_is_stale("unxed/f4")
        self.assertEqual(api.call_args.kwargs.get("check"), False)

    def test_preserved_repo_never_cancels_and_does_not_ask_about_nightly(self):
        with mock.patch.object(train, "nightly_is_stale") as stale:
            self.assertFalse(train.should_cancel_main_run("unxed/vtui"))
        stale.assert_not_called()

    def test_f4_cancels_only_while_nightly_is_fresh(self):
        with mock.patch.object(train, "nightly_is_stale", return_value=True):
            self.assertFalse(train.should_cancel_main_run("unxed/f4"))
        with mock.patch.object(train, "nightly_is_stale", return_value=False):
            self.assertTrue(train.should_cancel_main_run("unxed/f4"))

    def test_other_project_cancels_as_before(self):
        self.assertTrue(train.should_cancel_main_run("unxed/tar"))


    def test_naive_timestamp_is_taken_as_utc(self):
        naive_old = {"published_at": "2020-01-01T00:00:00"}
        naive_fresh = {"published_at": train.datetime.now(train.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S")}
        with mock.patch.object(train, "api", return_value=naive_old):
            self.assertTrue(train.nightly_is_stale("unxed/f4"))
        with mock.patch.object(train, "api", return_value=naive_fresh):
            self.assertFalse(train.nightly_is_stale("unxed/f4"))


class MainPushRunsTest(unittest.TestCase):
    def test_only_unfinished_push_runs_are_returned(self):
        resp = {"workflow_runs": [
            {"id": 1, "event": "push", "status": "in_progress"},
            {"id": 2, "event": "push", "status": "completed"},
            {"id": 3, "event": "pull_request", "status": "queued"},
        ]}
        with mock.patch.object(train, "api", return_value=resp):
            self.assertEqual([r["id"] for r in train.main_push_runs_in_progress("o/r", "abc")], [1])

    def test_gh_failure_and_broken_answers_give_nothing_to_cancel(self):
        for side in (SystemExit("gh api: 502"), RuntimeError("boom")):
            with mock.patch.object(train, "api", side_effect=side):
                self.assertEqual(train.main_push_runs_in_progress("o/r", "abc"), [])
        for answer in (None, {"message": "Not Found"}, []):
            with mock.patch.object(train, "api", return_value=answer):
                self.assertEqual(train.main_push_runs_in_progress("o/r", "abc"), [])

    def test_api_is_called_without_check(self):
        with mock.patch.object(train, "api", return_value={"workflow_runs": []}) as api:
            train.main_push_runs_in_progress("o/r", "abc")
        self.assertEqual(api.call_args.kwargs.get("check"), False)

class MergeCoveredTest(unittest.TestCase):
    """Слияние main в staging без кода сверх зелёного первого родителя покрыто его quick
    (20-10-2026 vtui: 274822fea «Merge main into lunobot/staging» поверх зелёного 2d86accf9)."""

    RUNS = [{"conclusion": "success", "head_sha": "p1", "html_url": "u", "created_at": "t"}]

    def fake_api(self, parents, files):
        def api(path, *args, check=True):
            if "/commits/" in path:
                return {"parents": [{"sha": p} for p in parents]}
            if "/compare/p1...tip" in path:
                return {"files": [{"filename": f} for f in files]}
            if "quick.yml/runs" in path:
                return {"workflow_runs": self.RUNS}
            return {}
        return api

    def covered(self, parents, files, runs=None):
        with mock.patch.object(train, "api", self.fake_api(parents, files)):
            return train.merge_covered("o/r", "tip", runs)

    def test_empty_merge_over_green_parent_is_covered(self):
        got = self.covered(["p1", "m"], [], self.RUNS)
        self.assertEqual(got["head_sha"], "tip")
        self.assertEqual(got["html_url"], "u")

    def test_doc_only_merge_is_covered_and_runs_are_fetched(self):
        self.assertIsNotNone(self.covered(["p1", "m"], ["README.md", "docs/a.txt"]))

    def test_code_in_merge_is_not_covered(self):
        self.assertIsNone(self.covered(["p1", "m"], ["main.go"], self.RUNS))

    def test_plain_commit_is_not_covered(self):
        self.assertIsNone(self.covered(["p1"], [], self.RUNS))

    def test_red_parent_is_not_covered(self):
        red = [dict(self.RUNS[0], conclusion="failure")]
        self.assertIsNone(self.covered(["p1", "m"], [], red))

    def test_pick_green_takes_covered_merge_tip(self):
        def compare(repo, base, head):
            return {"ahead_by": 2, "behind_by": 0 if head == "tip" else 4, "status": "ahead"}
        with mock.patch.object(train, "api", self.fake_api(["p1", "m"], [])), \
                mock.patch.object(train, "compare", side_effect=compare):
            got = train.pick_green("o/r", "main", "tip", self.RUNS)
        self.assertEqual(got["head_sha"], "tip")

    def test_pick_green_skips_covered_merge_tip_with_own_red_run(self):
        def compare(repo, base, head):
            return {"ahead_by": 2, "behind_by": 0 if head == "tip" else 4, "status": "ahead"}
        runs = [{"conclusion": "failure", "head_sha": "tip", "html_url": "r", "created_at": "t2"},
                *self.RUNS]
        with mock.patch.object(train, "api", self.fake_api(["p1", "m"], [])), \
                mock.patch.object(train, "compare", side_effect=compare):
            self.assertIsNone(train.pick_green("o/r", "main", "tip", runs))


class EnsureQuickOnTipTest(unittest.TestCase):
    def tip(self, minutes):
        when = (datetime.now(timezone.utc) - timedelta(minutes=minutes)).strftime("%Y-%m-%dT%H:%M:%SZ")
        return {"commit": {"sha": "a" * 40, "commit": {"committer": {"date": when}}}}

    def run_tick(self, tip, total, ahead=1, rc=0, files=None):
        dispatched = []

        def fake_api(path, *args, check=True):
            if path.endswith(f"branches/{train.STAGING}"):
                return tip
            if "/compare/" in path:
                return {"ahead_by": ahead} if files is None else {"ahead_by": ahead, "files": files}
            if "quick.yml/runs" in path:
                return {"total_count": total}
            return {}

        def fake_run(*cmd, check=True, cwd=None):
            dispatched.append(cmd)
            return subprocess.CompletedProcess(cmd, rc, "", "HTTP 422: Workflow does not have 'workflow_dispatch' trigger" if rc else "")

        out = io.StringIO()
        with mock.patch.object(train, "api", fake_api), mock.patch.object(train, "run", fake_run), \
                contextlib.redirect_stdout(out):
            train.ensure_quick_on_tip("o/r")
        self.out = out.getvalue()
        return [c for c in dispatched if any("dispatches" in a for a in c)]

    def test_old_tip_without_runs_gets_quick_dispatched(self):
        dispatched = self.run_tick(self.tip(30), 0)
        self.assertEqual(len(dispatched), 1)
        self.assertIn(f"ref={train.STAGING}", dispatched[0])
        self.assertIn("запустил quick вручную", self.out)

    def test_fresh_tip_is_left_to_the_push_trigger(self):
        self.assertEqual(self.run_tick(self.tip(2), 0), [])

    def test_error_body_instead_of_the_branch_is_skipped(self):
        # 14-10-2026: gh api вернул тело ошибки, и tick-all упал с KeyError: 'commit'.
        self.assertEqual(self.run_tick({"message": "API rate limit exceeded"}, 0), [])
        self.assertIn("не прочитана", self.out)

    def test_tip_with_a_run_is_left_alone(self):
        self.assertEqual(self.run_tick(self.tip(60), 1), [])

    def test_staging_with_nothing_beyond_main_needs_no_quick(self):
        self.assertEqual(self.run_tick(self.tip(600), 0, ahead=0), [])
        self.assertEqual(self.out, "")

    def test_empty_merge_of_main_needs_no_quick(self):
        # слияние main в staging без правок: ahead_by > 0, но diff пуст
        self.assertEqual(self.run_tick(self.tip(600), 0, ahead=1, files=[]), [])
        self.assertEqual(self.out, "")

    def test_ahead_with_changed_files_still_gets_quick(self):
        self.assertEqual(len(self.run_tick(self.tip(600), 0, ahead=1, files=[{"filename": "a.go"}])), 1)

    def test_a_refused_dispatch_is_not_reported_as_started(self):
        self.assertEqual(len(self.run_tick(self.tip(30), 0, rc=1)), 1)
        self.assertNotIn("запустил quick вручную", self.out)
        self.assertIn("НЕ вышло", self.out)
        self.assertIn("workflow_dispatch", self.out)


class SummariesTest(unittest.TestCase):
    """Тело PR поезда: под номером тикета очень короткая сводка проблемы и исправления."""

    @staticmethod
    def commit(message, parents=1):
        return {"commit": {"message": message}, "parents": [{}] * parents}

    def test_problem_and_fix_sections_are_used(self):
        msg = ("fix(menu): long subject line that must not be shown\n\nbody text\n\n"
               "Проблема: курсор тормозит в большой папке\n"
               "Исправление: меню опрашивается не на каждый кадр\n\n"
               "Touch: unxed/f4#1832\n\nПроверить:\nпройдитесь по папке\n")
        got = train.summaries("unxed/f4", [self.commit(msg)])
        self.assertEqual(got, {"unxed/f4#1832": {
            "problem": ["курсор тормозит в большой папке"],
            "fix": ["меню опрашивается не на каждый кадр"]}})

    def test_without_sections_the_subject_is_the_fix(self):
        got = train.summaries("unxed/f4", [self.commit("fix(x): short subject\n\nTouch: #5\n")])
        self.assertEqual(got["unxed/f4#5"], {"problem": [], "fix": ["fix(x): short subject"]})

    def test_repeats_are_dropped_and_long_text_is_cut(self):
        long_fix = "а" * 500
        msgs = [self.commit(f"s\n\nПроблема: одна\nИсправление: {long_fix}\n\nTouch: #7\n")] * 2
        got = train.summaries("unxed/f4", msgs)["unxed/f4#7"]
        self.assertEqual(got["problem"], ["одна"])
        self.assertEqual(len(got["fix"]), 1)
        self.assertLessEqual(len(got["fix"][0]), train.SUMMARY_LEN)

    def test_merge_commits_and_commits_without_a_trailer_are_skipped(self):
        got = train.summaries("unxed/f4", [self.commit("Merge\n\nTouch: #1\n", parents=2),
                                           self.commit("no trailer here\n")])
        self.assertEqual(got, {})


class MainCancelledRunTest(unittest.TestCase):
    def _fake_api(self, attempt, calls):
        def api(path, *args, check=True):
            calls.append((path, args))
            if path.endswith("/branches/main"):
                return {"commit": {"sha": "abc123def"}}
            if "actions/runs?" in path:
                return {"workflow_runs": [{"id": 7, "name": "CI", "status": "completed",
                                           "conclusion": "cancelled", "run_attempt": attempt,
                                           "created_at": "2026-10-09T19:29:03Z",
                                           "html_url": "https://example/runs/7"}]}
            return {}
        return api

    def test_cancelled_main_run_is_rerun_once(self):
        calls = []
        with mock.patch.object(train, "api", side_effect=self._fake_api(1, calls)):
            self.assertEqual(train.main_ci("o/r"), 0)
        self.assertIn(("repos/o/r/actions/runs/7/rerun", ("-X", "POST")), calls)

    def _merge_api(self, calls, parent_trees=("T", "X"), parent_runs=None, merge_tree="T", parents=("p1", "p2")):
        base = self._fake_api(1, calls)
        parent_runs = parent_runs if parent_runs is not None else [
            {"name": "CI", "status": "completed", "conclusion": "success"},
            {"name": "quick", "status": "completed", "conclusion": "failure"}]

        def api(path, *args, check=True):
            if path == "repos/o/r/commits/abc123def":
                return {"commit": {"tree": {"sha": merge_tree}}, "parents": [{"sha": s} for s in parents]}
            if path == "repos/o/r/commits/p1":
                return {"commit": {"tree": {"sha": parent_trees[0]}}, "parents": []}
            if path == "repos/o/r/commits/p2":
                return {"commit": {"tree": {"sha": parent_trees[1]}}, "parents": []}
            if path.startswith("repos/o/r/actions/runs?head_sha=p"):
                calls.append((path, args))
                return {"workflow_runs": parent_runs}
            return base(path, *args, check=check)
        return api

    def _run_merge(self, **kw):
        calls = []
        with mock.patch.object(train, "api", side_effect=self._merge_api(calls, **kw)), \
                mock.patch("builtins.print") as pr:
            rc = train.main_ci("o/r")
        reran = any(p.endswith("/rerun") for p, _ in calls)
        return rc, reran, [str(c.args[0]) for c in pr.call_args_list]

    def test_cancelled_merge_commit_with_green_parent_tree_is_not_rerun(self):
        rc, reran, out = self._run_merge()
        self.assertEqual(rc, 0)
        self.assertFalse(reran)
        self.assertIn("main abc123def: прогон отменён, но дерево совпадает с зелёным p1 — повтор не нужен", out)

    def test_cancelled_merge_commit_second_parent_green(self):
        rc, reran, _ = self._run_merge(parent_trees=("X", "T"))
        self.assertEqual(rc, 0)
        self.assertFalse(reran)

    def test_cancelled_merge_commit_tree_differs_is_rerun(self):
        _, reran, _ = self._run_merge(merge_tree="OTHER")
        self.assertTrue(reran)

    def test_cancelled_merge_commit_parent_not_green_is_rerun(self):
        for runs in ([], [{"name": "CI", "status": "completed", "conclusion": "failure"}],
                     [{"name": "CI", "status": "in_progress", "conclusion": None}],
                     [{"name": "CI", "status": "completed", "conclusion": "success"},
                      {"name": "CI", "status": "completed", "conclusion": "cancelled"}],
                     [{"name": "CI", "status": "completed", "conclusion": "skipped"}],
                     [{"name": "quick", "status": "completed", "conclusion": "success"}]):
            with self.subTest(runs=runs):
                _, reran, _ = self._run_merge(parent_runs=runs)
                self.assertTrue(reran)

    def test_cancelled_non_merge_commit_is_rerun(self):
        _, reran, _ = self._run_merge(parents=("p1",))
        self.assertTrue(reran)

    def test_cancelled_merge_commit_api_error_is_rerun(self):
        calls = []
        merge_api = self._merge_api(calls)

        def broken(path, *args, check=True):
            if path.startswith("repos/o/r/commits/"):
                return {"message": "Server Error"}
            return merge_api(path, *args, check=check)
        with mock.patch.object(train, "api", side_effect=broken):
            self.assertEqual(train.main_ci("o/r"), 0)
        self.assertTrue(any(p.endswith("/rerun") for p, _ in calls))

    def _run_ff(self, head_runs):
        calls = []
        base = self._fake_api(1, calls)

        def api(path, *args, check=True):
            if path == "repos/o/r/actions/runs?head_sha=abc123def&per_page=100":
                calls.append((path, args))
                return {"workflow_runs": head_runs}
            if path == "repos/o/r/commits/abc123def":
                return {"commit": {"tree": {"sha": "T"}}, "parents": [{"sha": "p1"}]}
            return base(path, *args, check=check)
        with mock.patch.object(train, "api", side_effect=api), mock.patch("builtins.print") as pr:
            rc = train.main_ci("o/r")
        reran = any(p.endswith("/rerun") for p, _ in calls)
        return rc, reran, [str(c.args[0]) for c in pr.call_args_list]

    def test_cancelled_fast_forward_with_green_pull_request_run_is_not_rerun(self):
        rc, reran, out = self._run_ff([
            {"name": "CI", "event": "push", "status": "completed", "conclusion": "cancelled"},
            {"name": "CI", "event": "pull_request", "status": "completed", "conclusion": "success"},
            {"name": "quick", "event": "push", "status": "completed", "conclusion": "failure"},
            {"name": "mojibake-guard", "event": "issue_comment", "status": "completed",
             "conclusion": "failure"}])
        self.assertEqual(rc, 0)
        self.assertFalse(reran)
        self.assertIn("main abc123def: прогон отменён, но полная матрица на этом sha уже зелёная в PR — "
                      "повтор не нужен", out)

    def test_cancelled_fast_forward_without_green_pull_request_run_is_rerun(self):
        push = {"name": "CI", "event": "push", "status": "completed", "conclusion": "cancelled"}
        for pr_runs in ([],
                        [{"name": "CI", "event": "pull_request", "status": "completed", "conclusion": "failure"}],
                        [{"name": "CI", "event": "pull_request", "status": "in_progress", "conclusion": None}],
                        [{"name": "CI", "event": "pull_request", "status": "completed", "conclusion": "success"},
                         {"name": "guard", "event": "pull_request", "status": "completed",
                          "conclusion": "cancelled"}],
                        [{"name": "CI", "event": "pull_request", "status": "completed", "conclusion": "skipped"}],
                        [{"name": "quick", "event": "pull_request", "status": "completed",
                          "conclusion": "success"}]):
            with self.subTest(runs=pr_runs):
                _, reran, _ = self._run_ff([push] + pr_runs)
                self.assertTrue(reran)

    def test_cancelled_fast_forward_api_error_is_rerun(self):
        _, reran, _ = self._run_ff(None)
        self.assertTrue(reran)

    def test_cancelled_again_is_not_rerun_forever(self):
        calls = []
        with mock.patch.object(train, "api", side_effect=self._fake_api(2, calls)):
            train.main_ci("o/r")
        self.assertFalse(any(p.endswith("/rerun") for p, _ in calls))



class MainRedRunRerunTest(unittest.TestCase):
    def _fake_api(self, attempt, failed_jobs, calls):
        def api(path, *args, check=True):
            calls.append((path, args))
            if path.endswith("/branches/main"):
                return {"commit": {"sha": "abc123def"}}
            if "actions/runs?" in path:
                return {"workflow_runs": [{"id": 9, "name": "CI", "status": "completed",
                                           "conclusion": "failure", "run_attempt": attempt,
                                           "created_at": "2026-10-14T13:40:24Z",
                                           "html_url": "https://example/runs/9"}]}
            if path.endswith("/jobs?per_page=100"):
                return {"jobs": [{"name": f"job{i}", "conclusion": "failure"} for i in range(failed_jobs)]
                        + [{"name": "ok", "conclusion": "success"}]}
            return {}
        return api

    def test_single_failed_job_is_rerun_once(self):
        calls = []
        with mock.patch.object(train, "api", side_effect=self._fake_api(1, 1, calls)):
            self.assertEqual(train.main_ci("o/r"), 0)
        self.assertIn(("repos/o/r/actions/runs/9/rerun-failed-jobs", ("-X", "POST")), calls)

    def test_many_failed_jobs_stay_red(self):
        calls = []
        with mock.patch.object(train, "api", side_effect=self._fake_api(1, 5, calls)):
            self.assertEqual(train.main_ci("o/r"), 1)
        self.assertFalse(any(p.endswith("/rerun-failed-jobs") for p, _ in calls))

    def test_running_matrix_with_one_failed_job_waits(self):
        calls = []
        api = self._fake_api(1, 1, calls)

        def running(path, *args, check=True):
            out = api(path, *args, check=check)
            if out and "workflow_runs" in out:
                out["workflow_runs"][0].update(status="in_progress", conclusion=None)
            return out
        with mock.patch.object(train, "api", side_effect=running):
            self.assertEqual(train.main_ci("o/r"), 0)
        self.assertFalse(any(p.endswith("/rerun-failed-jobs") for p, _ in calls))

    def test_running_retry_with_failed_job_waits_for_retry_result(self):
        calls = []
        api = self._fake_api(2, 1, calls)

        def running(path, *args, check=True):
            out = api(path, *args, check=check)
            if out and "workflow_runs" in out:
                out["workflow_runs"][0].update(status="in_progress", conclusion=None)
            return out
        with mock.patch.object(train, "api", side_effect=running):
            self.assertEqual(train.main_ci("o/r"), 0)
        self.assertFalse(any(p.endswith("/rerun-failed-jobs") for p, _ in calls))

    def test_running_matrix_with_many_failed_jobs_is_red(self):
        calls = []
        api = self._fake_api(1, 5, calls)

        def running(path, *args, check=True):
            out = api(path, *args, check=check)
            if out and "workflow_runs" in out:
                out["workflow_runs"][0].update(status="in_progress", conclusion=None)
            return out
        with mock.patch.object(train, "api", side_effect=running):
            self.assertEqual(train.main_ci("o/r"), 1)

    def test_red_after_rerun_stays_red(self):
        calls = []
        with mock.patch.object(train, "api", side_effect=self._fake_api(2, 1, calls)):
            self.assertEqual(train.main_ci("o/r"), 1)
        self.assertFalse(any(p.endswith("/rerun-failed-jobs") for p, _ in calls))


class RollupRestRerunTest(unittest.TestCase):
    def test_terminal_conclusion_wins_over_stale_in_progress_status(self):
        output = ('{"statusCheckRollup":[{"name":"vendorHash matches go.mod/go.sum",'
                  '"status":"IN_PROGRESS","conclusion":"SUCCESS"}]}')
        with mock.patch.object(train, "run", return_value=_proc(0, output)):
            checks, pending, failed, cancelled = train.rollup("o/r", 5)
        self.assertEqual(checks[0]["name"], "vendorHash matches go.mod/go.sum")
        self.assertEqual(pending, [])
        self.assertEqual(failed, [])
        self.assertEqual(cancelled, [])

    def test_terminal_failure_with_stale_in_progress_status_is_failed_not_pending(self):
        output = ('{"statusCheckRollup":[{"name":"check",'
                  '"status":"IN_PROGRESS","conclusion":"FAILURE"}]}')
        with mock.patch.object(train, "run", return_value=_proc(0, output)):
            checks, pending, failed, cancelled = train.rollup("o/r", 5)
        self.assertEqual(pending, [])
        self.assertEqual(failed, [checks[0]])

    def test_failed_check_from_rest_can_be_rerun(self):
        def api(path, *args, check=True):
            if path.endswith("/pulls/5"):
                return {"head": {"sha": "abc"}}
            if "check-runs" in path:
                return {"check_runs": [{"name": "Race (shard 3)", "status": "completed",
                                        "conclusion": "failure",
                                        "details_url": "https://github.com/o/r/actions/runs/42/job/7"}]}
            if path.endswith("/status"):
                return {"statuses": []}
            return {}
        with mock.patch.object(train, "api", side_effect=api):
            checks = train.rollup_rest("o/r", 5)
        posted = []
        with mock.patch.object(train, "api", side_effect=lambda p, *a, check=True: posted.append((p, a, check))):
            train.rerun(checks)
        self.assertEqual(posted, [("repos/o/r/actions/runs/42/rerun-failed-jobs", ("-X", "POST"), True)])

    def test_runs_of_other_branches_on_the_train_commit_are_not_its_checks(self):
        def api(path, *args, check=True):
            if path.endswith("/pulls/5"):
                return {"head": {"sha": "abc", "ref": "lunobot/train/vtui/x"}}
            if "check-suites" in path:
                return {"check_suites": [{"id": 1, "head_branch": "lunobot/train/vtui/x"},
                                         {"id": 2, "head_branch": "tmp/19d3/golden-fix"}]}
            if "check-runs" in path:
                return {"check_runs": [
                    {"name": "Test (linux)", "status": "completed", "conclusion": "success",
                     "check_suite": {"id": 1}, "details_url": "u1"},
                    {"name": "Sandbox (ubuntu-latest)", "status": "completed", "conclusion": "failure",
                     "check_suite": {"id": 2}, "details_url": "u2"}]}
            if path.endswith("/status"):
                return {"statuses": []}
            return {}
        with mock.patch.object(train, "api", side_effect=api):
            checks = train.rollup_rest("o/r", 5)
        self.assertEqual([c["name"] for c in checks], ["Test (linux)"])

    def test_failed_rerun_request_is_not_silently_ignored(self):
        checks = [{"detailsUrl": "https://github.com/o/r/actions/runs/42/job/7"}]
        with mock.patch.object(train, "api", side_effect=SystemExit("request failed")) as api:
            with self.assertRaisesRegex(SystemExit, "request failed"):
                train.rerun(checks)
        api.assert_called_once_with("repos/o/r/actions/runs/42/rerun-failed-jobs", "-X", "POST")


class QueuedTrainCiTest(unittest.TestCase):
    """Поезд, чей прогон ещё в очереди, не зелёный (21-10-2026, unxed/f4#2128): на его sha уже
    лежали зелёные check-runs quick со staging, а своих check-runs у поезда ещё не было."""
    ROLLUP = ('{"statusCheckRollup":[{"name":"quick","status":"COMPLETED",'
              '"conclusion":"SUCCESS"}]}')

    def fake_api(self, runs):
        def api(path, *args, check=True):
            if path.endswith("/pulls/7"):
                return {"head": {"sha": "dd27884", "ref": "lunobot/train/f4/x"}}
            if "actions/runs" in path:
                return {"workflow_runs": runs}
            return {}
        return api

    def roll(self, runs):
        with mock.patch.object(train, "run", return_value=_proc(0, self.ROLLUP)), \
                mock.patch.object(train, "api", side_effect=self.fake_api(runs)):
            return train.rollup("o/r", 7)

    STAGING_RUN = {"name": "quick", "head_branch": "lunobot/staging", "status": "completed"}

    def test_queued_train_run_is_pending(self):
        runs = [self.STAGING_RUN,
                {"name": "build", "head_branch": "lunobot/train/f4/x", "status": "queued"}]
        checks, pending, failed, cancelled = self.roll(runs)
        self.assertEqual([c["name"] for c in pending], ["build"])

    def test_no_run_of_the_train_branch_is_pending(self):
        checks, pending, failed, cancelled = self.roll([self.STAGING_RUN])
        self.assertEqual(len(pending), 1)

    def test_completed_train_run_is_green(self):
        runs = [self.STAGING_RUN,
                {"name": "build", "head_branch": "lunobot/train/f4/x", "status": "completed"}]
        checks, pending, failed, cancelled = self.roll(runs)
        self.assertEqual((pending, failed, cancelled), ([], [], []))

    def step(self, runs):
        pr = {"number": 7, "head": {"sha": "dd27884", "ref": "lunobot/train/f4/x"}}
        calls = []

        def run(*argv, check=True):
            calls.append(argv)
            if argv[:3] == ("gh", "pr", "view"):
                return _proc(0, self.ROLLUP)
            return _proc(0, "")
        with mock.patch.object(train, "train_pr", return_value=pr), \
                mock.patch.object(train, "run", side_effect=run), \
                mock.patch.object(train, "api", side_effect=self.fake_api(runs)), \
                mock.patch.object(train, "should_cancel_main_run", return_value=False), \
                contextlib.redirect_stdout(io.StringIO()) as out:
            try:
                train.train_step("o/r", "sign")
            except Exception:  # дальше fast-forward этому тесту не важен
                pass
        ff = [a for a in calls if "repos/o/r/git/refs/heads/main" in a]
        return ff, out.getvalue()

    def test_train_step_does_not_fast_forward_a_queued_train(self):
        runs = [self.STAGING_RUN,
                {"name": "build", "head_branch": "lunobot/train/f4/x", "status": "queued"}]
        ff, out = self.step(runs)
        self.assertEqual(ff, [])
        self.assertIn("в пути", out)

    def test_train_step_fast_forwards_a_green_train(self):
        runs = [self.STAGING_RUN,
                {"name": "build", "head_branch": "lunobot/train/f4/x", "status": "completed"}]
        ff, out = self.step(runs)
        self.assertEqual(len(ff), 1)

    def test_train_step_without_checks_is_in_transit(self):
        pr = {"number": 7, "head": {"sha": "s"}}
        with mock.patch.object(train, "train_pr", return_value=pr), \
                mock.patch.object(train, "rollup", return_value=([], [], [], [])), \
                mock.patch.object(train, "run") as run, \
                contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(train.train_step("o/r", "sign"), 0)
        run.assert_not_called()


class ApiErrorBodyTest(unittest.TestCase):
    """Тело ошибки GitHub вместо списка (лимит запросов) не роняет tried_since и transit_warn."""

    error = {"message": "API rate limit exceeded", "documentation_url": "https://docs.github.com"}

    def test_api_list_takes_only_a_list(self):
        with mock.patch.object(train, "api", return_value=self.error):
            self.assertEqual(train.api_list("repos/unxed/f4/commits"), [])
        with mock.patch.object(train, "api", return_value=None):
            self.assertEqual(train.api_list("repos/unxed/f4/commits"), [])
        with mock.patch.object(train, "api", return_value=[{"a": 1}]):
            self.assertEqual(train.api_list("repos/unxed/f4/commits"), [{"a": 1}])

    def test_tried_since_with_an_error_body_is_false(self):
        commits = [{"commit": {"message": "feat: x\n\nTouch: unxed/f4#7\n", "committer": {"date": "2026-10-10T01:00:00Z"}}}]
        with mock.patch.object(train, "api", return_value=self.error):
            self.assertFalse(train.tried_since("unxed/f4", 7, commits))


class MarkCheckingStagingPartTest(unittest.TestCase):
    """16-10-2026, поезд f4 #2006: часть 3 тикета #1998 влита, часть 4 (cba20e7f45, `Touch: #1998`)
    ещё в staging, а tick перевёл #1998 `в пути` → `проверяют`. Теперь такой тикет остаётся `в пути`."""

    REPO = "unxed/f4"
    SIGN = "Лунобот-1 (node 19d368003c6c048e43dbec70; LNX; Claude Sonnet 5.5; субагент)"
    TRIAGE = ("| тикет | приоритет | состояние | комментариев | updatedAt |\n"
              "| 1998 | 3 | в пути | 7 | 2026-10-16T01:00:00Z |\n"
              "| 2001 | 4 | в пути | 2 | 2026-10-16T01:00:00Z |\n")

    def setUp(self):
        import os
        import tempfile
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        origin = os.path.join(self.tmp.name, "origin.git")
        self.clone = os.path.join(self.tmp.name, "acc")
        sh = lambda *a, cwd=None: subprocess.run(a, cwd=cwd, check=True, capture_output=True)
        sh("git", "init", "-q", "--bare", "-b", "main", origin)
        sh("git", "clone", "-q", origin, self.clone)
        self.path = os.path.join(self.clone, "TRIAGE.md")
        with open(self.path, "w", encoding="utf-8") as f:
            f.write(self.TRIAGE)
        for a in (("add", "TRIAGE.md"),
                  ("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "init"),
                  ("push", "-q", "origin", "HEAD:main")):
            sh("git", *a, cwd=self.clone)
        for patch in (mock.patch.object(train, "ACCOUNTING", self.clone),
                      mock.patch.object(train, "triage_path", lambda repo: self.path)):
            patch.start()
            self.addCleanup(patch.stop)

    @staticmethod
    def commit(msg):
        return {"commit": {"message": msg}, "parents": [{}]}

    def mark(self, compare_resp, nums=(1998, 2001), branch_resp=None):
        def fake_api(path, *a, **kw):
            self.assertIs(kw.get("check"), False)  # ошибка API не должна ронять tick
            return compare_resp if "/compare/" in path else branch_resp
        out = io.StringIO()
        with mock.patch.object(train, "api", side_effect=fake_api), contextlib.redirect_stdout(out):
            train.mark_checking(self.REPO, set(nums), self.SIGN, "abc123")
        with open(self.path, encoding="utf-8") as f:
            return out.getvalue(), f.read()

    def test_ticket_with_a_part_in_staging_stays_in_transit(self):
        out, text = self.mark({"commits": [self.commit("fix: part 4\n\nTouch: #1998\n")]})
        self.assertIn("TRIAGE: остаются `в пути` (часть ещё в staging): #1998", out)
        self.assertIn("| 1998 | 3 | в пути |", text)
        self.assertIn("| 2001 | 4 | проверяют |", text)  # остальные тикеты поезда — как раньше
        self.assertIn("проверяют для #2001", out)

    def test_foreign_repo_touch_in_staging_does_not_hold(self):
        _, text = self.mark({"commits": [self.commit("x\n\nTouch: unxed/vtui#1998\n")]})
        self.assertIn("| 1998 | 3 | проверяют |", text)

    def test_all_held_makes_no_commit(self):
        before = subprocess.run(["git", "rev-parse", "HEAD"], cwd=self.clone, capture_output=True, text=True).stdout
        out, text = self.mark({"commits": [self.commit("a\n\nTouch: #1998\n"),
                                           self.commit("b\n\nTouch: #2001\n")]})
        self.assertIn("#1998, #2001", out)
        self.assertEqual(text, self.TRIAGE)
        after = subprocess.run(["git", "rev-parse", "HEAD"], cwd=self.clone, capture_output=True, text=True).stdout
        self.assertEqual(before, after)

    def test_triage_read_closes_file(self):
        import gc
        import warnings

        with warnings.catch_warnings(record=True) as seen:
            warnings.simplefilter("always", ResourceWarning)
            self.mark({"commits": []})
            gc.collect()

        self.assertFalse([warning for warning in seen
                          if issubclass(warning.category, ResourceWarning)])

    def test_empty_staging_marks_all_checking(self):
        out, text = self.mark({"commits": []})
        self.assertNotIn("остаются", out)
        self.assertNotIn("в пути |", text)

    def test_no_staging_branch_behaves_as_before_without_warning(self):
        for msg in ("Not Found", "Branch not found"):  # второй текст — реальный ответ GitHub (16-10-2026)
            with self.subTest(msg=msg):
                self.setUp()
                out, text = self.mark({"message": "Not Found"}, branch_resp={"message": msg})
                self.assertNotIn("ПРЕДУПРЕЖДЕНИЕ", out)
                self.assertNotIn("в пути |", text)

    def test_api_error_warns_and_marks_checking(self):
        for resp in ({"message": "API rate limit exceeded"}, None):
            with self.subTest(resp=resp):
                self.setUp()  # свежий клон для каждого прогона
                out, text = self.mark(resp, branch_resp=resp)
                self.assertIn("ПРЕДУПРЕЖДЕНИЕ", out)
                self.assertIn("| 1998 | 3 | проверяют |", text)
                self.assertIn("| 2001 | 4 | проверяют |", text)

    def test_train_step_passes_the_merged_head(self):
        with mock.patch.object(train, "mark_checking") as mc, \
             mock.patch.object(train, "compare", return_value={"commits": [self.commit("x\n\nTouch: #5\n")]}), \
             mock.patch.object(train, "train_pr", return_value={"number": 9, "head": {"sha": "H", "ref": "t"},
                                                                  "base": {"sha": "B"}}), \
             mock.patch.object(train, "rollup", return_value=([1], [], [], [])), \
             mock.patch.object(train, "run", return_value=_proc()), \
             mock.patch.object(train, "api"), \
             mock.patch.object(train, "should_cancel_main_run", return_value=False), \
             contextlib.redirect_stdout(io.StringIO()):
            train.train_step(self.REPO, self.SIGN)
        mc.assert_called_once_with(self.REPO, {5}, self.SIGN, "H")



class CutMissingStagingMessageTest(unittest.TestCase):
    def test_not_found_is_missing_branch(self):
        msg = train.cut_missing_staging_message("o/r", {"message": "Not Found"})
        self.assertIn("нет ветки", msg)

    def test_empty_or_other_response_is_api_failure(self):
        for resp in (None, {"message": "Server Error"}):
            msg = train.cut_missing_staging_message("o/r", resp)
            self.assertNotIn("нет ветки", msg)
            self.assertIn("ошибка API", msg)

if __name__ == "__main__":
    unittest.main()


class TriedSinceTest(unittest.TestCase):
    """Тикет из нескольких частей: «Пробуйте!» после его последнего коммита в main снимает предупреждение."""

    commits = [{"commit": {"message": "feat: x\n\nTouch: unxed/f4#7\n", "committer": {"date": "2026-10-10T01:00:00Z"}}}]

    def check(self, comments):
        with mock.patch.object(train, "api", return_value=comments):
            return train.tried_since("unxed/f4", 7, self.commits)

    def test_try_after_the_commit_counts(self):
        self.assertTrue(self.check([{"body": "Пробуйте! всё", "created_at": "2026-10-10T02:00:00Z"}]))

    def test_lowercase_try_after_the_commit_counts(self):
        self.assertTrue(self.check([{"body": "Привет, попробуйте! изменение", "created_at": "2026-10-10T02:00:00Z"}]))

    def test_lowercase_try_from_real_ticket_counts(self):
        # unxed/f4#1898, 13-10-2026: «@nz256, пробуйте! …» — ложное «нет «Пробуйте!»» в tick-all.
        self.assertTrue(self.check([{"body": "@nz256, пробуйте! Исправление в main", "created_at": "2026-10-10T02:00:00Z"}]))
        self.assertTrue(self.check([{"body": "ПРОБУЙТЕ! всё", "created_at": "2026-10-10T02:00:00Z"}]))

    def test_try_without_exclamation_does_not_count(self):
        self.assertFalse(self.check([{"body": "пробуйте позже", "created_at": "2026-10-10T02:00:00Z"}]))

    def test_other_comments_do_not(self):
        self.assertFalse(self.check([{"body": "спасибо", "created_at": "2026-10-10T02:00:00Z"}]))
        self.assertFalse(self.check(None))

    def test_ticket_without_commits_is_not_tried(self):
        with mock.patch.object(train, "api", return_value=[{"body": "Пробуйте!", "created_at": "2026-10-10T02:00:00Z"}]):
            self.assertFalse(train.tried_since("unxed/f4", 8, self.commits))


class TransitWarnRevertTest(unittest.TestCase):
    def test_reverted_touch_does_not_warn_as_landed(self):
        import os
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "TRIAGE.md")
            with open(path, "w", encoding="utf-8") as f:
                f.write("| 1931 | 3 | в пути | 12 | 2026-10-19T14:00:00Z |\n")
            commits = [
                {"sha": "71c1a4fd2c0aca06237c491fa9c530216a9f19dc",
                 "commit": {"message": "Show milliseconds\n\nTouch: #1931"}},
                {"sha": "6c11081c94dbcb39ecb491bb08da95e773b8a1b1",
                 "commit": {"message": "Revert \"Show milliseconds\"\n\n"
                                     "This reverts commit 71c1a4fd2c0aca06237c491fa9c530216a9f19dc."}},
            ]
            output = io.StringIO()
            with mock.patch.object(train, "triage_path", return_value=path), \
                 mock.patch.object(train, "api_list", return_value=commits), \
                 contextlib.redirect_stdout(output):
                train.transit_warn("unxed/f4")

        self.assertNotIn("ПРЕДУПРЕЖДЕНИЕ", output.getvalue())

    def test_reverted_revert_keeps_original_touch(self):
        orig = "a" * 40
        rev1 = "b" * 40
        rev2 = "c" * 40
        commits = [  # от новых к старым, как отдаёт API
            {"sha": rev2, "commit": {"message": f"Revert \"Revert X\"\n\nThis reverts commit {rev1}."}},
            {"sha": rev1, "commit": {"message": f"Revert \"X\"\n\nThis reverts commit {orig}."}},
            {"sha": orig, "commit": {"message": "X\n\nTouch: #1931"}},
        ]
        self.assertEqual([c["sha"] for c in train.unreverted_commits(commits)], [rev2, orig])

    def test_short_sha_revert_reference(self):
        orig = "a" * 40
        commits = [
            {"sha": "b" * 40, "commit": {"message": f"Revert \"X\"\n\nThis reverts commit {orig[:8]}."}},
            {"sha": orig, "commit": {"message": "X\n\nTouch: #1931"}},
        ]
        self.assertEqual([c["sha"] for c in train.unreverted_commits(commits)], ["b" * 40])


class CheckSectionTest(unittest.TestCase):
    TOUCH = "\n\nTouch: unxed/f4#912\n"

    def test_human_text_on_next_line_passes(self):
        body = "fix\n\nПроверить:\nОткройте меню дисков: Bookmarks теперь под Tools." + self.TOUCH
        self.assertIsNone(train.check_section_problem(body))

    def test_human_text_on_same_line_passes(self):
        # 57 из 300 коммитов main f4 пишут текст в той же строке — это нормальный текст.
        body = "fix\n\nПроверить: Windows: Alt+F6 → «Жёсткая ссылка» — ссылка рядом." + self.TOUCH
        self.assertIsNone(train.check_section_problem(body))

    def test_command_on_same_line_is_refused(self):
        body = "fix\n\nПроверить: go test ./vfs/ -run TestSudoClient — зелёный." + self.TOUCH
        self.assertIn("команда", train.check_section_problem(body))

    def test_empty_section_before_trailers_is_not_text(self):
        body = ("fix\n\nTouch: unxed/vtui#5\n\nПроверить:\n\n"
                "Lunobot-Instance: Лунобот-1 (node a; LNX)\nCo-Authored-By: X <x@y>\n")
        self.assertEqual(train.check_text(body), "")
        self.assertIn("нет текста", train.check_section_problem(body))

    def test_go_test_command_is_refused(self):
        body = "fix\n\nПроверить:\ngo test -run TestX ./internal/panel/" + self.TOUCH
        self.assertIn("команда", train.check_section_problem(body))

    def test_touch_without_section_is_refused(self):
        self.assertIn("нет текста", train.check_section_problem("fix" + self.TOUCH))

    def test_custom_task_may_skip_section(self):
        self.assertIsNone(train.check_section_problem("ci: fix\n\nLunobot-Task: ci-fix\n"))

    def test_both_1889_commits_would_have_been_refused(self):
        body = ("panel: x\n\nПроблема: y\n\nTouch: unxed/f4#1148\n\n"
                "Проверить: go test -run 'TestA|TestB' ./internal/panel/\n\n"
                "Lunobot-Instance: Лунобот-1 (node a; LNX)\n")
        self.assertIsNotNone(train.check_section_problem(body))

    def test_text_starting_with_code_span_passes(self):
        body = "fix\n\nПроверить:\n`highlight.ini` теперь сохраняется." + self.TOUCH
        self.assertIsNone(train.check_section_problem(body))


class TicketsCheckTextTest(unittest.TestCase):
    """tick: текст «Проверить:» из коммитов поезда для «Пробуйте!»."""

    @staticmethod
    def commits(*messages):
        return [{"commit": {"message": m}, "parents": [{}]} for m in messages]

    def test_text_on_same_line_and_next_line_are_both_read(self):
        got = train.tickets("unxed/f4", self.commits(
            "a\n\nTouch: #1\n\nПроверить: откройте CSV, нажмите Alt+S.\n\nLunobot-Instance: x\n",
            "b\n\nTouch: #2\n\nПроверить:\nОткройте меню дисков.\nВторая строка.\n\nLunobot-Instance: x\n"))
        self.assertEqual(got, {"unxed/f4#1": ["откройте CSV, нажмите Alt+S."],
                               "unxed/f4#2": ["Откройте меню дисков.\nВторая строка."]})

    def test_commit_reverted_in_the_same_train_is_not_announced(self):
        commits = [
            {"sha": "aaa1111", "parents": [{}], "commit": {"message":
             "fix\n\nTouch: #912\n\nПроверить: откройте highlight.ini.\n"}},
            {"sha": "bbb2222", "parents": [{}], "commit": {"message":
             "viewer\n\nTouch: #1898\n\nПроверить: нажмите Shift+F7.\n"}},
            {"sha": "ccc3333", "parents": [{}], "commit": {"message":
             'Revert "fix"\n\nThis reverts commit aaa1111.\n\nStaging-Revert: u\n'}},
        ]
        self.assertEqual(train.tickets("unxed/f4", commits),
                         {"unxed/f4#1898": ["нажмите Shift+F7."]})
        self.assertEqual(list(train.summaries("unxed/f4", commits)), ["unxed/f4#1898"])

    def test_revert_of_a_commit_already_in_main_stays(self):
        commits = [{"sha": "ccc3333", "parents": [{}], "commit": {"message":
                    'Revert "x"\n\nThis reverts commit 9999999.\n\nTouch: #7\n'}}]
        self.assertEqual(train.tickets("unxed/f4", commits), {"unxed/f4#7": []})

    def test_command_and_trailers_never_reach_the_user(self):
        got = train.tickets("unxed/f4", self.commits(
            "a\n\nTouch: #1\n\nПроверить: go test -run TestA ./internal/panel/\n\nLunobot-Instance: x\n",
            "b\n\nLunobot-Task: ci\n\nПроверить:\n\nLunobot-Instance: x\nCo-Authored-By: y\n"))
        self.assertEqual(got, {"unxed/f4#1": [], "ci": []})


class TickAllTest(unittest.TestCase):
    def test_failure_of_one_project_does_not_skip_the_rest(self):
        calls = []

        def fake_tick(repo, sign):
            calls.append(repo)
            if repo == "o/a":
                raise SystemExit("gh api: TLS handshake timeout")
            return 0

        with mock.patch.object(train, "staged_repos", return_value=["o/a", "o/b"]), \
                mock.patch.object(train, "tick", side_effect=fake_tick), \
                mock.patch.object(train, "dispatch_format_warn"), \
                mock.patch.object(train, "complaints_warn"), \
                contextlib.redirect_stdout(io.StringIO()) as out:
            rc = train.tick_all("sig")
        self.assertEqual(calls, ["o/a", "o/b"])
        self.assertEqual(rc, 1)
        self.assertIn("ОШИБКА tick o/a", out.getvalue())


class ComplaintsWarnTest(unittest.TestCase):
    NOW = datetime(2026, 10, 14, 18, 0, tzinfo=timezone.utc)

    def run_warn(self, prs):
        out = io.StringIO()
        with mock.patch.object(train, "api", return_value=prs), contextlib.redirect_stdout(out):
            train.complaints_warn("o/acct", now=self.NOW)
        return out.getvalue()

    def pr(self, n, ref, created):
        return {"number": n, "head": {"ref": ref}, "created_at": created}

    def test_old_complaint_prs_are_listed(self):
        out = self.run_warn([self.pr(5, "complaint/x", "2026-10-14T10:00:00Z"),
                             self.pr(6, "complaint/y", "2026-10-14T16:00:00Z"),
                             self.pr(7, "lunobot/urgent/z", "2026-10-13T10:00:00Z")])
        self.assertIn("1 PR жалоб", out)
        self.assertIn("#5", out)
        self.assertNotIn("#6", out)
        self.assertNotIn("#7", out)

    def test_malformed_api_answer_is_silent(self):
        self.assertEqual(self.run_warn([{"number": 5, "head": {"ref": "complaint/x"}}]), "")
        self.assertEqual(self.run_warn({"message": "Not Found"}), "")

    def test_tick_all_calls_warn_without_changing_rc(self):
        with mock.patch.object(train, "staged_repos", return_value=["o/a"]), \
                mock.patch.object(train, "tick", return_value=0), \
                mock.patch.object(train, "dispatch_format_warn"), \
                mock.patch.object(train, "complaints_warn") as warn, \
                contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(train.tick_all("sig"), 0)
        warn.assert_called_once_with()

    def test_nothing_printed_when_all_fresh_or_api_fails(self):
        self.assertEqual(self.run_warn([self.pr(6, "complaint/y", "2026-10-14T16:00:00Z")]), "")
        self.assertEqual(self.run_warn(None), "")


class LandCommitParseTest(unittest.TestCase):
    def test_strips_git_log_separator_newline_from_later_sha(self):
        first = "a" * 40
        second = "b" * 40
        output = f"{first}\0first body\x01\n{second}\0second body\x01\n"
        self.assertEqual(train.parse_land_commits(output), [
            (first, "first body"), (second, "second body")])

    def test_land_outside_git_checkout_fails_before_fetch(self):
        outside = _proc(128, "", "fatal: not a git repository")
        error = io.StringIO()
        with mock.patch.object(train, "run", return_value=outside) as run, \
                contextlib.redirect_stderr(error):
            self.assertEqual(train.land(), 2)
        run.assert_called_once_with("git", "rev-parse", "--show-toplevel", check=False)
        self.assertIn("рабочего git-клона проекта", error.getvalue())
        self.assertIn("ничего не изменено", error.getvalue())


class HealedByRevertTest(unittest.TestCase):
    URL = "https://github.com/unxed/f4/actions/runs/39017396343"

    def test_fix_after_revert_of_same_run_is_refused(self):
        fix = [f"test fix\n\nFixes-Staging: {self.URL}\n"]
        log = [f'Revert "x"\n\nStaging-Revert: {self.URL}\n', "other\n"]
        self.assertEqual(train.healed_by_revert(fix, log), self.URL)

    def test_fix_of_other_run_or_without_revert_is_fine(self):
        fix = [f"fix\n\nFixes-Staging: {self.URL}\n"]
        self.assertIsNone(train.healed_by_revert(fix, ["Staging-Revert: https://x/runs/1\n"]))
        self.assertIsNone(train.healed_by_revert(fix, ["plain commit\n"]))
        self.assertIsNone(train.healed_by_revert(["no trailer\n"], [f"Staging-Revert: {self.URL}\n"]))


class MainHelpTest(unittest.TestCase):
    """5а.1: `--help` и опечатка в аргументах не должны запускать настоящий land."""

    def run_main(self, argv):
        out = io.StringIO()
        with mock.patch.object(train, "land", return_value=0) as land, \
                contextlib.redirect_stdout(out):
            rc = train.main(argv)
        return rc, land, out.getvalue()

    def test_land_help_does_nothing(self):
        for argv in (["land", "--help"], ["land", "-h"], ["--help"], ["help"]):
            rc, land, out = self.run_main(argv)
            self.assertEqual(rc, 0, argv)
            land.assert_not_called()
            self.assertIn("train.py land", out)

    def test_other_commands_help_does_not_run(self):
        with mock.patch.object(train, "tick") as tick, \
                mock.patch.object(train, "health") as health, \
                contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(train.main(["tick", "unxed/f4", "--help"]), 0)
            self.assertEqual(train.main(["health", "-h"]), 0)
        tick.assert_not_called()
        health.assert_not_called()

    def test_land_unknown_argument_refused(self):
        rc, land, out = self.run_main(["land", "--fix-stagin"])
        self.assertEqual(rc, 2)
        land.assert_not_called()
        self.assertIn("--fix-staging", out)

    def test_tick_all_invalid_arguments_show_command_specific_help(self):
        for argv in (["tick-all"], ["tick-all", "--sign"],
                     ["tick-all", "--sign", "sig", "extra"]):
            with self.subTest(argv=argv), \
                    mock.patch.object(train, "tick_all") as tick_all, \
                    contextlib.redirect_stdout(io.StringIO()) as out:
                rc = train.main(argv)
            self.assertEqual(rc, 2)
            tick_all.assert_not_called()
            self.assertIn("train.py tick-all --sign", out.getvalue())
            self.assertNotIn("train.py land", out.getvalue())

    def test_health_invalid_arguments_show_command_specific_help(self):
        for argv in (["health"], ["health", "o/r", "extra"]):
            with self.subTest(argv=argv), \
                    mock.patch.object(train, "health") as health, \
                    contextlib.redirect_stdout(io.StringIO()) as out:
                rc = train.main(argv)
            self.assertEqual(rc, 2)
            health.assert_not_called()
            self.assertIn("train.py health <owner/repo>", out.getvalue())
            self.assertNotIn("train.py land", out.getvalue())

    def test_land_known_flags_still_work(self):
        rc, land, _ = self.run_main(["land"])
        land.assert_called_once_with(fix=False)
        land.reset_mock()
        rc, land, _ = self.run_main(["land", "--fix-staging"])
        land.assert_called_once_with(fix=True)


class DepsSandboxTest(unittest.TestCase):
    """Коммит с go.mod/go.sum приземляется только после полного прогона песочницы (§ 7.2)."""

    REPO = "unxed/f4"
    BODY = "bump vtui\n\nLunobot-Task: vtui-bump\nSandbox-Full: https://github.com/unxed/f4/actions/runs/777\n"
    GOOD = {"status": "completed", "conclusion": "success", "event": "workflow_dispatch",
            "path": ".github/workflows/sandbox.yml", "head_sha": "a" * 40}

    def problem(self, body=None, run_json=None, mine="p1", theirs="p1", fetch_rc=0):
        fetched = mock.Mock(returncode=fetch_rc)
        with mock.patch.object(train, "api", return_value=run_json), \
                mock.patch.object(train, "run", return_value=fetched), \
                mock.patch.object(train, "patch_id", side_effect=[mine, theirs]):
            return train.deps_sandbox_problem(self.REPO, "b" * 40, body or self.BODY)

    def test_only_root_module_files_count(self):
        self.assertTrue(train.touches_deps(["go.mod", "x.go"]))
        self.assertTrue(train.touches_deps(["go.sum"]))
        self.assertFalse(train.touches_deps(["plugins/android/go.mod", "flake.nix"]))
        self.assertFalse(train.touches_deps([]))

    def test_missing_trailer_is_refused(self):
        self.assertIn("Sandbox-Full", self.problem(body="bump\n\nLunobot-Task: x\n"))

    def test_green_run_on_same_patch_passes(self):
        self.assertIsNone(self.problem(run_json=self.GOOD))

    def test_foreign_repository_is_refused(self):
        body = self.BODY.replace("unxed/f4", "unxed/vtui")
        self.assertIn("чужого репозитория", self.problem(body=body, run_json=self.GOOD))

    def test_repository_name_is_case_insensitive(self):
        body = self.BODY.replace("unxed/f4", "Unxed/F4")
        self.assertIsNone(self.problem(body=body, run_json=self.GOOD))

    def test_unknown_run_is_refused(self):
        self.assertIn("не найден", self.problem(run_json={"message": "Not Found"}))
        self.assertIn("не найден", self.problem(run_json=None))

    def test_not_a_sandbox_dispatch_is_refused(self):
        quick = dict(self.GOOD, event="push", path=".github/workflows/quick.yml")
        self.assertIn("не sandbox.yml", self.problem(run_json=quick))

    def test_red_or_running_run_is_refused(self):
        for conclusion, status in (("failure", "completed"), (None, "in_progress")):
            run_json = dict(self.GOOD, conclusion=conclusion, status=status)
            self.assertIn("не зелёный", self.problem(run_json=run_json))

    def test_run_on_other_patch_is_refused(self):
        self.assertIn("другим патчем", self.problem(run_json=self.GOOD, theirs="p2"))
        self.assertIn("другим патчем", self.problem(run_json=self.GOOD, mine=None, theirs=None))

    def test_unfetchable_tested_commit_is_refused(self):
        self.assertIn("не удалось получить", self.problem(run_json=self.GOOD, fetch_rc=1))


class PatchIdTest(unittest.TestCase):
    """patch-id не зависит от сообщения и от базы: так land узнаёт код, прошедший песочницу."""

    def git(self, *args):
        return subprocess.run(["git", *args], cwd=self.dir, check=True, capture_output=True,
                              text=True).stdout.strip()

    def test_same_change_on_another_base_and_message(self):
        import os
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            self.dir = d
            self.git("init", "-q", "-b", "main")
            self.git("config", "user.email", "t@example.com")
            self.git("config", "user.name", "t")
            for name in ("a", "go.mod"):
                with open(os.path.join(d, name), "w") as f:
                    f.write("one\n")
            self.git("add", ".")
            self.git("commit", "-q", "-m", "base")
            self.git("switch", "-q", "-c", "work")
            with open(os.path.join(d, "go.mod"), "w", encoding="utf-8") as f:
                f.write("два Н\n")
            self.git("commit", "-q", "-am", "bump")
            tested = self.git("rev-parse", "HEAD")
            self.git("switch", "-q", "main")
            with open(os.path.join(d, "a"), "w") as f:
                f.write("moved\n")
            self.git("commit", "-q", "-am", "base moved")
            self.git("cherry-pick", "-x", tested)
            self.git("commit", "-q", "--amend", "-m", "bump\n\nSandbox-Full: https://x")
            landed = self.git("rev-parse", "HEAD")
            self.assertNotEqual(tested, landed)
            old = os.getcwd()
            os.chdir(d)
            try:
                self.assertIsNotNone(train.patch_id(tested))
                self.assertEqual(train.patch_id(tested), train.patch_id(landed))
                self.assertNotEqual(train.patch_id(tested), train.patch_id(self.git("rev-parse", "HEAD~1")))
                self.assertIsNone(train.patch_id("0" * 40))
            finally:
                os.chdir(old)


# Фрагменты РЕАЛЬНЫХ логов упавших job'ов `Test (darwin/arm64 rest)` unxed/f4 (сырой лог REST
# `actions/jobs/<id>/logs`, 16-10-2026): job 117021805635 (поезд unxed/f4#1996, internal/media)
# и job 117003963953 (поезд unxed/f4#1995, internal/app; вывод теста с управляющими
# последовательностями терминала).
MEDIA_LOG = """\
2026-10-16T14:27:19.3866400Z ok  \tgithub.com/unxed/f4/internal/keymap\t0.313s\tcoverage: 0.7% of statements in ./...
2026-10-16T14:27:19.3870070Z ok  \tgithub.com/unxed/f4/internal/macro\t2.635s\tcoverage: 1.5% of statements in ./...
2026-10-16T14:27:19.3872710Z -test.shuffle 1792160756767382000
2026-10-16T14:27:19.3873430Z --- FAIL: TestImageViewRequestThumbGivesUpWhenDecodeFails (0.02s)
2026-10-16T14:27:19.3875490Z     image_gallery_coverage_test.go:266: a failed decode must not post a tile to the UI thread
2026-10-16T14:27:19.3897730Z FAIL
2026-10-16T14:27:19.3898280Z coverage: 1.8% of statements in ./...
2026-10-16T14:27:19.3899090Z FAIL\tgithub.com/unxed/f4/internal/media\t1.218s
2026-10-16T14:27:19.3902520Z ok  \tgithub.com/unxed/f4/internal/menuhotkeys\t0.432s\tcoverage: 0.1% of statements in ./...
2026-10-16T14:27:56.4454340Z FAIL
2026-10-16T14:27:56.8564990Z ##[error]Process completed with exit code 1.
"""
APP_LOG = """\
2026-10-16T13:47:06.8663470Z ok  \tgithub.com/unxed/f4/cmd/f4\t6.893s\tcoverage: 0.7% of statements in ./...
2026-10-16T13:47:06.8764930Z \tgithub.com/unxed/f4/cmd/f4-gui-launcher\t\tok  \tgithub.com/unxed/f4/internal/action\t0.252s\tcoverage: 0.0% of statements in ./... [no tests to run]
2026-10-16T13:49:02.2967360Z -test.shuffle 1792158441088954000
2026-10-16T13:49:02.2984870Z \x1b[?1049h\x1b[2J\x1b[H\x1b[?1049l\x1b[?1049h\x1b[2J\x1b[H--- FAIL: TestEditorCtrlOAfterCtrlTabStillRestoresPanels (0.01s)
2026-10-16T13:49:02.2987370Z     editor_actions_test.go:363: second Ctrl+O from the editor: workspace 1, ShowPanels=true
2026-10-16T13:49:02.2991630Z \x1b[?1049h\x1b[2J\x1b[H\x1b[?7l\x1b[8l\x1b[1 k\x1b[?1049lFAIL
2026-10-16T13:49:02.2993190Z coverage: 23.4% of statements in ./...
2026-10-16T13:49:02.2995180Z FAIL\tgithub.com/unxed/f4/internal/app\t101.405s
2026-10-16T13:49:02.2996500Z ?   \tgithub.com/unxed/f4/internal/appcmd\t[no test files]
"""


class FailedSeedsTest(unittest.TestCase):
    def test_package_and_seed_of_failed_package(self):
        self.assertEqual(train.failed_seeds(MEDIA_LOG, "unxed/f4"),
                         [("./internal/media", "1792160756767382000")])

    def test_terminal_escapes_and_interleaved_lines(self):
        self.assertEqual(train.failed_seeds(APP_LOG, "unxed/f4"),
                         [("./internal/app", "1792158441088954000")])

    def test_gh_run_view_log_prefix(self):
        cli = "".join(f"Test (darwin/arm64 rest)\tUNKNOWN STEP\t{line}\n"
                      for line in MEDIA_LOG.splitlines())
        self.assertEqual(train.failed_seeds(cli, "unxed/f4"),
                         [("./internal/media", "1792160756767382000")])

    def test_log_without_timestamps(self):
        bare = "ok  \tgithub.com/o/r/a\t0.1s\n-test.shuffle 7\n--- FAIL: TestX (0s)\nFAIL\nFAIL\tgithub.com/o/r/b\t0.2s\n"
        self.assertEqual(train.failed_seeds(bare, "o/r"), [("./b", "7")])

    def test_several_failed_packages_get_their_own_seeds(self):
        log = ("-test.shuffle 1\nFAIL\nFAIL\tgithub.com/o/r/a\t1s\n"
               "ok  \tgithub.com/o/r/b\t1s\n"
               "-test.shuffle 2\nFAIL\nFAIL\tgithub.com/o/r/c/d\t1s\n"
               "-test.shuffle 3\nFAIL\nFAIL\tgithub.com/o/r\t1s\n")
        self.assertEqual(train.failed_seeds(log, "o/r"),
                         [("./a", "1"), ("./c/d", "2"), (".", "3")])

    def test_seed_of_green_package_does_not_leak_to_next_failure(self):
        # `go test -v`: зелёный пакет тоже печатает seed; у упавшего без seed (сборка) его нет.
        log = "-test.shuffle 5\nok  \tgithub.com/o/r/a\t1s\nFAIL\tgithub.com/o/r/b [build failed]\n"
        self.assertEqual(train.failed_seeds(log, "o/r"), [])

    def test_no_seed_or_foreign_package_means_no_seeds(self):
        self.assertEqual(train.failed_seeds("FAIL\tgithub.com/o/r/a\t1s\n", "o/r"), [])
        self.assertEqual(
            train.failed_seeds("-test.shuffle 5\nFAIL\tgithub.com/other/mod/a\t1s\n", "o/r"), [])
        self.assertEqual(
            train.failed_seeds("-test.shuffle 5\nFAIL\tgithub.com/o/rx/a\t1s\n", "o/r"), [])

    def test_green_log(self):
        self.assertEqual(train.failed_seeds("ok  \tgithub.com/o/r/a\t1s\n", "o/r"), [])


class SeededBisectCommandTest(unittest.TestCase):
    JOB = "Test (darwin/arm64 rest)"
    URL = "https://github.com/unxed/f4/actions/runs/38913158596/job/117021805635"

    def test_run_tests_uses_the_seed_of_the_failed_package(self):
        steps = [(self.JOB, "Run Tests")]
        seeds = {self.JOB: [("./internal/media", "1792160756767382000")]}
        self.assertEqual(
            train.pick_target_steps(steps, seeds),
            ("macos-latest", "go test -count=1 -shuffle=1792160756767382000 ./internal/media"))

    def test_race_detector_keeps_race_and_one_command_per_package(self):
        steps = [("Race", "Run race detector")]
        seeds = {"Race": [("./a", "1"), ("./b", "2")]}
        self.assertEqual(
            train.pick_target_steps(steps, seeds),
            ("ubuntu-latest",
             "go test -race -count=1 -shuffle=1 ./a && go test -race -count=1 -shuffle=2 ./b"))

    def test_without_seeds_the_old_command(self):
        steps = [(self.JOB, "Run Tests")]
        self.assertEqual(train.pick_target_steps(steps),
                         ("macos-latest", "go test -count=1 ./..."))
        self.assertEqual(train.pick_target_steps(steps, {}),
                         ("macos-latest", "go test -count=1 ./..."))

    def test_seeds_do_not_touch_other_steps_or_unknown_steps(self):
        seeds = {"Test (x)": [("./a", "1")]}
        self.assertEqual(train.pick_target_steps([("Test (x)", "Test")], seeds),
                         ("ubuntu-latest", "go test -count=1 -timeout 4m ./..."))
        self.assertIsNone(train.pick_target_steps([("Test (x)", "Unknown step")], seeds))

    def test_govulncheck_uses_the_workflow_command(self):
        self.assertEqual(
            train.pick_target_steps([("Quality", "Run govulncheck")]),
            ("ubuntu-latest", "go run golang.org/x/vuln/cmd/govulncheck@v1.7.0 ./..."))

    def test_seeds_are_read_from_the_log_of_the_failed_job_only(self):
        failed = [{"name": self.JOB, "detailsUrl": self.URL},
                  {"name": "Lint", "detailsUrl": self.URL.replace("117021805635", "1")}]
        steps = [(self.JOB, "Run Tests"), ("Lint", "Check formatting")]
        with mock.patch.object(train, "job_log", return_value=MEDIA_LOG) as log:
            seeds = train.bisect_seeds("unxed/f4", failed, steps)
        log.assert_called_once_with("unxed/f4", "117021805635")
        self.assertEqual(seeds, {self.JOB: [("./internal/media", "1792160756767382000")]})

    def test_no_log_means_no_seeds(self):
        failed = [{"name": self.JOB, "detailsUrl": self.URL}]
        with mock.patch.object(train, "job_log", return_value=None):
            self.assertEqual(train.bisect_seeds("unxed/f4", failed, [(self.JOB, "Run Tests")]), {})

    def test_job_log_retries_without_flag_on_old_gh(self):
        calls = []

        def run(*args, **kwargs):
            calls.append(args)
            if "--allow-escape-sequences" in args:
                return subprocess.CompletedProcess(args, 1, "", "unknown flag: --allow-escape-sequences")
            return subprocess.CompletedProcess(args, 0, "LOG", "")

        with mock.patch.object(train, "run", side_effect=run):
            self.assertEqual(train.job_log("o/r", "5"), "LOG")
        self.assertEqual(calls[-1], ("gh", "api", "repos/o/r/actions/jobs/5/logs"))

    def test_job_log_gives_up_on_other_errors(self):
        with mock.patch.object(train, "run", return_value=subprocess.CompletedProcess(
                (), 1, "", "HTTP 404")) as r:
            self.assertIsNone(train.job_log("o/r", "5"))
        self.assertEqual(r.call_count, 1)


# Строка шага «Run Tests» f4 из начала лога job'а 117021805635 (сырой лог REST, escape-цвета как есть).
STEP_LINE = ("2026-10-16T14:25:01.5307820Z \x1b[36;1mgo test \"${cover_args[@]}\" -shuffle=\"$TEST_SHUFFLE\" "
             "-timeout 15m -skip '^TestAllDialogs_LayoutValidation$' \"${run_args[@]}\" \"${targets[@]}\"\x1b[0m\n")
RACE_LINE = ("2026-10-16T14:25:01.5307820Z go test -race -shuffle=on -timeout 15m "
             "-skip '^TestSeedSweep$' \"${packages[@]}\"\n")


class LogTestFlagsTest(unittest.TestCase):
    def test_timeout_and_skip_of_the_ci_step(self):
        self.assertEqual(train.log_test_flags(STEP_LINE + MEDIA_LOG),
                         "-timeout 15m -skip '^TestAllDialogs_LayoutValidation$'")
        self.assertEqual(train.log_test_flags(RACE_LINE), "-timeout 15m -skip '^TestSeedSweep$'")

    def test_cli_prefix(self):
        cli = "".join(f"Test (x)\tUNKNOWN STEP\t{line}\n" for line in STEP_LINE.splitlines())
        self.assertEqual(train.log_test_flags(cli),
                         "-timeout 15m -skip '^TestAllDialogs_LayoutValidation$'")

    def test_only_the_shuffled_go_test_line_counts(self):
        # отдельный прогон `go test -v -run …` в том же скрипте без -shuffle — не тот
        other = "go test -v -count=1 -timeout 5m -skip 'x' -run '^T$' ./internal/app\n"
        self.assertEqual(train.log_test_flags(other + MEDIA_LOG), "")

    def test_unsafe_regex_is_dropped(self):
        for rx in ("a b", "a*", "a[0-9]", "a;b"):
            line = f"go test -shuffle=on -skip '{rx}' ./...\n"
            self.assertNotIn("-skip", train.log_test_flags(line), rx)

    def test_seeded_command_carries_the_flags(self):
        self.assertEqual(
            train.seeded_cmd("Run Tests", [("./internal/app", "7", "-timeout 15m -skip '^T$'")]),
            "go test -count=1 -timeout 15m -skip '^T$' -shuffle=7 ./internal/app")
        self.assertEqual(train.seeded_cmd("Run Tests", [("./a", "7")]),
                         "go test -count=1 -shuffle=7 ./a")

    def test_bisect_seeds_adds_the_flags_from_the_log(self):
        job = "Test (darwin/arm64 rest)"
        failed = [{"name": job, "detailsUrl": SeededBisectCommandTest.URL}]
        with mock.patch.object(train, "job_log", return_value=STEP_LINE + MEDIA_LOG):
            seeds = train.bisect_seeds("unxed/f4", failed, [(job, "Run Tests")])
        self.assertEqual(
            train.pick_target_steps([(job, "Run Tests")], seeds),
            ("macos-latest", "go test -count=1 -timeout 15m -skip '^TestAllDialogs_LayoutValidation$' "
                             "-shuffle=1792160756767382000 ./internal/media"))


class ReadsCloseFilesTest(unittest.TestCase):
    """Чтение TRIAGE.md и projects/*.md не оставляет открытых дескрипторов (ResourceWarning)."""

    def resource_warnings(self, func):
        import gc
        import warnings

        with warnings.catch_warnings(record=True) as seen:
            warnings.simplefilter("always", ResourceWarning)
            func()
            gc.collect()
        return [w for w in seen if issubclass(w.category, ResourceWarning)]

    def test_transit_warn_read_closes_file(self):
        import os
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "TRIAGE.md")
            with open(path, "w", encoding="utf-8") as f:
                f.write("| 7 | 3 | свободен | 1 | 2026-10-16T01:00:00Z |\n")
            with mock.patch.object(train, "triage_path", return_value=path):
                self.assertEqual(self.resource_warnings(lambda: train.transit_warn("unxed/f4")), [])

    def test_staged_repos_read_closes_files(self):
        import os
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            root = os.path.join(tmp, "projects")
            os.makedirs(os.path.join(root, "f4"))
            with open(os.path.join(root, "INDEX.md"), "w", encoding="utf-8") as f:
                f.write("1. [f4](f4/PROJECT.md)\n2. [нет](нет/PROJECT.md)\n")
            with open(os.path.join(root, "f4", "PROJECT.md"), "w", encoding="utf-8") as f:
                f.write("- Код: https://github.com/unxed/f4\n")
            result = []
            with mock.patch.object(train, "__file__", os.path.join(tmp, "tools", "train.py")), \
                 mock.patch.object(train, "api", return_value={"commit": {}}):
                seen = self.resource_warnings(lambda: result.extend(train.staged_repos()))
            self.assertEqual(seen, [])
            self.assertEqual(result, ["unxed/f4"])


class TransitWarnRevertedTouchTest(unittest.TestCase):
    def test_reverted_touch_commit_does_not_warn(self):
        import os
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "TRIAGE.md")
            with open(path, "w", encoding="utf-8") as f:
                f.write("| 1931 | 3 | в пути | 2 | 2026-10-19T00:00:00Z |\n")
            original = "a" * 40
            commits = [
                {"sha": original, "commit": {"message": "Show milliseconds\n\nTouch: #1931"}},
                {"sha": "b" * 40, "commit": {"message": f'Revert "Show milliseconds"\n\nThis reverts commit {original}.\n'}},
            ]
            with mock.patch.object(train, "triage_path", return_value=path), \
                 mock.patch.object(train, "api_list", return_value=commits), \
                 mock.patch.object(train, "tried_since") as tried:
                with mock.patch("builtins.print") as output:
                    train.transit_warn("unxed/f4")
            tried.assert_not_called()
            output.assert_not_called()

    def test_unreverted_touch_commit_still_warns(self):
        import os
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "TRIAGE.md")
            with open(path, "w", encoding="utf-8") as f:
                f.write("| 7 | 3 | в пути | 2 | 2026-10-19T00:00:00Z |\n")
            commits = [{"sha": "a" * 40, "commit": {"message": "step\n\nTouch: #7"}}]
            with mock.patch.object(train, "triage_path", return_value=path), \
                 mock.patch.object(train, "api_list", return_value=commits), \
                 mock.patch.object(train, "tried_since", return_value=False), \
                 mock.patch("builtins.print") as output:
                train.transit_warn("unxed/f4")
            self.assertTrue(any("#7" in str(call) for call in output.call_args_list))


class RevertedLaterInTrainTest(unittest.TestCase):
    def test_revert_after_step_is_found(self):
        a, b, c = "a" * 40, "b" * 40, "c" * 40
        commits = [
            {"sha": a, "commit": {"message": "step"}},
            {"sha": b, "commit": {"message": f'Revert "step"\n\nThis reverts commit {a}.\n'}},
            {"sha": c, "commit": {"message": "step again"}},
        ]
        self.assertEqual(train.reverted_later_in_train(commits, 0), b)

    def test_no_revert_means_none(self):
        a, b = "a" * 40, "b" * 40
        commits = [{"sha": a, "commit": {"message": "step"}}, {"sha": b, "commit": {"message": "other"}}]
        self.assertIsNone(train.reverted_later_in_train(commits, 0))

    def test_revert_before_step_is_ignored(self):
        a, b = "a" * 40, "b" * 40
        commits = [{"sha": b, "commit": {"message": f"This reverts commit {a}."}},
                   {"sha": a, "commit": {"message": "step"}}]
        self.assertIsNone(train.reverted_later_in_train(commits, 1))


class RedTrainBehindMainTest(unittest.TestCase):
    """unxed/f4#2119, 21-10-2026: main ушёл вперёд мимо поезда — tick закрывает поезд, а не перезапускает."""

    def _red(self, ahead_by):
        pr = {"number": 7, "head": {"sha": "c" * 40}, "html_url": "u"}
        failed = [{"name": "govulncheck", "conclusion": "failure"}]
        with mock.patch.object(train, "failed_steps", return_value=[("govulncheck", "x")]), \
                mock.patch.object(train, "compare", return_value={"ahead_by": ahead_by}) as cmp, \
                mock.patch.object(train, "close_train") as close, \
                mock.patch.object(train, "bisect_refs", return_value=[]), \
                mock.patch.object(train, "attempts", return_value=1), \
                mock.patch.object(train, "rerun") as rerun:
            rc = train.red("o/r", pr, failed)
        cmp.assert_called_once_with("o/r", "c" * 40, "main")
        return rc, close, rerun

    def test_behind_main_closes_without_rerun(self):
        rc, close, rerun = self._red(2)
        self.assertEqual(rc, 0)
        close.assert_called_once()
        rerun.assert_not_called()

    def test_current_train_is_rerun(self):
        rc, close, rerun = self._red(0)
        self.assertEqual(rc, 0)
        close.assert_not_called()
        rerun.assert_called_once()

    def test_red_base_holds_same_train_and_drops_bisect_refs(self):
        # Replay the unchanged staging/main pair that produced f4 trains #2344 and #2345.
        head = "5c3bed6725c18561950ce6efd0527ceb0f47796b"
        base = "b38655733d47711b92070f592b80aede2192f2c8"
        pr = {"number": 7, "head": {"sha": head}, "base": {"sha": base}, "html_url": "u"}
        failed = [{"name": "Test", "conclusion": "failure"}]

        def api(path, *args, check=True):
            if path.endswith("/issues/7/comments?per_page=100"):
                return []
            if "/actions/runs?branch=bisect/7/base-" in path:
                return {"workflow_runs": [{"status": "completed", "conclusion": "failure",
                                            "html_url": "base-run"}]}
            if path == "repos/o/r/branches/main":
                return {"commit": {"sha": base}}
            if path == "repos/o/r/issues/7/comments":
                return {"id": 1}
            self.fail(f"unexpected API request: {path}")

        api_mock = mock.Mock(side_effect=api)
        with mock.patch.object(train, "failed_steps", return_value=[("Test", "Run Tests")]), \
                mock.patch.object(train, "compare", return_value={"ahead_by": 0}), \
                mock.patch.object(train, "bisect_refs", return_value=["bisect/7/base-x"]), \
                mock.patch.object(train, "drop_bisect") as drop, \
                mock.patch.object(train, "close_train") as close, \
                mock.patch.object(train, "api", api_mock), \
                contextlib.redirect_stdout(io.StringIO()) as output:
            self.assertEqual(train.red("o/r", pr, failed), 1)

        close.assert_not_called()
        drop.assert_called_once_with("o/r", ["bisect/7/base-x"])
        posted = next(call for call in api_mock.call_args_list
                      if call.args[0] == "repos/o/r/issues/7/comments")
        self.assertIn(train.TRAIN_PAIR_HOLD_MARKER, posted.args[2])
        self.assertIn("поезд удержан до продвижения main", output.getvalue())

    def test_existing_red_base_marker_prevents_repeating_bisect(self):
        head = "5c3bed6725c18561950ce6efd0527ceb0f47796b"
        base = "b38655733d47711b92070f592b80aede2192f2c8"
        pr = {"number": 7, "head": {"sha": head}, "base": {"sha": base}, "html_url": "u"}
        failed = [{"name": "Test", "conclusion": "failure"}]
        comment = {"body": f"<!-- {train.TRAIN_PAIR_HOLD_MARKER} base={base} head={head} -->"}

        def api(path, *args, check=True):
            if path.endswith("/issues/7/comments?per_page=100"):
                return [comment]
            if path == "repos/o/r/branches/lunobot/staging":
                return {"commit": {"sha": head}}
            self.fail(f"unexpected API request: {path}")

        with mock.patch.object(train, "failed_steps", return_value=[("Test", "Run Tests")]), \
                mock.patch.object(train, "compare", return_value={"ahead_by": 0}), \
                mock.patch.object(train, "api", side_effect=api), \
                mock.patch.object(train, "bisect_refs") as refs, \
                mock.patch.object(train, "close_train") as close, \
                mock.patch.object(train, "rerun") as rerun, \
                contextlib.redirect_stdout(io.StringIO()) as output:
            self.assertEqual(train.red("o/r", pr, failed), 1)

        refs.assert_not_called()
        close.assert_not_called()
        rerun.assert_not_called()
        self.assertIn("пара main/staging уже получила красный результат", output.getvalue())

    def test_held_train_closes_without_retry_after_staging_advances(self):
        head = "5c3bed6725c18561950ce6efd0527ceb0f47796b"
        pr = {"number": 7, "head": {"sha": head}, "base": {"sha": "b" * 40}, "html_url": "u"}
        comment = {"body": f"<!-- {train.TRAIN_PAIR_HOLD_MARKER} base={'b' * 40} head={head} -->"}

        def api(path, *args, check=True):
            if path.endswith("/issues/7/comments?per_page=100"):
                return [comment]
            if path == "repos/o/r/branches/lunobot/staging":
                return {"commit": {"sha": "c" * 40}}
            self.fail(f"unexpected API request: {path}")

        with mock.patch.object(train, "failed_steps", return_value=[("Test", "Run Tests")]), \
                mock.patch.object(train, "compare", return_value={"ahead_by": 0}), \
                mock.patch.object(train, "api", side_effect=api), \
                mock.patch.object(train, "close_train") as close, \
                mock.patch.object(train, "bisect_refs") as refs, \
                contextlib.redirect_stdout(io.StringIO()) as output:
            self.assertEqual(train.red("o/r", pr, [{"conclusion": "failure"}]), 1)

        close.assert_called_once()
        refs.assert_not_called()
        self.assertIn("устаревший поезд закрыт без повтора", output.getvalue())

    def test_reverted_later_train_holds_pair_instead_of_resending_same_matrix(self):
        head = "5c3bed6725c18561950ce6efd0527ceb0f47796b"
        base = "b38655733d47711b92070f592b80aede2192f2c8"
        pr = {"number": 7, "head": {"sha": head}, "base": {"sha": base}, "html_url": "u"}
        failed = [{"name": "Test", "conclusion": "failure"}]
        commits = [{"sha": "a" * 40, "commit": {"message": "step"}},
                   {"sha": "b" * 40, "commit": {"message": "revert"}}]

        def api(path, *args, check=True):
            if path.endswith("/issues/7/comments?per_page=100"):
                return []
            if "/actions/runs?branch=bisect/7/0-test" in path:
                return {"workflow_runs": [{"status": "completed", "conclusion": "failure",
                                            "html_url": "bisect-run"}]}
            if "/actions/runs?branch=bisect/7/base-test" in path:
                return {"workflow_runs": [{"status": "completed", "conclusion": "success",
                                            "html_url": "base-run"}]}
            if path == "repos/o/r/branches/main":
                return {"commit": {"sha": base}}
            if path == "repos/o/r/issues/7/comments":
                return {"id": 1}
            self.fail(f"unexpected API request: {path}")

        api_mock = mock.Mock(side_effect=api)
        with mock.patch.object(train, "failed_steps", return_value=[("Test", "Run Tests")]), \
                mock.patch.object(train, "compare", return_value={"ahead_by": 0}), \
                mock.patch.object(train, "bisect_refs", return_value=["bisect/7/0-test", "bisect/7/base-test"]), \
                mock.patch.object(train, "train_commits", return_value=commits), \
                mock.patch.object(train, "reverted_later_in_train", return_value="b" * 40), \
                mock.patch.object(train, "drop_bisect") as drop, \
                mock.patch.object(train, "close_train") as close, \
                mock.patch.object(train, "api", api_mock), \
                contextlib.redirect_stdout(io.StringIO()) as output:
            self.assertEqual(train.red("o/r", pr, failed), 1)

        close.assert_not_called()
        drop.assert_called_once_with("o/r", ["bisect/7/0-test", "bisect/7/base-test"])
        posted = next(call for call in api_mock.call_args_list
                      if call.args[0] == "repos/o/r/issues/7/comments")
        self.assertIn(train.TRAIN_PAIR_HOLD_MARKER, posted.args[2])
        self.assertIn("поезд удержан без повтора", output.getvalue())


class TagUntaggedMainTest(unittest.TestCase):
    """21-10-2026: vtui 679635b (поезд #238 влит не веткой вливания tick) простоял без тега 2,5 ч."""

    HEAD = "679635b586d6a7a65b13de2dd119cd434a9c2d9f"

    def fake_api(self, tags, runs, prs=()):
        def api(path, *args, check=True):
            if path.startswith("repos/unxed/vtui/pulls"):
                return list(prs)
            if path == "repos/unxed/vtui/branches/main":
                return {"commit": {"sha": self.HEAD}}
            if path.startswith("repos/unxed/vtui/tags"):
                return tags
            if path.startswith("repos/unxed/vtui/actions/runs"):
                return {"workflow_runs": runs}
            raise AssertionError(path)
        return api

    def call(self, tags, runs, prs=(), repo="unxed/vtui"):
        done = subprocess.CompletedProcess([], 0, "", "")
        with mock.patch.object(train, "api", side_effect=self.fake_api(tags, runs, prs)), \
                mock.patch.object(train, "run", return_value=done) as run, \
                contextlib.redirect_stdout(io.StringIO()):
            return train.tag_untagged_main(repo), run

    def test_green_untagged_head_gets_next_tag(self):
        tags = [{"name": "v0.1.414", "commit": {"sha": "f514"}}]
        tag, run = self.call(tags, [{"status": "completed", "conclusion": "success"}])
        self.assertEqual(tag, "v0.1.415")
        self.assertIn(f"sha={self.HEAD}", run.call_args.args)

    def test_tagged_head_is_left_alone(self):
        tags = [{"name": "v0.1.415", "commit": {"sha": self.HEAD}}]
        tag, run = self.call(tags, [{"status": "completed", "conclusion": "success"}])
        self.assertIsNone(tag)
        run.assert_not_called()

    def test_running_or_red_main_is_not_tagged(self):
        tags = [{"name": "v0.1.414", "commit": {"sha": "f514"}}]
        for runs in ([], [{"status": "in_progress", "conclusion": None}],
                     [{"status": "completed", "conclusion": "failure"}]):
            tag, run = self.call(tags, runs)
            self.assertIsNone(tag)
            run.assert_not_called()

    def test_train_in_transit_or_other_repo_is_skipped(self):
        tags = [{"name": "v0.1.414", "commit": {"sha": "f514"}}]
        green = [{"status": "completed", "conclusion": "success"}]
        tag, run = self.call(tags, green, prs=[{"head": {"ref": train.TRAIN_PREFIX + "vtui/x"}}])
        self.assertIsNone(tag)
        tag, run = self.call(tags, green, repo="unxed/f4")
        self.assertIsNone(tag)
        run.assert_not_called()


class NoTagsSessionTest(unittest.TestCase):
    """LUNOBOT_NO_TAGS=1 — сессия без права пуша тегов (облачная Claude Code): train.py теги не трогает."""

    def test_tag_functions_skip_without_api(self):
        import train
        with mock.patch.dict(os.environ, {"LUNOBOT_NO_TAGS": "1"}), \
                mock.patch.object(train, "api", side_effect=AssertionError("api не должен вызываться")), \
                mock.patch.object(train, "train_pr", return_value=None), \
                mock.patch.object(train, "TAG_AFTER_MERGE", {"unxed/vtui"}):
            self.assertIsNone(train.tag_next("unxed/vtui"))
            self.assertIsNone(train.tag_untagged_main("unxed/vtui"))


class MainCiBusyTest(unittest.TestCase):
    def setUp(self):
        self.pr = {"number": 7, "head": {"sha": "dd27884", "ref": "lunobot/train/f4/x"}, "base": {"sha": "base"}}
        self.rollup = ([{"status": "COMPLETED"}], [], [], [])
        self.patches = [
            mock.patch.object(train, "train_pr", return_value=self.pr),
            mock.patch.object(train, "rollup", return_value=self.rollup),
            mock.patch.object(train, "compare", return_value={"commits": []}),
        ]
        for p in self.patches:
            p.start()

    def tearDown(self):
        for p in reversed(self.patches):
            p.stop()

    def fake_api(self, runs_queued=(), runs_in_progress=(), fail_build=False):
        def api_mock(path, *args, check=True):
            if "build.yml/runs" in path:
                if fail_build:
                    raise SystemExit("gh error")
                if "status=queued" in path:
                    return {"workflow_runs": list(runs_queued)}
                if "status=in_progress" in path:
                    return {"workflow_runs": list(runs_in_progress)}
            return {}
        return api_mock

    def test_in_progress_run_blocks_merge(self):
        now = datetime.now(timezone.utc)
        run_obj = {"id": 123, "run_started_at": (now - timedelta(minutes=5)).isoformat().replace("+00:00", "Z")}
        with mock.patch.object(train, "api", side_effect=self.fake_api(runs_in_progress=[run_obj])), \
             mock.patch.object(train, "run") as run_mock, \
             contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(train.train_step("o/r", "sign"), 0)
        self.assertIn("на main идёт CI (прогон 123)", out.getvalue())
        run_mock.assert_not_called()

    def test_queued_run_blocks_merge(self):
        now = datetime.now(timezone.utc)
        run_obj = {"id": 456, "created_at": (now - timedelta(minutes=5)).isoformat().replace("+00:00", "Z")}
        with mock.patch.object(train, "api", side_effect=self.fake_api(runs_queued=[run_obj])), \
             mock.patch.object(train, "run") as run_mock, \
             contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(train.train_step("o/r", "sign"), 0)
        self.assertIn("на main идёт CI (прогон 456)", out.getvalue())
        run_mock.assert_not_called()

    def test_old_run_does_not_block_merge(self):
        now = datetime.now(timezone.utc)
        run_obj = {"id": 789, "run_started_at": (now - timedelta(minutes=50)).isoformat().replace("+00:00", "Z")}
        with mock.patch.object(train, "api", side_effect=self.fake_api(runs_in_progress=[run_obj])), \
             mock.patch.object(train, "run", return_value=_proc()) as run_mock, \
             mock.patch.object(train, "should_cancel_main_run", return_value=False), \
             mock.patch.object(train, "mark_checking"), \
             contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(train.train_step("o/r", "sign"), 0)
        self.assertTrue(any("refs/heads/main" in str(a) for call in run_mock.call_args_list for a in call[0]))

    def test_api_error_does_not_block_merge(self):
        with mock.patch.object(train, "api", side_effect=self.fake_api(fail_build=True)), \
             mock.patch.object(train, "run", return_value=_proc()) as run_mock, \
             mock.patch.object(train, "should_cancel_main_run", return_value=False), \
             mock.patch.object(train, "mark_checking"), \
             contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(train.train_step("o/r", "sign"), 0)
        self.assertTrue(any("refs/heads/main" in str(a) for call in run_mock.call_args_list for a in call[0]))

class CapacityCancelledTest(unittest.TestCase):
    URL = "https://github.com/unxed/f4/actions/runs/41849486432/job/126656565858"

    def test_counts_only_runner_starved_jobs(self):
        starved = [{"message": "The job was not acquired by Runner of type hosted even after multiple attempts"}]
        with mock.patch.object(train, "api", side_effect=[starved, [{"message": "other"}], None]) as api:
            n = train.capacity_cancelled([{"detailsUrl": self.URL}, {"detailsUrl": self.URL},
                                          {"detailsUrl": self.URL}, {"detailsUrl": "https://example.com/x"}])
        self.assertEqual(n, 1)
        self.assertEqual(api.call_args_list[0].args[0], "repos/unxed/f4/check-runs/126656565858/annotations")
        self.assertEqual(api.call_count, 3)
