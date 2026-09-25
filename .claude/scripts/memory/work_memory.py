#!/usr/bin/env python3
"""作業の状態と所有者の指示を、会話をまたいで引き継ぐ補助スクリプト（Claude Code と Codex の共通）。

設計と採否: output/2026-09-25-1149-repo-memory-continuity/comparison.md（2026-09-25 所有者承認）。
モデルを呼ばず、ネットワークにもつながない。レポの文書（STATE.md、DECISIONS.md など）は書き換えない。それらは AI が書く。
書くのは、手元の実行記録（<repo>/tasks/work-memory-runtime/。git に入れない）だけである。

フックから（標準入力にフックの入力 JSON。--tool は設定で固定する）:
  work_memory.py start  --tool claude|codex     開始・再開・clear・圧縮の後（SessionStart）: 要約と、前回の未処理を知らせる
  work_memory.py prompt --tool claude|codex     発言の受信（UserPromptSubmit）: 発言を記録し、名前の出たプロジェクトの要約と未処理を知らせる
  work_memory.py end    --tool claude|codex     会話の終わり（SessionEnd）: 書込担当の登録を外し、未処理の数を残す
AI と所有者が使う:
  work_memory.py pending --tool T [--session S]           処理の結果が無い発言（同じ道具の記録だけを読む）
  work_memory.py mark --tool T --session S --upto N --result R [--note 文]
                                                         S の発言 N 番までに処理の結果 R（反映 / 既存 / 今回だけ / 判断待ち / なし）を付ける
  work_memory.py check [--json P]                         月次・手動の点検

所有者の発言は、発言した道具ごとに分けて記録し、同じ道具からだけ読む（過去の発言は同じ提供元の中だけで読む。2026-09-25 所有者の判断）。
フックの出力は BRIEF_MAX_CHARS 文字まで（Claude Code は1万文字、Codex は初期値で約2,500トークンまで差し込める）。
出力を「[」や「{」で始めない。Codex は JSON として読もうとして、フックを失敗扱いにする（2026-09-25 に確認）。
終了は常に0で、失敗は実行記録の errors.jsonl に1行残す（フックが作業を止めないため）。
"""
import argparse
import datetime as dt
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

JST = dt.timezone(dt.timedelta(hours=9))
TOOLS = ("claude", "codex")
RESULTS = ("反映", "既存", "今回だけ", "判断待ち", "なし")
BRIEF_MAX_CHARS = 2_000
PROJECT_BRIEF_CHARS = 900
STATE_TARGET = (80, 6_144)                        # 目安（超えたら履歴を worklog.md へ移す）
STATE_LIMIT = (150, 12_288)                      # これを超えたら再開用の文書として大きすぎる
LONG_LINE_BYTES = 1_024
CODEX_CAP, CODEX_MARGIN = 32_768, 4_096          # project_doc_max_bytes の初期値（全体案内は数えない。2026-09-25 実測）
MEMORY_LIMIT, MEMORY_BUDGET = (200, 25_000), (150, 22_000)
STALE_GRACE_MIN = 30                             # 最後の作業が STATE.md よりこれ以上新しければ、書き漏れとみなす
PENDING_NOTICE = (5, 120)                        # 未処理の発言が5件以上か、最も古い物が120分以上前なら知らせる
NOTICE_EVERY_MIN = 60                            # 同じ知らせを繰り返す間隔
RECENT_DAYS = 14
HOOK_SILENT_DAYS = 7                             # この日数フックの記録が無ければ「動作未確認」
SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv", "venv", ".next", "dist", "build", ".cache",
             ".pytest_cache", "references", "renders", "checkpoints", "final", "backup", "backups", "private",
             "tmp", "logs", "output"}            # 生成物と写しは「作業」に数えない
OWN_FILES = {"STATE.md", "DECISIONS.md", "decisions.md", "worklog.md", "CLAUDE.md", "AGENTS.md"}
HEADER_KEYS = {"project", "aliases", "status", "stage", "next", "waiting_owner", "updated", "due"}
DUE_AHEAD_DAYS = 2                               # 期日のこの日数前から、開始時に知らせる
SYSTEM_PREFIXES = ("<local-command", "<command-name>", "<command-message>", "<command-args>", "Caveat:",
                   "This session is being continued", "[Request interrupted", "<bash-", "<task-notification",
                   "<user-prompt-submit-hook", "<system-reminder>", "# AGENTS.md instructions",
                   "# Files mentioned by the user", "<environment_context>")
