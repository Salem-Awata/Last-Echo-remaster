"""Run from the project root with python tools/art/gate.py TASK_ID."""
import argparse
from contextlib import ExitStack
from concurrent.futures import ThreadPoolExecutor
import hashlib
import io
import json
import math
import os
from pathlib import Path
import re
import statistics
import subprocess
import sys
import tempfile
import traceback
import zipfile

import scenes

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
KIT = ROOT / "assets/steel_archive"
REVIEWS = ROOT / "docs/review"
WORKER = HERE / "gate_worker.py"
ENV = dict(os.environ, SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy",
           PYTHONHASHSEED="0", PYTHONUTF8="1", PYGAME_HIDE_SUPPORT_PROMPT="1",
           PYTEST_DISABLE_PLUGIN_AUTOLOAD="1", PYTEST_ADDOPTS="")


def run(*args, cwd=ROOT, flag="steel", allow_failure=False, seed="0"):
    result = subprocess.run([sys.executable, "-B", *args], cwd=cwd,
                            env=dict(ENV, LAST_ECHO_ART=flag, PYTHONHASHSEED=seed),
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            encoding="utf8", errors="replace")
    if result.returncode and not allow_failure:
        raise RuntimeError(result.stdout[-2000:] or f"Exit {result.returncode} from {args}")
    return result


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def before(task_id, task):
    # Normally the task is still uncommitted. A recheck of an existing task
    # uses its parent so a regression cannot become its own baseline.
    commit = git("log", "-1", "--format=%H", "--grep=^art: " + task_id + " ").decode().strip()
    rev = task.base or (commit + "^" if commit else "HEAD")
    return git("rev-parse", "--verify", rev + "^{commit}").decode().strip()


def hashes(folder):
    result = {}
    for p in sorted(folder.rglob("*")):
        if p.is_file():
            data = p.read_bytes()
            if p.name == "manifest.json":
                data = data.replace(b"\r\n", b"\n")
            result[p.relative_to(folder).as_posix()] = hashlib.sha256(data).hexdigest()
    return result


def compare(a, b, label):
    diff = sorted(k for k in a.keys() | b.keys() if a.get(k) != b.get(k))
    if diff:
        raise ValueError(f"{label} mismatch: {diff}")


def regenerate(tmp, out):
    original = hashes(KIT)
    for seed in ("0", "17"):
        dest = tmp / ("generated" + seed)
        run(WORKER, "generate", dest, seed=seed)
        compare(original, hashes(dest), "regeneration " + seed)
    compare(original, hashes(KIT), "source tree")
    digest = hashlib.sha256(json.dumps(original, sort_keys=True).encode()).hexdigest()
    (out / "hashes.json").write_text(json.dumps(original, indent=2) + "\n", encoding="utf8")
    return f"Two isolated exports match {len(original)} files. SHA-256 {digest}"


def test_suite(flag, out, tmp):
    baseline = {line.strip() for line in (ROOT / "tests/baseline_failures.txt").read_text().splitlines()
                if line.strip() and not line.startswith("#")}
    dest = tmp / (flag + ".json")
    result = run(WORKER, "tests", dest, flag=flag, allow_failure=True)
    log = "\n".join(line.rstrip() for line in result.stdout.splitlines()) + "\n"
    (out / f"pytest_{flag}.txt").write_text(log, encoding="utf8")
    failed = json.loads(dest.read_bytes())
    new = set(failed) - baseline
    if (new or result.returncode != int(bool(failed)) or len(failed) != len(set(failed))):
        raise ValueError(f"pytest {flag} exit {result.returncode}, new {sorted(new)}. See pytest_{flag}.txt")
    return (f"{result.stdout.strip().splitlines()[-1]} | 0 new, "
            f"{len(baseline - set(failed))} baseline failures absent")


def task_keys(task, base):
    # Pick up unlisted new or changed PNGs as well as explicitly requested clips.
    current = json.loads((KIT / "manifest.json").read_bytes())["assets"]
    prior = json.loads((base / "manifest.json").read_bytes())["assets"]
    keys = list(task.sheets)
    for key, a in current.items():
        if a != prior.get(key) or (KIT / a["path"]).read_bytes() != (base / a["path"]).read_bytes():
            if key not in keys:
                keys.append(key)
            if key not in prior:
                if a.get("priority") not in {"P0", "P1", "P2"} or type(a.get("wired")) is not bool:
                    raise ValueError(f"New entry requires priority and wired: {key}")
    if not keys or set(keys) - current.keys():
        raise ValueError(f"Empty selection or unknown sheets: {set(keys) - current.keys()}")
    return keys


