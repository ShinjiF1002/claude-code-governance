"""work_memory.py の試験。見本のレポに問題を仕込み、見つかること、直すと消えること、フックが作業を止めないことを確かめる。

  /opt/homebrew/bin/python3 .claude/scripts/memory/tests/test_work_memory.py
"""
import datetime as dt
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import time
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE))
import work_memory as wm  # noqa: E402

NOW = dt.datetime.now(wm.JST)


def state(name, aliases="", nxt="骨組みを作る", waiting="0", extra=""):
    return (f"# 現在の状態\n> project: {name} | aliases: {aliases} | status: active\n"
            f"> stage: B | next: {nxt} | waiting_owner: {waiting}\n\n"
            "## 次の作業\n\n1. 寸法を確かめる\n2. 骨組みを作る\n\n## 所有者の判断待ち・外部待ち\n\n- なし\n\n"
            "## 最重要の制約の要約\n\n- 完成版は final/ に置く（D-001）\n" + extra)


def write(path, text, age_hours=0.0):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    t = time.time() - age_hours * 3600
    os.utime(path, (t, t))


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name) / "code"
        self.r = str(self.root)
        write(self.root / "CLAUDE.md", "規則\n" * 1000)                                  # 約7,000バイト
        a = self.root / "active"
        write(a / "good/STATE.md", state("good", aliases="よい車"), 1)
        write(a / "good/scripts/build.py", "x=1\n", 5)
        write(a / "stale/STATE.md", state("stale"), 72)
        write(a / "stale/scripts/build.py", "x=1\n", 1)
        write(a / "other/STATE.md", state("other", aliases="ほかの車"), 1)

    def hook(self, command, tool, data, stdin=None):
        out = io.StringIO()
        sys.stdin = io.StringIO(stdin if stdin is not None else json.dumps(data))
        try:
            with redirect_stdout(out):
                code = wm.main([command, "--tool", tool, "--repo", self.r])
        finally:
            sys.stdin = sys.__stdin__
        return code, out.getvalue()

    def problems(self):
        found, counts = wm.check(self.r)
        by = {}
        for name, p in found:
            by.setdefault(name, []).append(p)
        return by, counts


class Check(Base):
    def test_planted_problems_are_found_and_clean_project_passes(self):
        a = self.root / "active"
        write(a / "noheader/STATE.md", "# 現在の状態\n\n## 次の作業\n\n1. 何か\n", 1)
        write(a / "big/STATE.md", state("big") + "".join(f"- 行{i}\n" for i in range(200)), 0)
        write(a / "target/STATE.md", state("target") + "".join(f"- 行{i}\n" for i in range(70)), 0)
        write(a / "longline/STATE.md", state("longline") + "| 段階 | " + "経緯" * 400 + " |\n", 0)
        for i, age in enumerate((0.2, 30, 60)):
            write(a / f"nostate/src/f{i}.py", "x\n", age)
        write(a / "codexbig/CLAUDE.md", "指示\n" * 3500, 10)                                 # 合計が上限の近く
        by, _ = self.problems()
        self.assertNotIn("good", by)
        self.assertTrue(any("機械で読む2行" in p for p in by["noheader"]))
        self.assertTrue(any("大きすぎる" in p for p in by["big"]))
        self.assertTrue(any("目安を超えた" in p for p in by["target"]))
        self.assertTrue(any("バイトの1行" in p for p in by["longline"]))
        self.assertTrue(any("古い" in p for p in by["stale"]))
        self.assertTrue(any("STATE.md が無い" in p for p in by["nostate"]))
        self.assertTrue(any("Codex" in p for p in by["codexbig"]))

    def test_problem_disappears_when_fixed(self):
        write(self.root / "active/stale/STATE.md", state("stale"), 0)
        by, _ = self.problems()
        self.assertNotIn("stale", by)

    def test_rule_files_do_not_count_as_work(self):
        write(self.root / "active/good/CLAUDE.md", "規則\n", 0)
        by, _ = self.problems()
        self.assertNotIn("good", by)

    def test_silent_hooks_and_unreadable_log_lines_are_reported(self):
        by, _ = self.problems()
        self.assertTrue(any("動作未確認" in p for p in by["(claude)"]))
        wm.append_jsonl(wm.runtime(self.r) / "hook-runs-claude.jsonl", {"t": NOW.isoformat(), "event": "start", "ok": True})
        (wm.prompts_path(self.r, "claude")).parent.mkdir(parents=True, exist_ok=True)
        with open(wm.prompts_path(self.r, "claude"), "a", encoding="utf-8") as f:
            f.write("{壊れた行\n")
        by, counts = self.problems()
        self.assertFalse(any("動作未確認" in p for p in by.get("(claude)", [])))
        self.assertTrue(any("読めない行" in p for p in by["(claude)"]))
        self.assertEqual(counts["claude"]["unreadable_lines"], 1)