PASTED_RE = re.compile(r"<pasted_content[^>]*>.*?</pasted_content[^>]*>", re.S)
PASTE_MARKERS = ("# Files pasted by the user", "⏺", "\n```", "\n# ", "\n## ", "\n**", "\n| ", "\n> ")
# 指示・承認らしさ。判定には使わず、未処理の一覧で先に出す順番にだけ使う（語句で拾えるのは3〜4割。2026-09-25 実測）
DECISION_HINT = re.compile(
    r"今後|次回以降|以後|これから(は|も)|毎回|常に|いつも|必ず|運用|ルール|方針|原則|禁止|許可|承認"
    r"|しないで|やめて|付けないで|使わないで|入れないで|送らないで|消さないで|残して|置いて(おいて|ほしい|ください)"
    r"|推奨(どおり|通り|で)|で(OK|ＯＫ|ok)|OK[、。,.\s]|OKです|で(良い|よい|いい)|て(良い|よい|いい)[。、\s」]|で大丈夫"
    r"|^\s*[0-9０-９a-zA-Zａ-ｚ一二三]+[)）]?\s*(で|を)(お願い|進め)|案\s*[0-9０-９A-ZＡ-Ｚ一二三]+\s*(で|を)"
    r"|してはならない|ないようにして|減らさない|変えないで|はしません|しない(こと|で)")


# --- 基本 -----------------------------------------------------------------------------------------------------

def now_jst():
    return dt.datetime.now(JST)


def read(path):
    try:
        return Path(path).read_text(encoding="utf-8")
    except (OSError, UnicodeError):
        return None


def mtime(path):
    try:
        return dt.datetime.fromtimestamp(Path(path).stat().st_mtime, JST)
    except OSError:
        return None


def write_json(path, data):
    """途中で止まっても元のファイルを壊さない書き方（一時ファイルから置き換える）。"""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    try:
        tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
        os.replace(tmp, path)
    except BaseException:
        try:
            tmp.unlink()
        except OSError:
            pass
        raise


def load_json(path, default):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return default


def append_jsonl(path, row):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")


def read_jsonl(path):
    rows, bad = [], 0
    try:
        with open(path, encoding="utf-8") as f:
            for line in f:
                try:
                    rows.append(json.loads(line))
                except ValueError:
                    bad += 1
    except OSError:
        pass
    return rows, bad


def runtime(repo):
    return Path(repo) / "tasks" / "work-memory-runtime"


def projects(repo):
    try:
        return sorted(p.name for p in (Path(repo) / "active").iterdir() if p.is_dir() and not p.name.startswith("."))
    except OSError:
        return []


def own_words(prompt, head=4_000):
    """所有者自身の言葉（貼り付けた資料を除く）。包まれていない貼り付けは、長い発言でだけその始まりの前で切る。"""
    text = PASTED_RE.sub(" ", prompt or "")
    if len(text) > 300:
        cut = min((i for i in (text.find(m) for m in PASTE_MARKERS) if i > 0), default=len(text))
        text = text[:cut]
    return text.strip()[:head]


def clip(text, n):
    text = text or ""
    return text if len(text) <= n else text[:n - 1] + "…"


def fmt_t(t):
    return t.strftime("%m-%d %H:%M") if t else "?"


def fmt_age(delta):
    minutes = delta.total_seconds() / 60
    return f"{minutes:.0f}分" if minutes < 120 else (f"{minutes / 60:.0f}時間" if minutes < 2880 else f"{minutes / 1440:.0f}日")


# --- STATE.md --------------------------------------------------------------------------------------------------

def parse_header(text):
    """先頭10行の「> key: value | key: value」から、決まった項目だけを読む。"""
    fields = {}
    for line in (text or "").splitlines()[:10]:
        s = line.strip()
        if s.startswith(">"):
            for part in s[1:].split("|"):
                key, sep, value = part.partition(":")
                if sep and key.strip() in HEADER_KEYS:
                    fields[key.strip()] = value.strip()
    return fields


