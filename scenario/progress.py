"""Live progress of the scenario runs, for a terminal.

    python3 -m metade.scenario.progress          # refresh every 20 s, Ctrl+C to stop
    python3 -m metade.scenario.progress --once   # print once
    python3 -m metade.scenario.progress --diag   # Scenario_Diagnose jobs instead

Reads only the logs in results/10_scenario_users/logs/ (or 11_diagnose_metade/logs/).
"""

import glob
import os
import re
import subprocess
import sys
import time

from ..demo.common import RESULTS

LOGS = os.path.join(RESULTS, "10_scenario_users", "logs")
DIAG_LOGS = os.path.join(RESULTS, "11_diagnose_metade", "logs")
BAR = 30


def running():
    out = subprocess.run(["ps", "-ax", "-o", "command"], capture_output=True, text=True).stdout
    return {tuple(m.groups()) for m in
            re.finditer(r"metade\.scenario\.(Scenario_Grid|Scenario_GridScaled) (\d+) (\d+)", out)}


def status(path):
    text = open(path, encoding="utf-8", errors="replace").read()
    lib = len(re.findall(r"library \d/5", text))
    done = re.findall(r"target (\d+)/(\d+)", text)
    t = re.findall(r"\[(\d+)s\]", text)
    err = "Traceback" in text
    waiting = text.rstrip().endswith("...") and "waiting" in text.splitlines()[-1]
    return lib, (int(done[-1][0]) if done else 0), (int(t[-1]) if t else 0), err, waiting, text


def row(path, live):
    name = os.path.basename(path)[:-4]
    scaled = name.startswith("scaled_")
    m = re.search(r"M(\d+)_K(\d+)", name)
    M, K = m.groups()
    lib, tgt, secs, err, waiting, text = status(path)
    is_live = ("Scenario_GridScaled" if scaled else "Scenario_Grid", M, K) in live
    total = 20 if scaled else 25                       # scaled reuses the library
    units = tgt if scaled else lib + tgt
    frac = units / total
    if err:
        state = "\033[31mERROR\033[0m"
    elif units >= total:
        state = "\033[32mdone\033[0m"
    elif waiting:
        state = "\033[33mwaiting for run A\033[0m"
    elif is_live:
        eta = secs / units * (total - units) if units else float("nan")
        state = f"running, ~{eta / 60:.0f} min left" if units else "running"
    else:
        state = "\033[31mstopped\033[0m"
    bar = "█" * int(BAR * frac) + "·" * (BAR - int(BAR * frac))
    what = f"lib {lib}/5 tgt {tgt:2d}/20" if not scaled else f"tgt {tgt:2d}/20"
    return f"  {'B' if scaled else 'A'}  M={M:>2} K={K:>3}  {bar} {100 * frac:5.1f}%  {what:16s} {secs / 60:6.1f} min  {state}"


def show():
    live = running()
    paths = sorted(glob.glob(os.path.join(LOGS, "*M*_K*.log")),
                   key=lambda p: (os.path.basename(p).startswith("scaled_"),
                                  [int(x) for x in re.findall(r"\d+", os.path.basename(p))]))
    lines = [time.strftime("Scenario runs — %H:%M:%S"),
             "  run A = Scenario_Grid (8,500 calls), run B = Scenario_GridScaled (G = 300·K(S+M)/110)", ""]
    lines += [row(p, live) for p in paths]
    lines += ["", f"  {len(live)} process(es) running.  Ctrl+C to stop watching (runs continue)."]
    return "\n".join(lines)


def diag_row(path, live):
    job = os.path.basename(path)[:-4]
    text = open(path, encoding="utf-8", errors="replace").read()
    t = re.findall(r"\[(\d+)s\]", text)
    secs = int(t[-1]) if t else 0
    if job.startswith("exp3lib") and job.endswith("all"):
        done, total = len(re.findall(r"library \d/5", text)), 5
    elif job.startswith("exp3lib"):
        it = re.findall(r"iter (\d+)/(\d+)", text)
        done, total = (int(it[-1][0]), int(it[-1][1])) if it else (0, 4)
        done = total if "library" in text else done
    else:
        tg = re.findall(r"target (\d+)/(\d+)", text)
        done, total = (int(tg[-1][0]), 20) if tg else (0, 20)
    frac = done / total
    if "Traceback" in text:
        state = "\033[31mERROR\033[0m"
    elif done >= total:
        state = "\033[32mdone\033[0m"
    elif "waiting" in text.splitlines()[-1] if text.strip() else False:
        state = "\033[33mwaiting for libraries\033[0m"
    elif job.replace("_", " ") in live:
        state = f"running, ~{secs / done * (total - done) / 60:.0f} min left" if done and secs else "running"
    else:
        state = "\033[31mstopped\033[0m"
    bar = "█" * int(BAR * frac) + "·" * (BAR - int(BAR * frac))
    return f"  {job:28s} {bar} {done:2d}/{total:<2d} {secs / 60:6.1f} min  {state}"


def show_diag():
    out = subprocess.run(["ps", "-ax", "-o", "command"], capture_output=True, text=True).stdout
    live = {m.group(1).strip() for m in re.finditer(r"Scenario_Diagnose (exp[^\n]*)", out)}
    paths = sorted(glob.glob(os.path.join(DIAG_LOGS, "exp*.log")))
    lines = [time.strftime("Diagnose jobs — %H:%M:%S"), ""] + [diag_row(p, live) for p in paths]
    lines += ["", f"  {len(live)} process(es) running.  Ctrl+C to stop watching (runs continue)."]
    return "\n".join(lines)


def main():
    view = show_diag if "--diag" in sys.argv else show
    if "--once" in sys.argv:
        print(view())
        return
    try:
        while True:
            print("\033[2J\033[H" + view(), flush=True)
            time.sleep(20)
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
