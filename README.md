# Parcel Shop demo: creating the Git refs

The `parcel-shop-demo` folder on the desktop is the complete `good` project and
the intended root of the new Git repository. `snapshot-risky/` in this kit is
the complete candidate, with the same public API and specification. The kit
also contains the [measurements](reports/README.md), [demo script](DEMO_SCRIPT.md)
and the source files for regenerating either snapshot. Keep the kit outside the
repository you publish.

## Create both versions locally

Run these once with your normal Git identity. `main` contains the baseline;
`demo-risky` is its child. The `good` and `risky` tags give the demo commands
stable names and avoid ambiguity with branch names. The candidate worktree
starts with only Git metadata so its commit matches the complete risky snapshot.

### PowerShell (from any folder)

```powershell
$desktop = [Environment]::GetFolderPath('DesktopDirectory')
$repo = Join-Path $desktop 'parcel-shop-demo'
$kit = Join-Path $desktop 'parcel-shop-demo-kit'
$candidate = Join-Path $kit 'risky-worktree'
git -C $repo init -b main
git -C $repo add --all
git -C $repo commit -m 'Add Parcel Shop baseline'
git -C $repo tag good
git -C $repo worktree add --no-checkout -b demo-risky $candidate main
py -3.12 (Join-Path $kit 'stage_candidate.py') (Join-Path $kit 'snapshot-risky') $candidate
git -C $candidate add --all
git -C $candidate diff --cached --stat
git -C $candidate commit -m 'Add the risky Parcel Shop version'
git -C $candidate tag risky
git -C $repo log --oneline --decorate --all
```

### Linux/macOS (with both folders under `~/Desktop`)

```sh
repo="$HOME/Desktop/parcel-shop-demo"
kit="$HOME/Desktop/parcel-shop-demo-kit"
candidate="$kit/risky-worktree"
git -C "$repo" init -b main
git -C "$repo" add --all
git -C "$repo" commit -m 'Add Parcel Shop baseline'
git -C "$repo" tag good
git -C "$repo" worktree add --no-checkout -b demo-risky "$candidate" main
python3.12 "$kit/stage_candidate.py" "$kit/snapshot-risky" "$candidate"
git -C "$candidate" add --all
git -C "$candidate" diff --cached --stat
git -C "$candidate" commit -m 'Add the risky Parcel Shop version'
git -C "$candidate" tag risky
git -C "$repo" log --oneline --decorate --all
```

`stage_candidate.py` accepts only a fresh worktree containing its `.git` pointer
and uses the same allowlist as the materializer. Before committing, the staged
diff should include deletion of `src/parcel_shop/policy.py` (the common policy
is replaced by local rules in the candidate). Keep the two tags on the commits
created above when publishing.

## Verify the committed refs

Install the pinned dependencies from the standalone [`README.md`](../parcel-shop-demo/README.md).
You can run its three gate commands individually, or use the verifier in this
kit. It runs all three requests three times, checks completeness and hashes,
and saves the real JSON reports and a run log in a new directory outside the repo.
Use the Python from the environment where you installed greenline:

```powershell
& (Join-Path $repo '.venv\Scripts\python.exe') (Join-Path $kit 'verify_refs.py') $repo (Join-Path $kit 'tagged-runs')
```

```sh
"$repo/.venv/bin/python" "$kit/verify_refs.py" "$repo" "$kit/tagged-runs"
```

## Publish (optional)

Create an empty GitHub repository. In the `parcel-shop-demo` directory, add the
new URL as `origin`, then run:

```sh
git push -u origin main
git push -u origin demo-risky
git push origin good risky
```

Open **Actions → Functional tests** after both branch pushes. Match each run's
commit to `git rev-parse good` or `git rev-parse risky` before sharing the links.
Those links and statuses come from GitHub after the runs finish.

## Rebuild either standalone directory

From the kit, `py -3.12 materialize.py good PATH` and
`py -3.12 materialize.py risky PATH` create fresh folders on Windows. On
Linux/macOS use `python3.12` instead. Use a path that does not exist. The
materializer copies only declared files and does not run Git.