def sections(text):
    out, cur = {}, None
    for line in (text or "").splitlines():
        if line.startswith("## "):
            cur = line[3:].strip()
            out[cur] = []
        elif cur is not None and line.strip():
            out[cur].append(line.rstrip())
    return out


def pick(secs, *words):
    for head, body in secs.items():
        if any(w in head for w in words):
            return body
    return []


def work_files(pdir, since=None, limit=None):
    """作業のファイル（生成物・写し・状態と規則の文書を除く）を新しい順に [(時刻, 相対path)]。"""
    found = []
    for root, dirs, files in os.walk(pdir):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not d.startswith(".")]
        for f in files:
            if f in OWN_FILES or f.startswith(".") or f.endswith((".blend1", ".pyc")):
                continue
            t = mtime(os.path.join(root, f))
            if t and (since is None or t >= since):
                found.append((t, os.path.relpath(os.path.join(root, f), pdir)))
                if limit and len(found) >= limit:
                    return sorted(found, reverse=True)
    return sorted(found, reverse=True)


def project_info(repo, name, walk=True):
    pdir = Path(repo) / "active" / name
    text = read(pdir / "STATE.md")
    head = parse_header(text)
    aliases = [a.strip() for a in head.get("aliases", "").split(",") if a.strip() and "<" not in a]
    info = {"name": name, "has_state": text is not None, "header": bool(head.get("project")), "aliases": aliases + [name]}
    if text is not None:
        lines = text.splitlines()
        m = re.match(r"\s*(\d{4}-\d{2}-\d{2})", head.get("due", ""))
        info["due"] = dt.date.fromisoformat(m.group(1)) if m else None
        info.update(lines=len(lines), bytes=len(text.encode()), state_mtime=mtime(pdir / "STATE.md"),
                    longest=max((len(l.encode()) for l in lines), default=0), stage=head.get("stage"),
                    next=head.get("next"), waiting_owner=head.get("waiting_owner"), status=head.get("status"))
    if walk:
        files = work_files(pdir)
        info["newest_work"] = files[0] if files else None
        info["recent_work_days"] = len({t.date() for t, _ in files if (now_jst() - t).days < RECENT_DAYS})
    return info


def stale_note(info):
    nw, st = info.get("newest_work"), info.get("state_mtime")
    if info["has_state"] and nw and st and nw[0] - st > dt.timedelta(minutes=STALE_GRACE_MIN):
        return f"STATE.md が最後の作業（{nw[1]}、{fmt_t(nw[0])}）より {fmt_age(nw[0] - st)} 古い"
    return None


def instruction_chain_bytes(repo, pdir):
    """Codex が連結する指示のファイル（ルートから作業フォルダまで、各階層で最初に見つかる1つ）の合計バイト。"""
    total, d = 0, Path(repo)
    for part in [None] + list(Path(pdir).relative_to(repo).parts):
        if part:
            d = d / part
        for name in ("AGENTS.override.md", "AGENTS.md", "CLAUDE.md"):
            p = d / name
            if p.is_file() and p.stat().st_size > 0:
                total += p.stat().st_size
                break
    return total


# --- 実行記録（会話ごとの印、発言、処理の結果、書込担当） -------------------------------------------------------------

def session_path(repo, tool, session):
    return runtime(repo) / "sessions" / f"{tool}-{re.sub(r'[^A-Za-z0-9_-]', '', session or 'none')[:64]}.json"


def load_session(repo, tool, session):
    m = load_json(session_path(repo, tool, session), {})
    m.setdefault("start", now_jst().isoformat())
    m.setdefault("briefed", [])
    m.setdefault("notified", {})
    m.setdefault("seq", 0)
    return m


def prompts_path(repo, tool):
    return runtime(repo) / f"prompts-{tool}.jsonl"


def marks_path(repo, tool):
    return runtime(repo) / f"marks-{tool}.jsonl"


def pending(repo, tool, session=None):
    """処理の結果が無い発言（同じ道具の記録だけを読む）。"""
    rows, _ = read_jsonl(prompts_path(repo, tool))
    marks, _ = read_jsonl(marks_path(repo, tool))
    done = {}
    for m in marks:
        done[m.get("session")] = max(done.get(m.get("session"), 0), int(m.get("upto") or 0))
    return [r for r in rows if (session is None or r.get("session") == session) and r.get("n", 0) > done.get(r.get("session"), 0)]


