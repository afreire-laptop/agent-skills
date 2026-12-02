"""The subcommands. Each reads its inputs through `io`, computes with the pure modules, writes its
outputs and prints its progress."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
import time
from collections.abc import Mapping, Sequence
from functools import partial
from pathlib import Path

from .calibrate import calibration_group, calibration_picks, key_header, packet_header
from .checks import check_rows, input_word_count, word_count
from .harness import judges_for
from .io import (
    HARNESS, ROOT, Suite, call, case_files, cases_or_exit, gen_dir, generation_ok, judge_path, judged_conditions,
    load_cases, load_guidance, load_judgements, load_or_error, load_triggers, parallel, read_model, read_text,
    run_dir, write_manifest,
)
from .lint import lint_data, lint_skill, relative_links
from .models import (
    CHECK_ROWS, HARNESSES, CallResult, CheckRow, GenerationMeta, HarnessOptions, ReportParams,
    StoredJudgement, TriggerQuery, TriggerRun,
)
from .prompts import (
    GUIDANCE, blind_mapping, build_judge_prompt, build_prompt, judge_schema, judgement_error, sha256,
    split_frontmatter,
)
from .report import report
from .selftest import (
    reference_line, selftest_gates, selftest_judge_schema, selftest_mentions, selftest_paragraphs,
    selftest_partial_judgement,
)


def generation_meta(harness: str, case: str, condition: str, trial: int, prompt: str,
                    result: CallResult) -> GenerationMeta:
    return GenerationMeta(ok=result.ok, harness=harness, case=case, condition=condition, trial=trial,
                          prompt_sha=sha256(prompt), model=result.model, usage=result.usage,
                          duration_s=round(result.duration_s, 1), output_words=word_count(result.text),
                          error=result.error)


def generate_one(harness: str, case: str, condition: str, trial: int, prompt: str, out: Path,
                 opts: HarnessOptions) -> str:
    result = call(harness, prompt, opts)
    out.mkdir(parents=True, exist_ok=True)
    (out / "output.md").write_text(result.text, encoding="utf-8")
    meta = generation_meta(harness, case, condition, trial, prompt, result)
    (out / "meta.json").write_text(json.dumps(meta.model_dump(), indent=2), encoding="utf-8")
    status = "ok" if result.ok else f"FAILED ({result.error})"
    return f"{harness} {case} {condition} t{trial} {status} {result.duration_s:.0f}s"


def suite_cases_or_exit(suite: Suite) -> None:
    """Stop a command that needs quality cases when the suite has trigger queries only."""
    if not suite.cases_file.exists():
        sys.exit(f"{suite.cases_file.relative_to(ROOT)} does not exist; this suite has trigger queries only")


def cmd_generate(args: argparse.Namespace, opts: HarnessOptions) -> None:
    suite = Suite(skill=args.skill)
    suite_cases_or_exit(suite)
    run = run_dir(suite, args.run_id)
    write_manifest(suite, run, opts)
    cases = cases_or_exit(suite, args.cases)
    guidance = load_guidance(suite)
    if "C" in args.conditions and guidance.skill_body is None:
        sys.exit(f"condition C needs {suite.skill_md.relative_to(ROOT)}")
    files = {case.name: case_files(suite, case) for case in cases}
    tasks = []
    for harness in args.harness:
        for case in cases:
            for condition in args.conditions:
                prompt = build_prompt(case, GUIDANCE[condition](guidance), files[case.name])
                for trial in range(1, args.trials + 1):
                    out = gen_dir(run, harness, case.name, condition, trial)
                    if generation_ok(out):
                        continue
                    tasks.append(partial(generate_one, harness, case.name, condition, trial, prompt, out, opts))
    print(f"generate: {len(tasks)} unit(s) to run in {run.relative_to(ROOT)}")
    parallel(tasks, args.jobs)


def cmd_check(args: argparse.Namespace) -> None:
    suite = Suite(skill=args.skill)
    run = run_dir(suite, args.run_id, must_exist=True)
    rows: list[CheckRow] = []
    for case in load_cases(suite):
        input_words = input_word_count(case_files(suite, case))
        for meta_file in sorted((run / "gen").glob(f"*/{case.name}/*/t*/meta.json")):
            meta = read_model(GenerationMeta, meta_file)
            if meta.ok:
                rows += check_rows(case, meta, read_text(meta_file.parent / "output.md"), input_words)
    (run / "checks.json").write_text(json.dumps([r.model_dump() for r in rows], indent=1), encoding="utf-8")
    failed = sum(not r.passed for r in rows)
    print(f"check: {len(rows)} results, {failed} failed -> {(run / 'checks.json').relative_to(ROOT)}")


def cmd_selftest(args: argparse.Namespace) -> int:
    """Grader self-test: each reference solution passes every check, and each raw
    fixture fails at least one, so the checks are satisfiable and discriminating."""
    suite = Suite(skill=args.skill)
    cases = load_cases(suite)
    errors = 0
    for case in cases:
        files = case_files(suite, case)
        reference = suite.reference_dir / f"{case.name}.md"
        if not reference.exists():
            print(f"FAIL {case.name}: no reference solution at {reference.relative_to(ROOT)}")
            errors += 1
            continue
        ok, line = reference_line(case, read_text(reference), "\n\n".join(text for _, text in files),
                                  input_word_count(files))
        print(line)
        errors += not ok
    errors += selftest_paragraphs()
    errors += selftest_mentions()
    errors += selftest_gates()
    errors += selftest_partial_judgement(cases[0].name if cases else "case", len(load_triggers(suite)))
    errors += selftest_judge_schema()
    print("selftest: ok" if not errors else f"selftest: {errors} failure(s)")
    return 1 if errors else 0


def judge_one(group: str, judge: str, prompt: str, mapping: Mapping[str, str], n_expectations: int,
              out: Path, opts: HarnessOptions) -> str:
    error = None
    for _attempt in range(2):
        result = call(judge, prompt, opts, schema=judge_schema())
        error = result.error or judgement_error(result.structured, list(mapping), n_expectations)
        if result.ok and not error:
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(json.dumps({"judge": judge, "judge_model": result.model, "mapping": dict(mapping),
                                       "usage": dict(result.usage), "result": result.structured}, indent=2),
                           encoding="utf-8")
            return f"{group} judged by {judge} ok"
    return f"{group} judged by {judge} FAILED ({error})"


def cmd_judge(args: argparse.Namespace, opts: HarnessOptions) -> None:
    suite = Suite(skill=args.skill)
    suite_cases_or_exit(suite)
    run = run_dir(suite, args.run_id, must_exist=True)
    judge_opts = opts.with_effort(args.judge_effort)
    cases = cases_or_exit(suite, args.cases)
    template = read_text(suite.judge_template)
    tasks = []
    for harness in args.harness:
        for case in cases:
            files = case_files(suite, case)
            for trial in range(1, args.trials + 1):
                trial_name = f"t{trial}"
                outputs = {}
                for condition in args.conditions:
                    out_dir = gen_dir(run, harness, case.name, condition, trial)
                    if generation_ok(out_dir):
                        outputs[condition] = read_text(out_dir / "output.md")
                if len(outputs) < 2:
                    continue
                for judge in judges_for(harness, args.judge_harness):
                    out = judge_path(run, harness, case.name, trial_name, judge)
                    if judged_conditions(out) != set(outputs):
                        # Each judge sees its own seeded order, so position effects do not repeat
                        # across the panel.
                        mapping = blind_mapping(f"{args.run_id}:{harness}:{case.name}:{trial_name}:{judge}", outputs)
                        prompt = build_judge_prompt(template, case, files,
                                                    {label: outputs[cond] for label, cond in mapping.items()})
                        tasks.append(partial(judge_one, f"{harness} {case.name} {trial_name}", judge, prompt,
                                             mapping, len(case.expectations), out, judge_opts))
    print(f"judge: {len(tasks)} judgement(s) to make")
    parallel(tasks, args.jobs)


def trigger_one(skills: Sequence[str], harness: str, index: int, attempt: int, item: TriggerQuery, out: Path,
                opts: HarnessOptions) -> str:
    """One trigger run, with `skills` linked into the project: the skill under test first, then any
    others it competes with."""
    with tempfile.TemporaryDirectory(prefix="tw-trigger-") as project:
        skills_dir = Path(project) / HARNESS[harness].skills_dir
        skills_dir.mkdir(parents=True)
        for skill in skills:
            (skills_dir / skill).symlink_to(Suite(skill=skill).skill_dir, target_is_directory=True)
        subprocess.run(["git", "init", "-q", project], check=True)
        start = time.monotonic()
        outcome = HARNESS[harness].trigger(skills[0], item.query, project, opts)
    result = TriggerRun(**outcome.model_dump(), harness=harness, index=index, attempt=attempt, query=item.query,
                        should_trigger=item.should_trigger, duration_s=round(time.monotonic() - start, 1))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result.model_dump(), indent=2), encoding="utf-8")
    mark = "hit" if outcome.triggered == item.should_trigger else "MISS"
    return f"{harness} q{index} r{attempt} triggered={outcome.triggered} {mark} ({outcome.ended})"


def cmd_triggers(args: argparse.Namespace, opts: HarnessOptions) -> None:
    suite = Suite(skill=args.skill)
    if not suite.skill_md.exists():
        sys.exit(f"triggers need {suite.skill_md.relative_to(ROOT)}")
    run = run_dir(suite, args.run_id)
    write_manifest(suite, run, opts)
    trigger_opts = opts.model_copy(update={"timeout": args.trigger_timeout})
    skills = [suite.skill, *(s for s in args.with_skills if s != suite.skill)]
    tasks = []
    for harness in args.harness:
        for index, item in enumerate(load_triggers(suite), 1):
            for attempt in range(1, args.trigger_runs + 1):
                out = run / "triggers" / harness / f"q{index:02d}-r{attempt}.json"
                if not out.exists():
                    tasks.append(partial(trigger_one, skills, harness, index, attempt, item, out, trigger_opts))
    print(f"triggers: {len(tasks)} run(s)")
    parallel(tasks, args.jobs)


def report_params(args: argparse.Namespace) -> ReportParams:
    return ReportParams(run_id=args.run_id, harnesses=tuple(args.harness), conditions=tuple(args.conditions),
                        trials=args.trials, judge_harness=args.judge_harness, trigger_runs=args.trigger_runs)


def cmd_report(args: argparse.Namespace) -> int:
    suite = Suite(skill=args.skill)
    run = run_dir(suite, args.run_id, must_exist=True)
    params = report_params(args)
    cases = [c.name for c in cases_or_exit(suite, args.cases)]
    metas = [m for m in (read_model(GenerationMeta, p) for p in sorted((run / "gen").glob("*/*/*/t*/meta.json")))
             if m.harness in params.harnesses and m.case in cases and m.condition in params.conditions]
    stored = CHECK_ROWS.validate_json(read_text(run / "checks.json")) if (run / "checks.json").exists() else ()
    checks = [c for c in stored
              if c.harness in params.harnesses and c.case in cases and c.condition in params.conditions]
    judgements = [j for j in load_judgements(run) if j.harness in params.harnesses and j.case in cases]
    triggers = [t for t in (read_model(TriggerRun, p) for p in sorted((run / "triggers").glob("*/q*.json")))
                if t.harness in params.harnesses]
    lines, summary = report(params, cases, metas, checks, judgements, triggers, len(load_triggers(suite)),
                            manifest=(run / "manifest.json").relative_to(ROOT))
    (run / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (run / "report.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print("\n".join(lines))
    return 0


def cmd_lint(args: argparse.Namespace) -> int:
    suite = Suite(skill=args.skill)
    errors: list[str] = []
    warnings: list[str] = []
    if suite.skill_md.exists():
        text = read_text(suite.skill_md)
        broken = [t for t in relative_links(split_frontmatter(text)[1]) if not (suite.skill_dir / t).exists()]
        yaml = suite.skill_dir / "agents" / "openai.yaml"
        skill_errors, skill_warnings, summary = lint_skill(text, suite.skill, broken,
                                                           read_text(yaml) if yaml.exists() else None)
        errors, warnings = errors + skill_errors, warnings + skill_warnings
        print(summary)
    else:
        warnings.append(f"{suite.skill_md.relative_to(ROOT)} does not exist yet; condition C and triggers will not run")
    cases, case_errors = load_or_error("cases.json", partial(load_cases, suite))
    triggers, trigger_errors = load_or_error("triggers.json", partial(load_triggers, suite))
    missing = {f for case in cases for f in case.files if not (suite.dir / f).exists()}
    data_errors, data_warnings, summary = lint_data(cases, missing, triggers)
    errors, warnings = errors + case_errors + data_errors + trigger_errors, warnings + data_warnings
    print(summary)
    for w in warnings:
        print(f"warning: {w}")
    for e in errors:
        print(f"error: {e}")
    print("lint: ok" if not errors else f"lint: {len(errors)} error(s)")
    return 1 if errors else 0


def cmd_calibrate(args: argparse.Namespace) -> int:
    """Write a blind packet for the human judge check: one random group per case, the skill
    (C) and the short rule (B) shown as X and Y in random order, and a separate answer key."""
    suite = Suite(skill=args.skill)
    run = run_dir(suite, args.run_id, must_exist=True)
    cases = load_cases(suite)
    complete = {(case.name, trial) for case in cases for trial in range(1, args.trials + 1)
                if all((gen_dir(run, args.harness, case.name, c, trial) / "output.md").exists() for c in ("B", "C"))
                and all(judge_path(run, args.harness, case.name, f"t{trial}", j).exists() for j in HARNESSES)}
    picks = calibration_picks(args.run_id, args.harness, cases, args.trials, args.groups, complete)
    packet, key = packet_header(args.run_id, args.harness), key_header(args.run_id, args.harness)
    for number, pick in enumerate(picks, 1):
        case, trial = pick[0], pick[1]
        outputs = {c: read_text(gen_dir(run, args.harness, case.name, c, trial) / "output.md") for c in ("B", "C")}
        judgements = [read_model(StoredJudgement, judge_path(run, args.harness, case.name, f"t{trial}", j))
                      for j in HARNESSES]
        section, row = calibration_group(number, pick, case_files(suite, case), outputs, judgements)
        packet, key = packet + section, key + [row]
    out = run / "calibration"
    out.mkdir(exist_ok=True)
    (out / "packet.md").write_text("\n".join(packet), encoding="utf-8")
    (out / "key.md").write_text("\n".join(key) + "\n", encoding="utf-8")
    print(f"calibrate: {len(picks)} group(s) -> {(out / 'packet.md').relative_to(ROOT)}, "
          f"key in {(out / 'key.md').relative_to(ROOT)}")
    return 0 if len(picks) == args.groups else 1