def performance(base, out, *, compare_flags=False):
    # Alternate order to distribute cache warmup and clock drift between builds.
    samples = {"before": [], "after": []}
    for trial in range(4):
        times = {"before": [], "after": []}
        with ExitStack() as stack:
            workers = {}
            for label, root in (("before", base), ("after", ROOT)):
                workers[label] = stack.enter_context(subprocess.Popen(
                    [sys.executable, "-B", WORKER, "benchmark"], cwd=root,
                    env=dict(ENV, LAST_ECHO_ART="off" if compare_flags and label=="before" else "steel"), text=True,
                    stdin=subprocess.PIPE, stdout=subprocess.PIPE))
            # Only one process runs at a time. IPC is outside the frame timer.
            for block in range(54):
                for label in (reversed(workers) if (block + trial) % 2 else workers):
                    proc = workers[label]
                    proc.stdin.write("go\n")
                    proc.stdin.flush()
                    times[label].extend(json.loads(proc.stdout.readline()))
            for proc in workers.values():
                proc.stdin.close()
                if proc.wait():
                    raise RuntimeError("Benchmark worker failed")
        for label, ns in times.items():
            if len(ns) != 480 or min(ns) <= 0:
                raise ValueError("Invalid benchmark samples")
            samples[label].append(sorted(ns)[math.ceil(.95 * len(ns)) - 1] / 1e6)
    filename = "off_on_ms.json" if compare_flags else "p95_ms.json"
    (out / filename).write_text(json.dumps(samples, indent=2) + "\n", encoding="utf8")
    old, new = (statistics.median(samples[k]) for k in ("before", "after"))
    if compare_flags:
        return f"OFF {old:.3f} ms, Steel {new:.3f} ms p95 ({100*(new/old-1):+.2f}%). [Samples](off_on_ms.json)"
    msg = f"Steel p95 {old:.3f} -> {new:.3f} ms ({100*(new/old-1):+.2f}%, limit +10%)"
    if new > old * 1.10:
        raise ValueError(msg)
    return msg


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="backslashreplace")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", choices=sorted(scenes.TASKS))
    task_id = parser.parse_args().task
    task = scenes.TASKS[task_id]
    names = [s.name for s in task.scenes]
    if (not re.fullmatch(r"[A-Za-z0-9_-]+", task_id) or not names or len(set(names)) != len(names)
            or any(not re.fullmatch(r"[a-z0-9_]+", n) for n in names)):
        parser.error("Use safe task and unique scene names")
    out = REVIEWS / task_id
    out.mkdir(parents=True, exist_ok=True)
    revision = before(task_id, task)
    results = []
    errors = []

    def step(name, fn):
        try:
            msg = "PASS " + name + " | " + fn()
        except Exception as exc:
            msg = "FAIL " + name + " | " + str(exc)
            errors.append(traceback.format_exc())
        print(msg, flush=True)
        results.append(msg)

    with tempfile.TemporaryDirectory(dir=out) as folder:
        tmp = Path(folder)
        base = tmp / "before"
        archive = git("archive", "--format=zip", revision, "last_echo_game.py", "last_echo", "assets")
        with zipfile.ZipFile(io.BytesIO(archive)) as files:
            files.extractall(base)
        step("Regeneration", lambda: regenerate(tmp, out))
        step("Lint", lambda: run(HERE / "lint_assets.py").stdout.strip().removeprefix("PASS "))
        print("Running pytest in separate off and steel processes", flush=True)
        with ThreadPoolExecutor(2) as pool:
            jobs = {flag: pool.submit(test_suite, flag, out, tmp) for flag in ("off", "steel")}
            for flag, job in jobs.items():
                step("pytest " + flag, job.result)

        os.environ.update(ENV)
        def off_frames():
            import gate_render as review
            return review.flag_off(out, REVIEWS / "T00/reference")

        step("Flag OFF", off_frames)
        keys = []

        def select():
            keys.extend(task_keys(task, base / "assets/steel_archive"))
            return ", ".join(keys)

        def review_task(phase):
            import gate_render as review
            try:
                return getattr(review, phase)(out, task, keys) if phase == "screenshots" else review.boards(out, keys)
            finally:
                if phase == "boards":
                    review.pg.quit()

        step("Review selection", select)
        step("Screenshots", lambda: review_task("screenshots"))
        step("Review boards", lambda: review_task("boards"))
        step("Performance", lambda: performance(base, out))
        if task_id == "T18":
            step("Renderer comparison", lambda: performance(ROOT, out, compare_flags=True))

    status = "FAIL" if errors else "PASS"
    images = sorted(p.relative_to(out).as_posix() for p in out.rglob("*.png"))
    index = "\n".join(f"- [{p}]({p})" for p in images)
    body = (f"# {task_id} · {status}\n\nPre-task Git revision `{revision}`\n\n"
            + "\n".join("- " + s for s in results)
            + "\n\nPytest compares failure identities, including the courier subtest. "
            "[OFF log](pytest_off.txt) · [Steel log](pytest_steel.txt) · [Hashes](hashes.json)\n\n"
            "Performance uses the median of four uncapped SDL dummy p95 measurements per revision. "
            "Interleaved 10-frame blocks, seed 42, waves 2 and 5, 30 warmup and 240 measured frames per wave. "
            "[Samples](p95_ms.json). This does not measure live window FPS.\n\n"
            "## Image index\n\nReview color, gray, silhouettes, contacts and actual OFF captures. "
            "Reference files are immutable inputs. Automated checks cannot certify art quality.\n\n"
            + index + "\n")
    if errors:
        body += "\n## Errors\n\n```text\n" + "\n".join(errors) + "\n```\n"
    (out / "REPORT.md").write_text(body, encoding="utf8")
    print(f"{status} {task_id} | {len(images)} images | docs/review/{task_id}/REPORT.md")
    return int(bool(errors))


if __name__ == "__main__":
    raise SystemExit(main())