def unit_pid():
    """フックを呼んだ Claude Code か Codex のプロセス（同じ会話の二重起動を見分けるため、会話のIDでなくプロセスで数える）。"""
    pid = os.getppid()
    for _ in range(6):
        try:
            out = subprocess.run(["ps", "-o", "ppid=,comm=", "-p", str(pid)], capture_output=True, text=True, timeout=2).stdout.strip()
        except (OSError, subprocess.SubprocessError):
            break
        if not out:
            break
        ppid, _, comm = out.partition(" ")
        if re.search(r"claude|codex", comm, re.I):
            return pid
        pid = int(ppid) if ppid.strip().isdigit() else 0
        if pid <= 1:
            break
    return os.getppid()


def alive(pid):
    try:
        os.kill(int(pid), 0)
        return True
    except (OSError, ValueError, TypeError):
        return False


def register(repo, project, tool, session, pid):
    """書込担当として登録し、ほかに動いている担当を返す（止めずに知らせるだけ）。"""
    path = runtime(repo) / "writers.json"
    data = load_json(path, {})
    rows = [w for w in data.get(project, []) if alive(w.get("pid")) and w.get("pid") != pid]
    others = list(rows)
    rows.append({"tool": tool, "session": session, "pid": pid, "seen": now_jst().isoformat()})
    data[project] = rows
    write_json(path, data)
    return others


def unregister(repo, pid):
    path = runtime(repo) / "writers.json"
    data = load_json(path, {})
    changed = False
    for p in list(data):
        keep = [w for w in data[p] if w.get("pid") != pid and alive(w.get("pid"))]
        if keep != data[p]:
            data[p], changed = keep, True
        if not data[p]:
            del data[p]
    if changed:
        write_json(path, data)


def due(marker, key, now):
    last = marker["notified"].get(key)
    if last and now - dt.datetime.fromisoformat(last) < dt.timedelta(minutes=NOTICE_EVERY_MIN):
        return False
    marker["notified"][key] = now.isoformat()
    return True


# --- 要約と知らせ ------------------------------------------------------------------------------------------------

def project_brief(repo, name):
    info = project_info(repo, name)
    if not info["has_state"]:
        return f"■ {name}: STATE.md が無い。作業したら区切りで templates/STATE.md の型から作る。"
    secs = sections(read(Path(repo) / "active" / name / "STATE.md"))
    out = [f"■ {name}（STATE.md {fmt_t(info.get('state_mtime'))}）"]
    if info["header"]:
        out.append(f"  段階: {info.get('stage') or '—'} / 次: {info.get('next') or '—'} / 判断待ち: {info.get('waiting_owner') or '—'}")
    for words, label, n in ((("次",), "次の作業", 3), (("判断待ち",), "判断待ち", 2), (("制約", "今も効く"), "最重要の制約", 3)):
        body = pick(secs, *words)
        items = [l for l in body if re.match(r"\s*([-*・]|\d+[.)．])", l)]
        body = items or body                     # 箇条があれば、節の説明の文を飛ばす
        if body:
            out.append(f"  {label}: " + " / ".join(clip(l.strip(), 90) for l in body[:n]))
    note = stale_note(info)
    if note:
        out.append(f"  注意: {note}。")
    out.append(f"  読む物: active/{name}/STATE.md、DECISIONS.md（あれば）")
    return clip("\n".join(out), PROJECT_BRIEF_CHARS)


def recent_projects(repo, skip, n=6):
    rows = []
    for name in projects(repo):
        if name in skip:
            continue
        info = project_info(repo, name, walk=False)
        st = info.get("state_mtime")
        if info["has_state"] and st and now_jst() - st < dt.timedelta(days=RECENT_DAYS):
            rows.append((st, f"  - {name}（{fmt_t(st)}）次: {clip(info.get('next') or '—', 40)} / 判断待ち: {info.get('waiting_owner') or '—'}"))
    return [r for _, r in sorted(rows, reverse=True)[:n]]


