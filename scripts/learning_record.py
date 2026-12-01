#!/usr/bin/env python3
"""保存经过授权的学习证据，按学生昵称生成可核对的统计。"""

import argparse
import json
import os
import sqlite3
import sys
from contextlib import closing
from datetime import date
from pathlib import Path


PHASES = ("practice", "transfer", "retest")
RESULTS = ("correct", "partial", "incorrect")
HELP_LEVELS = ("none", "hint", "solution")
FIELDS = ("id", "learner", "subject", "topic", "date", "phase", "result", "help", "misconception")
CREATE_ATTEMPTS = """
    CREATE TABLE IF NOT EXISTS attempts (
        id TEXT PRIMARY KEY,
        learner TEXT NOT NULL,
        subject TEXT NOT NULL,
        topic TEXT NOT NULL,
        date TEXT NOT NULL,
        phase TEXT NOT NULL,
        result TEXT NOT NULL,
        help TEXT NOT NULL,
        misconception TEXT NOT NULL
    )
"""


def default_db():
    data_home = os.environ.get("XDG_DATA_HOME")
    root = Path(data_home) if data_home and Path(data_home).is_absolute() else Path.home() / ".local" / "share"
    return root / "k12-smart-teacher" / "learning.sqlite3"


def short_text(value):
    value = value.strip()
    if not 1 <= len(value) <= 80 or any(not char.isprintable() for char in value):
        raise argparse.ArgumentTypeError("请使用 1 到 80 个可打印字符。")
    return value


def parse_date(value):
    try:
        return date.fromisoformat(value).isoformat()
    except ValueError as exc:
        raise argparse.ArgumentTypeError("日期格式为 YYYY-MM-DD。") from exc


def parse_args(argv):
    parser = argparse.ArgumentParser(description="本地记录学习证据并统计复测结果")
    parser.add_argument("--db", type=Path, default=default_db(), help="使用指定的本地学习记录文件")
    commands = parser.add_subparsers(dest="command", required=True)
    record = commands.add_parser("record", help="记录一条已观察到的作答证据")
    record.add_argument("--id", required=True, type=short_text, help="本次作答的唯一编号，重试时沿用")
    record.add_argument("--student", required=True, type=short_text, help="学生昵称")
    record.add_argument("--subject", required=True, type=short_text)
    record.add_argument("--topic", required=True, type=short_text)
    record.add_argument("--date", type=parse_date, default=date.today().isoformat())
    record.add_argument("--phase", choices=PHASES, required=True)
    record.add_argument("--result", choices=RESULTS, required=True)
    record.add_argument("--help-level", choices=HELP_LEVELS, required=True)
    record.add_argument("--misconception", type=short_text, default=None, help="可选，仅记录已有证据支持的简短错因")
    for command, description in (("report", "按知识点汇总"), ("forget", "删除指定昵称的学习记录")):
        subparser = commands.add_parser(command, help=description)
        subparser.add_argument("--student", required=True, type=short_text, help="学生昵称")
    return parser.parse_args(argv)


def record_attempt(db, args):
    values = (
        args.id, args.student, args.subject, args.topic, args.date,
        args.phase, args.result, args.help_level, args.misconception or "",
    )
    existing = db.execute("SELECT * FROM attempts WHERE id = ?", (args.id,)).fetchone()
    if existing is not None and existing != values:
        raise ValueError("这个作答编号已用于其他记录，请核对编号。")
    if existing is None:
        db.execute("INSERT INTO attempts VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)", values)
    return {"recorded": existing is None, "id": args.id}


def summarize(db, student):
    rows = db.execute(
        "SELECT * FROM attempts WHERE learner = ? ORDER BY date, rowid",
        (student,),
    )
    topics = {}
    for row in rows:
        attempt = dict(zip(FIELDS, row))
        del attempt["learner"]
        key = (attempt["subject"], attempt["topic"])
        if key not in topics:
            topics[key] = {
                "subject": key[0],
                "topic": key[1],
                "attempts": 0,
                "independent_transfer": {"correct": 0, "total": 0},
                "independent_retest": {"correct": 0, "total": 0},
            }
        summary = topics[key]
        summary["attempts"] += 1
        summary["latest_attempt"] = attempt
        if attempt["help"] == "none" and attempt["phase"] in ("transfer", "retest"):
            evidence = summary["independent_" + attempt["phase"]]
            evidence["total"] += 1
            evidence["correct"] += attempt["result"] == "correct"
            summary["latest_independent_" + attempt["phase"]] = attempt
    return list(topics.values())


def run(args):
    path = args.db.expanduser().resolve()
    if args.command == "report":
        if not path.exists():
            return []
        with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as db:
            return summarize(db, args.student)
    if args.command == "forget" and not path.exists():
        return {"deleted": 0}
    os.umask(0o077)
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("BEGIN IMMEDIATE")
        db.execute(CREATE_ATTEMPTS)
        if args.command == "record":
            return record_attempt(db, args)
        deleted = db.execute("DELETE FROM attempts WHERE learner = ?", (args.student,)).rowcount
        return {"deleted": deleted}


def main(argv=None):
    args = parse_args(argv)
    try:
        print(json.dumps(run(args), ensure_ascii=False, indent=2))
    except (OSError, sqlite3.Error, ValueError) as exc:
        print(f"学习记录处理失败：{exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
