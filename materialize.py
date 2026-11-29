"""Write one standalone shop snapshot to a new directory."""

import argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parent
COMMON = (
    ".gitattributes",
    ".gitignore",
    ".github/workflows/tests.yml",
    "README.md",
    "SPEC.md",
    "pyproject.toml",
    "requirements-greenline.txt",
    "requirements-tests.txt",
    "src/parcel_shop/__init__.py",
    "src/parcel_shop/catalog.py",
    "src/parcel_shop/models.py",
    "src/parcel_shop/money.py",
    "src/parcel_shop/orders.py",
    "src/parcel_shop/terms.py",
    "tests/test_checkout_and_delivery.py",
    "tests/test_invoice.py",
    "tests/test_money.py",
    "tests/test_orders.py",
    "tests/test_returns.py",
)
VERSION_FILES = (
    "src/parcel_shop/checkout.py",
    "src/parcel_shop/delivery.py",
    "src/parcel_shop/discounts.py",
    "src/parcel_shop/invoice.py",
    "src/parcel_shop/returns.py",
    "tests/test_policies.py",
)
VERSIONS = {
    "good": (*VERSION_FILES, "src/parcel_shop/policy.py"),
    "risky": VERSION_FILES,
}


def materialize(version: str, destination: Path) -> Path:
    if destination.exists() or destination.is_symlink() or destination.is_junction():
        raise ValueError(f"Destination already exists: {destination}. Choose a new directory.")
    destination = destination.resolve()
    if destination.is_relative_to(ROOT):
        raise ValueError("Choose a destination outside the demo recipe directory.")

    sources = {name: ROOT / "common" / name for name in COMMON}
    sources.update({name: ROOT / "variants" / version / name for name in VERSIONS[version]})
    files = {}
    for name, source in sources.items():
        if not source.is_file() or source.resolve() != source:
            raise ValueError(f"Missing or linked demo source: {source.relative_to(ROOT)}")
        files[name] = source.read_text(encoding="utf-8")

    # Claim the directory before writing so two invocations cannot mix versions.
    destination.mkdir(parents=True, exist_ok=False)
    for name, text in files.items():
        target = destination / name
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("x", encoding="utf-8", newline="\n") as stream:
            stream.write(text)
    return destination


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("version", choices=VERSIONS)
    parser.add_argument("destination", type=Path, help="new directory for the standalone project")
    args = parser.parse_args()
    try:
        destination = materialize(args.version, args.destination)
    except (OSError, ValueError) as error:
        parser.exit(1, f"Unable to materialize the demo: {error}\n")
    print(f"Wrote the {args.version} Parcel Shop snapshot to {destination}")


if __name__ == "__main__":
    main()