def notices(repo, tool, session, marker, now, targets):
    """前の返答の後の書き漏れと、未処理の発言（止めずに知らせるだけ）。"""
    out = []
    for name in targets:
        info = project_info(repo, name)
        note = stale_note(info)
        if note and due(marker, f"stale:{name}", now):
            out.append(f"【記録】 active/{name}: {note}。この返答の中で更新する。")
    waiting = pending(repo, tool, session)
    if waiting:
        oldest = dt.datetime.fromisoformat(waiting[0]["t"])
        if (len(waiting) >= PENDING_NOTICE[0] or now - oldest > dt.timedelta(minutes=PENDING_NOTICE[1])) \
                and due(marker, "pending", now):
            first = sorted(waiting, key=lambda r: not r.get("hint"))[:2]
            quotes = "、".join("「" + clip(r["words"].replace("\n", " "), 40) + "」" for r in first)
            out.append(f"【記録】 この会話の発言 {len(waiting)} 件に処理の結果が無い（例: {quotes}）。区切りで決定を正本へ書き、"
                       f"work_memory.py mark --tool {tool} --session {session} --upto {waiting[-1]['n']} --result … で記録する。")
    return out


def due_projects(repo, today):
    """期日（STATE.md の見出しの due）が来たか、DUE_AHEAD_DAYS 日以内のプロジェクト。最近更新したかに関わらず出す。"""
    rows = []
    for name in projects(repo):
        info = project_info(repo, name, walk=False)
        d = info.get("due")
        if d and d <= today + dt.timedelta(days=DUE_AHEAD_DAYS):
            rows.append((d, f"  - {name}（期日 {d:%m-%d}{'、過ぎている' if d < today else ''}）次: {clip(info.get('next') or '—', 60)}"))
    return [r for _, r in sorted(rows)]


def mentioned(repo, text):
    low = (text or "").lower()
    return [n for n in projects(repo) if any(a.lower() in low for a in project_info(repo, n, walk=False)["aliases"])]


def current_project(repo, cwd):
    try:
        rel = Path(cwd).resolve().relative_to(Path(repo).resolve())
    except (ValueError, OSError):
        return None
    return rel.parts[1] if len(rel.parts) >= 2 and rel.parts[0] == "active" else None


def start(repo, tool, data):
    session, now = data.get("session_id") or "", now_jst()
    marker = load_session(repo, tool, session)
    cur = current_project(repo, data.get("cwd") or os.getcwd())
    parts = ["【作業の記憶（自動）】 正本は各プロジェクトの STATE.md と DECISIONS.md、レポ全体は docs/work-memory/。"
             "区切りで STATE.md を更新し、所有者の指示は正本へ書く。"]
    if cur:
        parts.append(project_brief(repo, cur))
        marker["briefed"] = sorted(set(marker["briefed"]) | {cur})
        others = register(repo, cur, tool, session, unit_pid())
        if others:
            parts.append("注意: このプロジェクトを、ほかの実行も扱っている（" + "、".join(
                f"{w['tool']} {str(w['session'])[:8]} pid {w['pid']}" for w in others) + "）。書く前に、その担当の作業と重ならないかを確かめる。")
    due = due_projects(repo, now.date())
    if due:
        parts.append("■ 期日が来た・近い作業（所有者に伝えてから進める）:\n" + "\n".join(due))
    recent = recent_projects(repo, {cur} if cur else set())
    if recent:
        parts.append("■ 最近のプロジェクト（名前が出たら、その STATE.md を読む）:\n" + "\n".join(recent))
    if data.get("source") in (None, "startup", "clear"):
        prev = [r for r in pending(repo, tool) if r.get("session") != session]
        if prev:
            last = prev[-1]
            parts.append(f"【記録】 前の会話（{str(last['session'])[:8]}）の発言 {sum(1 for r in prev if r['session'] == last['session'])} 件に"
                         f"処理の結果が無い。work_memory.py pending --tool {tool} --session {last['session']} で見て、決定があれば正本へ書く。")
    parts += notices(repo, tool, session, marker, now, marker["briefed"])
    write_json(session_path(repo, tool, session), marker)
    return clip("\n".join(parts), BRIEF_MAX_CHARS)


