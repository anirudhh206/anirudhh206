"""Build the profile plates into assets/dossier/.

Every plate is written twice: a wide version for desktop and a "-narrow" version for phones,
which the README serves with <source media="(max-width: 640px)">.

Run:  python tools/build_dossier.py [plate ...]
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from functools import partial  # noqa: E402

from dossier import activity, banner, projects, sections  # noqa: E402
from dossier.kit import ASSETS, NARROW, WIDE, load_fonts  # noqa: E402

PLATES = {
    "banner": banner.build,
    "domains": sections.build_domains,
    **{f"project-{key}": partial(projects.build, key=key) for key in projects.PROJECTS},
    "archive": sections.build_archive,
    "experiments": sections.build_experiments,
    "environment": sections.build_environment,
    "open-source": sections.build_open_source,
    "activity": activity.build,
    "footer": sections.build_footer,
}


def main(selected):
    unknown = [name for name in selected if name not in PLATES]
    if unknown:
        raise SystemExit(f"Unknown plate(s): {', '.join(unknown)}. Choose from: {', '.join(PLATES)}")
    ASSETS.mkdir(parents=True, exist_ok=True)
    fonts = load_fonts()
    for name in selected or PLATES:
        for width, suffix in ((WIDE, ""), (NARROW, "-narrow")):
            target = ASSETS / f"{name}{suffix}.svg"
            target.write_text(PLATES[name](fonts, width), encoding="utf-8")
            print(f"wrote {target.relative_to(ASSETS.parent.parent)} ({target.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main(sys.argv[1:])
