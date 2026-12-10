"""Run a one-device lesson with the same human console, Pi pilot or offline judge."""
import argparse
import os
import subprocess
import sys
from task_catalog import BASICS, ROOT, lesson_name


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    for name in ("play", "run", "judge", "check", "audit"):
        p = commands.add_parser(name)
        p.add_argument("lesson", type=lesson_name, choices=BASICS, metavar="ID_OR_NAME")
        if name == "judge":
            p.add_argument("trace")
        if name == "audit":
            p.add_argument("folder")
        if name == "play":
            p.add_argument("--no-browser", action="store_true")
            p.add_argument("--port", type=int, default=0)
    args = parser.parse_args()
    script = {"play":"play.py", "run":"pilot.py", "judge":"judge.py", "check":"basic_check.py",
              "audit":"basic_check.py"}[args.action]
    cmd = [sys.executable, str(ROOT / script)]
    if args.action == "judge":
        cmd.append(args.trace)
    if args.action == "audit":
        cmd.append(args.folder)
    if args.action == "play":
        cmd.extend(["--port", str(args.port)])
        if args.no_browser:
            cmd.append("--no-browser")
    return subprocess.call(cmd, env=dict(os.environ, FACTORY_LESSON=args.lesson))


if __name__ == "__main__":
    sys.exit(main())