def prompt(repo, tool, data):
    session, now = data.get("session_id") or "", now_jst()
    text = data.get("prompt") or ""
    if not text.strip() or text.lstrip().startswith(SYSTEM_PREFIXES):
        return ""
    marker = load_session(repo, tool, session)
    words = own_words(text)
    names = mentioned(repo, words[:1_000])
    cur = current_project(repo, data.get("cwd") or "")
    marker["seq"] += 1
    append_jsonl(prompts_path(repo, tool), {"n": marker["seq"], "session": session, "t": now.isoformat(),
                                            "cwd": data.get("cwd"), "projects": names, "hint": bool(DECISION_HINT.search(words[:400])),
                                            "pasted": len(words) < len(text.strip()), "words": words})
    out = []
    for name in names[:2]:
        if name not in marker["briefed"]:
            out.append(project_brief(repo, name))
            marker["briefed"].append(name)
            others = register(repo, name, tool, session, unit_pid())
            if others:
                out.append(f"注意: {name} を、ほかの実行も扱っている（" + "、".join(
                    f"{w['tool']} {str(w['session'])[:8]} pid {w['pid']}" for w in others) + "）。")
    targets = sorted(set(marker["briefed"]) | ({cur} if cur else set()))
    out += notices(repo, tool, session, marker, now, targets)
    write_json(session_path(repo, tool, session), marker)
    return clip("\n".join(out), BRIEF_MAX_CHARS)


def end(repo, tool, data):
    session = data.get("session_id") or ""
    unregister(repo, unit_pid())
    marker = load_session(repo, tool, session)
    marker["ended"] = now_jst().isoformat()
    marker["pending_at_end"] = len(pending(repo, tool, session))
    write_json(session_path(repo, tool, session), marker)
    return ""


def mark(repo, tool, session, upto, result, note):
    if result not in RESULTS:
        raise ValueError(f"result は {' / '.join(RESULTS)} のどれか")
    append_jsonl(marks_path(repo, tool), {"session": session, "upto": int(upto), "result": result, "note": note,
                                          "t": now_jst().isoformat()})


# --- 点検 ---------------------------------------------------------------------------------------------------------

def check(repo):
    """月次・手動の点検。[(対象, 問題)] と、件数の集計。"""
    repo = Path(repo)
    found = []
    root_bytes = (repo / "CLAUDE.md").stat().st_size if (repo / "CLAUDE.md").exists() else 0
    for name in projects(repo):
        pdir = repo / "active" / name
        info = project_info(repo, name)
        if info["has_state"]:
            if not info["header"]:
                found.append((name, "STATE.md の先頭に、機械で読む2行（project、aliases、stage、next、waiting_owner）が無い"))
            if info["lines"] > STATE_LIMIT[0] or info["bytes"] > STATE_LIMIT[1]:
                found.append((name, f"STATE.md が大きすぎる（{info['lines']}行・{info['bytes']}バイト。上限 {STATE_LIMIT[0]}行・{STATE_LIMIT[1]}バイト）"))
            elif info["lines"] > STATE_TARGET[0] or info["bytes"] > STATE_TARGET[1]:
                found.append((name, f"STATE.md が目安を超えた（{info['lines']}行・{info['bytes']}バイト。目安 {STATE_TARGET[0]}行・{STATE_TARGET[1]}バイト）"))
            note = stale_note(info)
            if note:
                found.append((name, note))
            if info.get("due") and info["due"] < now_jst().date():
                found.append((name, f"期日（{info['due']}）が過ぎている。次: {clip(info.get('next') or '—', 60)}"))
        elif info.get("recent_work_days", 0) >= 2:
            found.append((name, f"STATE.md が無い（{RECENT_DAYS}日のうち{info['recent_work_days']}日作業した）"))
        for fname in ("STATE.md", "DECISIONS.md", "CLAUDE.md"):
            text = read(pdir / fname)
            if text:
                longest = max(len(l.encode()) for l in text.splitlines())
                if longest > LONG_LINE_BYTES:
                    found.append((name, f"{fname} に {longest} バイトの1行がある（{LONG_LINE_BYTES} バイトまで。表の1行に経緯を積まない）"))
        margin = CODEX_CAP - instruction_chain_bytes(repo, pdir)
        if margin < CODEX_MARGIN:
            found.append((name, f"Codex の指示の上限まで {margin} バイト（超えると後ろが黙って切れる）"))
    mem = Path(os.path.expanduser(f"~/.claude/projects/{str(repo).replace('/', '-')}/memory/MEMORY.md"))
    mtext = read(mem)
    if mtext is not None:
        ml, mb = len(mtext.splitlines()), len(mtext.encode())
        if ml > MEMORY_BUDGET[0] or mb > MEMORY_BUDGET[1]:
            found.append(("(記憶の索引)", f"{ml}行・{mb}バイト（予算 {MEMORY_BUDGET[0]}行・{MEMORY_BUDGET[1]}バイト、読込の上限 {MEMORY_LIMIT[0]}行・{MEMORY_LIMIT[1]}バイト）"))
    if root_bytes > 12_000:
        found.append(("(ルート)", f"CLAUDE.md が {root_bytes} バイト（目標 12,000 バイト以下）"))
    counts = {}
    for tool in TOOLS:
        rows, bad = read_jsonl(prompts_path(repo, tool))
        runs, _ = read_jsonl(runtime(repo) / f"hook-runs-{tool}.jsonl")
        last = max((r.get("t", "") for r in runs), default="")
        counts[tool] = {"prompts": len(rows), "pending": len(pending(repo, tool)), "unreadable_lines": bad, "last_hook": last}
        if not last or now_jst() - dt.datetime.fromisoformat(last) > dt.timedelta(days=HOOK_SILENT_DAYS):
            found.append((f"({tool})", f"フックの動作記録が{HOOK_SILENT_DAYS}日以上無い（動作未確認）"))
        if bad:
            found.append((f"({tool})", f"発言の記録に読めない行が {bad} 行ある"))
    return found, counts


