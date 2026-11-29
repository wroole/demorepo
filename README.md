# Parcel Shop: a greenline demo

Parcel Shop is a synthetic shop for demonstrating greenline. Both versions
implement the same [specification](SPEC.md), from checkout to delivery,
invoicing and returns. They run **the same 65 pytest cases and the same CI
workflow**. One production-only commit raises the greenline risk score from
**17 to 72**.

| Tag | Functional CI | Tests | greenline risk | Gate at 60 |
| --- | --- | ---: | ---: | --- |
| `good` (`f431075`) | [Passed](https://github.com/wroole/demorepo/actions/runs/46245961221) | 65/65 | 17/100 | Pass (exit 0) |
| `risky` (`4d3c538`) | [Passed](https://github.com/wroole/demorepo/actions/runs/46246544465) | 65/65 | 72/100 | Block (exit 1) |

## See what changed

Open the [one-commit GitHub diff](https://github.com/wroole/demorepo/compare/good...risky).
`risky` is the direct child of `good`. Five Python files change under
`src/parcel_shop/`. After cloning, the second command should print nothing and
exit 0 because both the test directory and workflow are identical:

```sh
git diff --stat good risky
git diff --exit-code good risky -- tests/ .github/workflows/tests.yml
```

## Clone and run the tests

Use Git and Python 3.12.10. A normal clone fetches the `good` and `risky` tags.
Use those same tag names on both platforms.

PowerShell:

```powershell
git clone https://github.com/wroole/demorepo.git parcel-shop
Set-Location parcel-shop
py -3.12 -m venv .venv
$python = '.\.venv\Scripts\python.exe'
& $python -m pip install -r requirements-tests.txt
git switch --detach good
& $python -m pytest -q
git switch --detach risky
& $python -m pytest -q
```

Linux/macOS:

```sh
git clone https://github.com/wroole/demorepo.git parcel-shop
cd parcel-shop
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements-tests.txt
git switch --detach good
.venv/bin/python -m pytest -q
git switch --detach risky
.venv/bin/python -m pytest -q
```

The **Functional tests** GitHub Actions workflow runs this pytest suite on push
and pull request. The greenline gate is a separate command.

## Run the same gate for both versions

Install the pinned greenline build in the same environment with
`& $python -m pip install -r requirements-greenline.txt` (PowerShell) or
`.venv/bin/python -m pip install -r requirements-greenline.txt` (Linux/macOS).
The seven checks below use rule-based mutations and need no Perun key.

```powershell
$greenline = '.\.venv\Scripts\greenline.exe'
$checks = 'mutation,duplication,scattering,change_sim,empty_tests,crap,no_coverage'
$gate = @('--checks', $checks, '--seed', '0', '--max-mutants', '60', '--fail-above', '60', '--verbose')
& $greenline check good @gate
$LASTEXITCODE  # expected: 0
& $greenline check risky @gate
$LASTEXITCODE  # expected: 1
& $greenline compare good risky @gate --top 1
$LASTEXITCODE  # expected: 1 (candidate B)
```

```sh
checks=mutation,duplication,scattering,change_sim,empty_tests,crap,no_coverage
gate() {
  .venv/bin/greenline "$@" --checks "$checks" --seed 0 --max-mutants 60 --fail-above 60 --verbose
}
gate check good
echo "$?" # expected: 0
gate check risky
echo "$?" # expected: 1
gate compare good risky --top 1
echo "$?" # expected: 1 (candidate B)
```

Exit `1` means the measured risk exceeds 60. Exit `2` means the run did not
complete. `--top 1` only limits the displayed findings; the gate uses the full
report. Remove it to see every finding.

## What greenline found

- **Three copies of the free-delivery rule.** `good` uses one shared decision.
  `risky` copies it into `src/parcel_shop/checkout.py:14`, `delivery.py:11`,
  and `invoice.py:15`. Greenline temporarily raised the threshold from €100 to
  €200 only in checkout. A €150 local standard order went from free to a €5
  shipping charge while delivery and the invoice still said it was free. This
  is an executed simulation of a future edit; the original three paths agree
  on that order.
- **A tested line with a missed case.** `src/parcel_shop/delivery.py:18` adds a
  shortcut for remote express orders. Greenline changed `and` to `or` there
  and all **13 covering tests** still passed. A separate specification probe
  showed the unmutated candidate already quotes **one day instead of two** for
  a 6 kg remote express parcel. The shared suite tests heavy standard parcels
  and light express parcels, so that combination goes unchecked.
