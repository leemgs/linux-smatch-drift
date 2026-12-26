# Linux 7.4 (2026-12-20) × Smatch 2026-11 — raw run records (R3 anchor)

Executed 2026-12-26 on a 4-vCPU / 4 GiB x86_64 container. Nothing in this directory
was edited after capture (the only later edit is this README's module count, corrected in the R4 revision; the raw logs, configs, and version/toolchain records are untouched); `SHA256SUMS` pins every file. Environment, exact commands,
and the Smatch revision are recorded in `toolchain-and-environment.txt` and
`smatch-version.txt`.

| File | What it is |
|---|---|
| `linux74-defconfig-smatch.log.gz` | Raw output of `make ARCH=x86_64 -j4 C=1 CHECK=<smatch wrapper>` on `x86_64_defconfig` of Linux 7.4 (`linux-7.4.tar.xz`, SHA-256 `59e4a449…5db6`). Includes kbuild `CC`/`CHECK` lines, Smatch diagnostics (`file:line func() sev: msg`), kbuild error lines for Smatch internal aborts, and `===CHUNK_START/END===` markers from resuming `make` in ≤265 s blocks. |
| `linux74-defconfig-retry.log.gz` | Single-file `C=2 -j1` retries of four files whose Smatch process had been OOM-killed during the parallel run (`i9xx_wm.c`, `intel_display.c`, `mlme.c`, `nl80211.c`). |
| `linux74-defconfig-recheck.log.gz` | Determinism re-check: `make ARCH=x86_64 -j4 C=2 CHECK=<smatch wrapper> mm/ kernel/irq/ sound/core/seq/` on the already-built tree (108 files). |
| `linux74-allmod-matched.log.gz` | Matched-subsystem scope: `make ARCH=x86_64 -k -j4 C=1 CHECK=<smatch wrapper> mm/ kernel/irq/ sound/core/seq/ drivers/net/ethernet/broadcom/bnx2x/ fs/smb/client/ <103 drivers/media/rc/*.o targets that exist at the same path in 7.4>` on `allmodconfig` (GCC plugins, WERROR and BTF disabled — see `toolchain-and-environment.txt`). |
| `linux74-allmod-retry.log.gz` | Single-file `C=2 -j1` retries of the four Smatch-aborted files of that scope (`bnx2x_main.c`, `bnx2x_cmn.c`, `smb2inode.c`, `fs_context.c`). |
| `config-7.4.0-x86_64-defconfig` | Exact `.config` of the primary run (`make ARCH=x86_64 x86_64_defconfig`, 1,648 `=y`, 15 `=m`; `grep -c '=m'` gives 16 because a string option line contains `=m`). |
| `config-7.4.0-x86_64-allmod` | Exact `.config` of the matched-subsystem run (`allmodconfig` minus GCC plugins / WERROR / BTF). |
| `smatch-version.txt` | Smatch commit `b8652e7d…` (branch `origin/devel`, 2026-11-12), `--version` output, submodule SHAs, checker flags. |
| `toolchain-and-environment.txt` | Compiler (conda-forge gcc 16.2.0), binutils 2.46.1, kernel tarball hash, exact commands, Smatch guards. |

## Log grammar (2026 Smatch)

* Diagnostic: `path/file.c:<line> <func>() <error|warn|info>: <message>`
  (2012 logs used the older `file +line func(line) sev: msg` spelling).
* `  CHECK   path/file.c` — kbuild printed this before invoking Smatch on that file.
* `SMATCH_ABORT rc=<n> args=<c_flags> <file>.c` — written by the thin kbuild wrapper
  (`smatch_check.sh`) when Smatch exited non-zero (its own OOM guard, 60 s implication
  guard, xalloc failure, or a signal); the preceding `parse error:` line names the
  function. Aborted files are listed in `data/derived/linux74_aborted_files.csv`.
* Non-diagnostic stderr lines such as `./include/trace/events/vmscan.h:151:1: error:
  too long token expansion` (Sparse pre-processor) and kbuild `Error`/`Terminated`
  lines are ignored by the parser; only the diagnostic grammar is counted.

## Reproduce the derived numbers

```bash
python3 scripts/analyze_linux74.py        # -> data/derived/linux74_*, longitudinal_*, fate_*, matched_*
python3 scripts/test_parser.py            # asserts the published counts
```
The source-symbol presence check (`function_symbol_present_74`) reads the extracted
Linux 7.4 tree; pass `--tree /path/to/linux-7.4` when it is not at the default path.