# --- 入口 ---------------------------------------------------------------------------------------------------------

def default_repo():
    env = os.environ.get("WORK_MEMORY_REPO") or os.environ.get("CLAUDE_PROJECT_DIR")
    return env or str(Path(__file__).resolve().parents[3])


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["start", "prompt", "end", "pending", "mark", "check"])
    ap.add_argument("--tool", choices=TOOLS)
    ap.add_argument("--repo", default=None)
    ap.add_argument("--session")
    ap.add_argument("--upto", type=int)
    ap.add_argument("--result")
    ap.add_argument("--note", default="")
    ap.add_argument("--json")
    a = ap.parse_args(argv)
    repo = a.repo or default_repo()
    t0 = time.time()
    try:
        if a.command in ("start", "prompt", "end"):
            data = json.loads(sys.stdin.read() or "{}")
            if not isinstance(data, dict):
                raise ValueError("フックの入力が JSON の object でない")
            text = {"start": start, "prompt": prompt, "end": end}[a.command](repo, a.tool, data)
            if text:
                print(text)
            append_jsonl(runtime(repo) / f"hook-runs-{a.tool}.jsonl",
                         {"t": now_jst().isoformat(), "event": a.command, "ok": True, "ms": int((time.time() - t0) * 1000)})
        elif a.command == "pending":
            for r in pending(repo, a.tool, a.session):
                print(f"{str(r['session'])[:8]} #{r['n']} {r['t'][:16]} {'★' if r.get('hint') else ' '} {clip(r['words'].replace(chr(10), ' '), 160)}")
        elif a.command == "mark":
            mark(repo, a.tool, a.session, a.upto, a.result, a.note)
            print(f"MARK {a.tool} {a.session} upto {a.upto} {a.result}")
        elif a.command == "check":
            found, counts = check(repo)
            for name, problem in found:
                print(f"{name}: {problem}")
            summary = {"problems": len(found), "tools": counts}
            if a.json:
                Path(a.json).write_text(json.dumps({"problems": found, "tools": counts}, ensure_ascii=False, indent=1), encoding="utf-8")
            print("CHECK " + json.dumps(summary, ensure_ascii=False))
    except Exception as e:                       # フックは作業を止めない。失敗は記録に残す
        try:
            append_jsonl(runtime(repo) / "errors.jsonl", {"t": now_jst().isoformat(), "command": a.command, "tool": a.tool,
                                                         "error": f"{type(e).__name__}: {e}"})
        except OSError:
            pass
        print(f"work_memory {a.command}: {type(e).__name__}: {e}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