class Hooks(Base):
    def test_start_in_project_gives_a_capped_brief(self):
        text = wm.start(self.r, "claude", {"session_id": "s1", "cwd": f"{self.r}/active/good", "source": "startup"})
        self.assertIn("■ good", text)
        self.assertIn("骨組みを作る", text)
        self.assertIn("完成版は final/", text)
        self.assertLessEqual(len(text), wm.BRIEF_MAX_CHARS)

    def test_brief_prefers_list_items_over_section_prose(self):
        write(self.root / "active/good/STATE.md", state("good").replace(
            "## 最重要の制約の要約\n\n", "## 最重要の制約の要約\n\n正本は DECISIONS.md。ここには要約だけを書く。\n"), 0)
        text = wm.project_brief(self.r, "good")
        self.assertIn("最重要の制約: - 完成版は final/", text)
        self.assertNotIn("ここには要約だけを書く", text)

    def test_start_worst_case_is_cut_at_the_cap(self):
        long = "とても長い説明" * 60
        body = "".join(f"## {h}\n\n" + "".join(f"- {long}{i}\n" for i in range(9)) + "\n"
                       for h in ("次の作業", "所有者の判断待ち", "最重要の制約の要約"))
        write(self.root / "active/good/STATE.md", state("good").split("## 次の作業")[0] + body, 0)
        for i in range(10):
            write(self.root / f"active/r{i}/STATE.md", state(f"r{i}", nxt=long), 0)
        text = wm.start(self.r, "claude", {"session_id": "s2", "cwd": f"{self.r}/active/good", "source": "startup"})
        self.assertLessEqual(len(text), wm.BRIEF_MAX_CHARS)
        self.assertIn("…", text)

    def test_due_work_is_shown_at_start_even_when_not_recent(self):
        today = dt.date.today()
        write(self.root / "active/review/STATE.md", state("review", nxt="効果を測る").replace(
            "waiting_owner: 0", f"waiting_owner: 0 | due: {today - dt.timedelta(days=1)}"), 24 * 30)
        write(self.root / "active/later/STATE.md", state("later").replace(
            "waiting_owner: 0", f"waiting_owner: 0 | due: {today + dt.timedelta(days=10)}"), 0)
        text = wm.start(self.r, "claude", {"session_id": "d1", "cwd": self.r, "source": "startup"})
        self.assertIn("期日が来た", text)
        self.assertIn("review（期日", text)
        self.assertIn("効果を測る", text)
        self.assertNotIn("later（期日", text)
        by, _ = self.problems()
        self.assertTrue(any("期日" in p for p in by["review"]))

    def test_prompt_records_own_words_and_briefs_a_named_project_once(self):
        pasted = "ほかの車を直して\n<pasted_content id=\"x\">\n今後の方針は禁止事項\n</pasted_content id=\"x\">"
        first = wm.prompt(self.r, "claude", {"session_id": "s3", "cwd": self.r, "prompt": pasted})
        self.assertIn("■ other", first)
        second = wm.prompt(self.r, "claude", {"session_id": "s3", "cwd": self.r, "prompt": "ほかの車の続き"})
        self.assertNotIn("■ other", second)
        rows, _ = wm.read_jsonl(wm.prompts_path(self.r, "claude"))
        self.assertEqual([r["n"] for r in rows], [1, 2])
        self.assertNotIn("禁止事項", rows[0]["words"])
        self.assertTrue(rows[0]["pasted"])

    def test_system_texts_are_not_recorded_as_owner_prompts(self):
        for t in ("[Request interrupted by user]", "<local-command-stdout>x</local-command-stdout>",
                  "This session is being continued from a previous conversation", "  "):
            wm.prompt(self.r, "claude", {"session_id": "s4", "prompt": t})
        rows, _ = wm.read_jsonl(wm.prompts_path(self.r, "claude"))
        self.assertEqual(rows, [])

    def test_pending_notice_after_five_prompts_and_not_repeated_within_the_hour(self):
        outs = [wm.prompt(self.r, "claude", {"session_id": "s5", "prompt": f"作業{i}をして"}) for i in range(1, 7)]
        self.assertFalse(any("処理の結果が無い" in o for o in outs[:4]))
        self.assertIn("処理の結果が無い", outs[4])
        self.assertIn("--session s5 --upto 5", outs[4])
        self.assertNotIn("処理の結果が無い", outs[5])

    def test_mark_clears_pending_and_bad_result_is_recorded_not_raised(self):
        for i in range(3):
            wm.prompt(self.r, "claude", {"session_id": "s6", "prompt": f"作業{i}"})
        self.assertEqual(len(wm.pending(self.r, "claude", "s6")), 3)
        wm.mark(self.r, "claude", "s6", 2, "なし", "")
        self.assertEqual([r["n"] for r in wm.pending(self.r, "claude", "s6")], [3])
        out = io.StringIO()
        with redirect_stdout(out):
            code = wm.main(["mark", "--tool", "claude", "--repo", self.r, "--session", "s6", "--upto", "3", "--result", "たぶん"])
        self.assertEqual(code, 0)
        errors, _ = wm.read_jsonl(wm.runtime(self.r) / "errors.jsonl")
        self.assertTrue(errors and "result" in errors[-1]["error"])

    def test_tools_do_not_read_each_others_prompts(self):
        wm.prompt(self.r, "codex", {"session_id": "c1", "prompt": "Codexでの指示"})
        self.assertEqual(wm.pending(self.r, "claude"), [])
        self.assertEqual(len(wm.pending(self.r, "codex")), 1)

    def test_stale_state_notice_after_work_without_update(self):
        wm.prompt(self.r, "claude", {"session_id": "s7", "prompt": "よい車を直して"})
        write(self.root / "active/good/scripts/build.py", "x=2\n", 0)
        write(self.root / "active/good/STATE.md", state("good", aliases="よい車"), 1)
        out = wm.prompt(self.r, "claude", {"session_id": "s7", "prompt": "続けて"})
        self.assertIn("active/good", out)
        self.assertIn("古い", out)

    def test_previous_session_pending_is_shown_at_startup_but_not_after_compact(self):
        wm.prompt(self.r, "claude", {"session_id": "old1", "prompt": "今後は推奨どおりでOK"})
        fresh = wm.start(self.r, "claude", {"session_id": "new1", "cwd": self.r, "source": "startup"})
        self.assertIn("前の会話（old1）", fresh)
        compact = wm.start(self.r, "claude", {"session_id": "new1", "cwd": self.r, "source": "compact"})
        self.assertNotIn("前の会話", compact)

    def test_second_writer_is_warned(self):
        first = wm.register(self.r, "good", "claude", "s8", os.getpid())
        self.assertEqual(first, [])
        second = wm.register(self.r, "good", "claude", "s8", os.getppid())    # 同じ会話の別プロセス（二重起動）
        self.assertEqual([w["pid"] for w in second], [os.getpid()])
        wm.unregister(self.r, os.getppid())
        data = wm.load_json(wm.runtime(self.r) / "writers.json", {})
        self.assertEqual([w["pid"] for w in data["good"]], [os.getpid()])

    def test_interrupted_write_keeps_the_old_file(self):
        path = wm.runtime(self.r) / "writers.json"
        wm.write_json(path, {"good": []})
        original = Path.write_text

        def half_then_fail(self_path, text, *args, **kwargs):          # 書込の途中で止まった状態を作る
            original(self_path, text[: len(text) // 2], *args, **kwargs)
            raise OSError("interrupted")

        with patch.object(Path, "write_text", half_then_fail):
            with self.assertRaises(OSError):
                wm.write_json(path, {"good": [{"pid": 1}], "other": []})
        self.assertEqual(wm.load_json(path, None), {"good": []})
        self.assertEqual([p.name for p in path.parent.iterdir() if p.name.endswith(".tmp")], [])

    def test_hook_output_never_looks_like_json(self):
        outs = [wm.start(self.r, "codex", {"session_id": "j1", "cwd": self.r, "source": "startup"})]
        outs += [wm.prompt(self.r, "codex", {"session_id": "j1", "prompt": f"作業{i}"}) for i in range(6)]
        outs += [wm.start(self.r, "codex", {"session_id": "j2", "cwd": self.r, "source": "startup"})]
        for out in outs:
            if out:
                self.assertFalse(out.lstrip().startswith(("[", "{")), out[:40])

    def test_hooks_never_fail_and_record_runs(self):
        code, out = self.hook("start", "codex", None, stdin="not json")
        self.assertEqual(code, 0)
        errors, _ = wm.read_jsonl(wm.runtime(self.r) / "errors.jsonl")
        self.assertTrue(errors)
        code, out = self.hook("start", "codex", {"session_id": "c2", "cwd": self.r, "source": "startup"})
        self.assertEqual(code, 0)
        self.assertIn("作業の記憶", out)
        runs, _ = wm.read_jsonl(wm.runtime(self.r) / "hook-runs-codex.jsonl")
        self.assertEqual(runs[-1]["event"], "start")

    def test_end_unregisters_and_counts_pending(self):
        wm.prompt(self.r, "claude", {"session_id": "s9", "prompt": "作業"})
        wm.register(self.r, "good", "claude", "s9", wm.unit_pid())
        wm.end(self.r, "claude", {"session_id": "s9"})
        data = wm.load_json(wm.runtime(self.r) / "writers.json", {})
        self.assertNotIn("good", data)
        marker = wm.load_json(wm.session_path(self.r, "claude", "s9"), {})
        self.assertEqual(marker["pending_at_end"], 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
