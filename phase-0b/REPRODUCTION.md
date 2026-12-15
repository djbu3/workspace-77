# Reproducing the movement audit

The release is relative to [the Phase 0 snapshot](https://github.com/djbu3/workspace-77/commit/bef2d9625483b250a2a44eef7edc02216fb4ceb4). The [original verifier specification](../VERIFIER_SPEC.md) and [frozen SHA-256 manifest](../evidence/freeze.json) still apply. The authoritative inputs are the 14 [tasks](../evidence/tasks.csv), not a new sample. All paths below start at the repository root. Use a fresh working copy to keep an archived observation intact.

## Audit the release without KiCad or a network

Use Python 3.14 with assertions enabled. The first command checks the release files. The final check is specific to the archived counts. The next commands verify all stored full reports and recompute the tables with the Python standard library. The report files contain source design identifiers and KiCad diagnostics. No original PCB binaries, complete board graphs, held-out boards or modified designs are distributed here.

```sh
sha256sum -c SHA256SUMS
python3 phase-0b/code/audit_archive.py
python3 phase-0b/code/analyze.py
python3 phase-0b/code/totals.py
python3 phase-0b/code/topology.py
python3 phase-0b/code/diagnostic_audit.py
python3 phase-0b/code/figures.py
python3 phase-0b/code/release_check.py
```

The figure script regenerates the offline HTML, editable SVG and double-resolution PNG files using system librsvg 2, Cairo, GObject and DejaVu Sans. Font rendering can change the PNG byte hashes across hosts. Open [MOVEMENT_HEATMAPS.html](MOVEMENT_HEATMAPS.html) in an extracted repository. The interactive figures work offline. The separate file links require the adjacent figures directory.

[checks.jsonl](data/checks.jsonl) stores the frozen verdict including input, refill, graph and manifest digests, error-key deltas, graph contact changes and the raw DRC digest. Each comparison with repeat equal to 1 uses its own refilled reference. [drc.xz](data/drc.xz) is a single XZ stream. Each JSON header line contains the ID, integer coordinates, repeat flag and byte length, immediately followed by that many unmodified KiCad JSON bytes. The optional query below retrieves an example using the one-based heatmap number and integer grid position. A final 1 requests a repeat if available.

```sh
python3 phase-0b/code/audit_archive.py 14 0 -18
python3 phase-0b/code/audit_archive.py 1 0 2 1
```

## Re-run the native experiment

Use a Linux x86-64 host compatible with the pinned [Ubuntu packages](../evidence/debs.tsv), system Python 3.14 and the dependencies described in the [original environment](../DATASET_AUDIT.md#environment-and-reproduction). The KiCad adapter uses system Python. The gate and family analysis use the virtual environment. The commands below need network access only to install missing packages and fetch the explicitly listed development files. The previous full corpus replay is unnecessary.

```sh
uv venv --python /usr/bin/python3 .venv
uv pip install --python .venv/bin/python shapely==2.2.0 numpy==2.5.5 networkx==3.7
python3 scripts/debs.py
python3 phase-0b/code/prepare_inputs.py
python3 phase-0b/code/stage.py work/pilot-inputs --fresh
cp phase-0b/data/lattice.csv work/observed.csv
.venv/bin/python phase-0b/code/sweep.py --replay "$PWD/work/observed.csv"
.venv/bin/python phase-0b/code/outline.py
(
    cd work/lab
    scripts/k9 py ../../phase-0b/code/native_grid.py
    scripts/k9 py ../../phase-0b/code/copper.py
    scripts/k9 py ../../phase-0b/code/masks.py
    scripts/k9 py ../../phase-0b/code/rigid.py
)
.venv/bin/python phase-0b/code/families.py
.venv/bin/python phase-0b/code/residual.py
.venv/bin/python phase-0b/code/confirm.py
.venv/bin/python phase-0b/code/archive.py
python3 phase-0b/code/audit_archive.py
python3 phase-0b/code/analyze.py
python3 phase-0b/code/totals.py
python3 phase-0b/code/topology.py
.venv/bin/python phase-0b/code/counterchecks.py
.venv/bin/python phase-0b/code/sc1_repeat.py
.venv/bin/python phase-0b/code/stability.py
.venv/bin/python phase-0b/code/path_control.py
.venv/bin/python phase-0b/code/archive_sc1.py
python3 phase-0b/code/diagnostic_audit.py
python3 phase-0b/code/figures.py
```

The offline alternative for prepare_inputs.py takes the earlier working root as a positional argument. It copies only the listed pilot files, rebuilds their exports and checks the geometry hashes. This was tested with the local pinned checkout. A clean network fetch was not independently repeated. An earlier working root with the exact geometry, KiCad and cached trial graphs can also be passed directly to stage.py without the fresh flag. That was the initial run here. Reused Phase 0 verdicts are linked to the archived raw CLI reports and the prior graph SHA-256 values. Regeneration with the fresh flag recomputes those trials.

No pilot needs corpus-wide board reads. The isolated manifest is an empty array because the untouched common module imports it, and neither judge.check nor native refill uses its entries. Only the frozen partition and provenance metadata are needed to enforce membership and input hashes. The source files are read through a development-only allowlist. The checker changes working directory on import, so use an absolute replay filename. The staging and analysis scripts verify the manifest digest `d48bb091dfaaae2b80c3bad99904eaa25e23aac08571974d6058b62be876bf98`. Keep assertions enabled.

## Evaluation order, restarts and scope

The archived point list is the precise diagnostic sampling specification. It captures proposal cache hits, initial timing probes, nearby moves and the strict interior of the displacement disks for successful nonzero proposals, selected long moves, negative control probes, and all points surviving the [necessary tests](NEGATIVE_WITNESSES.md). The pilot run began with a bounded exploratory prefix of [sweep.py](code/sweep.py) and used [residual.py](code/residual.py) with its diagnostics option. Those probes were selected adaptively. They are useful for falsification and can bias rates. Replaying the listed coordinates exactly avoids dependence on cache order or which interrupted process finished first.

* Each first-pass cache key consists of the frozen task's board ID, x and y. There is exactly one task per board. A completed result needs a verdict. The separate replay cache is scoped by a different root, includes its own unchanged references and rehashes the raw edits. Identical selections and seed ties reuse trials.
* The original KiCad launcher, native adapter and judge stay byte-identical. In each gate invocation the frozen checker rewrites only placement coordinates in original bytes, restores project files, fills zones, extracts its graph, runs full all-severity DRC and checks inventory, target, opens, contacts, new markers and totals. A second process repeats positive sites. The primary check and its repeat use the same KiCad implementation and distinct configurations.
* [Process failures](data/interrupted.jsonl) record missing verdicts for the retry wrapper. It saves partial files under work/lab and starts a clean invocation. A crash is never a negative witness. Re-running the sweep or residual command resumes at missing verdicts. Use confirm.py again after completion to cover every primary pass. The follow option can run concurrently in a separate process.
* To request raw DRC counts even for points with a negative witness, run `.venv/bin/python phase-0b/code/sweep.py` without a replay set or limit. It enumerates the entire product, retaining the original hard boundary rejection. Follow with the confirmation, archive and analysis steps. Expect substantially higher runtime and disk use. Such an extension changes the observation set for rewards A through C.
* Fresh native runs can differ in timestamps, fill serialization, warning ordering or capped diagnostic membership. Compare the verdicts, failure reasons, contact changes and exact marker deltas. Equality of counts alone does not demonstrate reproducibility. The archived reports and original verifier hashes are the record of this run.

The optional [browser test](code/browser.mjs) uses the [Phase 0 locked Node dependencies](../scripts/qa/package-lock.json) in work/qa with their bundled Chromium libraries, as in [the preceding test](../scripts/test_gallery.sh). It runs without network access and checks both plotted coordinate transforms, selected methods, navigation, figure labels, and mobile page width. Results are in [browser.json](data/browser.json).

## Additional checks after the primary run

The auxiliary scripts start from the [recorded counterexamples](data/examples.json). The original primary summaries always remain separate. Use the same absolute path for comparisons where possible. Exact KiCad marker attribution can depend on execution context. Different paths can change outcomes even for byte-identical refilled input files. This is an empirical limitation on exact reproduction across machines.

1. [counterchecks.py](code/counterchecks.py) reruns the selected primary rejections in a different cache, once per distinct input. Each [record](data/counterchecks.csv) includes a SHA-256 for the raw report. [counterchecks.xz](data/counterchecks.xz) contains a JSON header with the verdict and byte count followed by the exact report.
2. [sc1_repeat.py](code/sc1_repeat.py) retains that second reference for moco-sc1. It reuses the already observed secondary baseline, finishes the 75 survivors and sends only its passes to a third independent cache. [archive_sc1.py](code/archive_sc1.py) compares native graphs, input hashes and reports and writes [sc1.xz](data/sc1.xz) with the same framing, plus the run number and report digest. The repeated baseline in the two archives is one observation.
3. [stability.py](code/stability.py) uses a fixed batch size per arm. One arm copies each normalized board from the secondary cache into new working directories and reruns the CLI without refilling. The other invokes the entire frozen gate in fresh directories. [stability.xz](data/stability.xz) records each by mode, pair and coordinates. Only full runs include a verdict. [path_control.py](code/path_control.py) uses ten different directory prefixes with the same pair of normalized inputs. [path_control.xz](data/path_control.xz) records the prefix length, y and report byte count. These controls are deliberately repeated measurements. They are never mixed with unique movement counts.
4. [diagnostic_audit.py](code/diagnostic_audit.py) checks report bytes and deltas against these logs, regenerates [marker changes](data/control_changes.csv) and [moco-sc1 attribution](data/attribution.csv), and compares each primary winner and its independent replay. The auxiliary controls were chosen after inspecting failure examples. Their frequencies indicate sensitivity under these particular runs. They cannot estimate deployment probabilities.

For exact snapshot audits use the release files before a clean rerun. The supplemental scripts check the observed primary classification and may stop on a changed first-pass outcome. Preserve such differences as replication findings.
