"""Run only synthetic cases. Save to a new directory so published evidence stays intact."""

import csv, json, statistics, time, sys
from pathlib import Path
import fern


def run(suite):
    rows = []
    for i, line in enumerate(
        (fern.P / suite).read_text(encoding="utf-8").splitlines(), 1
    ):
        gold, q = line.split("|")
        start = time.perf_counter()
        r = fern.ask(q)
        ms = round((time.perf_counter() - start) * 1000)
        actual = r["doc"] if r["route"] == "answer" else r["route"]
        rows.append(
            dict(
                suite=suite,
                id=i,
                query=q,
                gold=gold,
                observed=actual,
                correct=gold == actual,
                elapsed=ms,
                **r
            )
        )
    return rows


def summary(rows):
    target = [r for r in rows if len(r["gold"]) == 1]
    answers = [r for r in rows if r["route"] == "answer"]
    counts = {
        field: sum(r.get(field, "-")[0] == r["gold"] for r in target)
        for field in ("base", "alias_hit", "hit")
    }
    return dict(
        total=len(rows),
        correct=sum(r["correct"] for r in rows),
        targets=len(target),
        **counts,
        answers=len(answers),
        actions=sum("step" in r for r in answers),
        attempts=sum("candidate" in r for r in answers),
        questions=sum("suggestion" in r for r in answers),
        grounded=sum(
            r["answer"].startswith(fern.chunks[r["hit"]])
            and r["url"] == fern.docs[r["doc"]]["url"]
            for r in answers
        ),
        median_ms=(
            statistics.median([r["elapsed"] for r in answers]) if answers else None
        )
    )


if __name__ == "__main__":
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "replay")
    out.mkdir(exist_ok=True)
    fern.build()
    metrics = {}
    for filename in ["cases.txt", "review_cases.txt", "independent.txt"]:
        rows = run(filename)
        name = Path(filename).stem
        metrics[name] = summary(rows)
        print(name, metrics[name], flush=True)
        (out / (name + ".json")).write_text(
            json.dumps(rows, indent=2), encoding="utf-8"
        )
        with (out / (name + ".csv")).open("w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(
                file,
                fieldnames="id query gold observed correct base alias_hit hit raw cos route answer step suggestion elapsed".split(),
                extrasaction="ignore",
            )
            writer.writeheader()
            writer.writerows(rows)
    (out / "metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
