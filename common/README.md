# Parcel Shop: a greenline demo

Parcel Shop is a synthetic teaching example, not a client project or an
independent benchmark. Both versions run the same order-to-invoice flow and
quote returns. `good` centralizes shared rules and checks boundaries. `risky`
repeats rules and misses important cases, while its own tests still pass. See
[the shared specification](SPEC.md).

## Clone and run the tests

Use Git and Python 3.12.10. Set `DEMO_URL` to the URL of the demo repository you
received (a local repository path also works). A normal clone fetches the `good`
and `risky` tags. Use those same tag names on both platforms.

PowerShell:

```powershell
git clone $env:DEMO_URL parcel-shop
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
git clone "$DEMO_URL" parcel-shop
cd parcel-shop
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements-tests.txt
git switch --detach good
.venv/bin/python -m pytest -q
git switch --detach risky
.venv/bin/python -m pytest -q
```

The **Functional tests** GitHub Actions workflow runs this pytest suite on push
and pull request. The greenline gate below is run separately.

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
& $greenline compare good risky @gate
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
gate compare good risky
echo "$?" # expected: 1 (candidate B)
```

Exit `1` means the measured risk score exceeds 60. Exit `2` means the run did
not complete successfully. In the `risky` report, look for these two findings:

- **Surviving mutation, `src/parcel_shop/checkout.py:14`:** changing `>` to `>=`
  makes shipping free at exactly €100. Tests reach that line but never check
  the exact boundary, so they pass with the mutant in place.
- **Change simulation, `src/parcel_shop/checkout.py:14`, `delivery.py:11`,
  `invoice.py:15`:** raising the threshold to €200 only in checkout makes a
  €150 local standard order cost €5 to ship while the carrier and invoice still
  say it ships free. The original code agrees on that order. The simulation
  shows what could break in a future edit.
