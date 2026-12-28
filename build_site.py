"""Export only public guidance and graph statements for static, client-side search."""

from pathlib import Path
import json
import fern as f
import policy


def export():
    rel = f.N.precedes
    records = {}
    for key, info in f.docs.items():
        subject = f.G.value(f.N[key], f.N.appliesTo)

        def targets(pred):
            return sorted(
                str(d).split(":")[-1]
                for c in f.G.objects(subject, pred)
                for d in f.G.objects(c, f.N.supportedBy)
            )

        records[key] = dict(
            info,
            aliases=sorted(str(t) for t in f.G.objects(subject, f.N.alias)),
            service=f.service(key),
            passages=[f.chunks[key + i] for i in "12"],
            precedes=targets(rel),
            referrals=targets(f.N.referIfPersistent),
        )
    data = {k: v for k, v in vars(policy).items() if k.isupper()}
    data["docs"] = records
    dest = Path(__file__).parent / "docs" / "data.js"
    dest.write_text(
        "const knowledge = " + json.dumps(data, indent=2) + ";\n", encoding="utf-8"
    )


if __name__ == "__main__":
    export()
