# Linux 7.4 (2026-12-20) × Smatch 2026-11 — ARM64 run records (R5)

Executed 2026-12-26 on the same 4-vCPU / 4-GiB x86_64 container as the x86_64 anchor,
with the same Smatch commit `b8652e7d47daef1ff8e24ad23f2684d3ac284eab` and the same
Linux 7.4 tarball (SHA-256 `59e4a449…5db6`), cross-compiled with conda-forge
`aarch64-conda-linux-gnu-gcc 16.2.0` (`CROSS_COMPILE=aarch64-linux-gnu-`, `ARCH=arm64`,
`arm64 defconfig`). Nothing in this directory was edited after capture; `SHA256SUMS`
pins every file. Exact commands are in `toolchain-and-environment.txt`.

| File | What it is |
|---|---|
| `linux74-arm64-defconfig-smatch.log.gz` | Raw output of `make ARCH=arm64 CROSS_COMPILE=aarch64-linux-gnu- -k -j3 C=1 CHECK=<smatch wrapper>` over the 15-directory ARM64 embedded scope (`mm/`, `kernel/`, `arch/arm64/kernel/`, `arch/arm64/mm/`, `drivers/{gpio,i2c,spi,watchdog,dma,mmc,regulator,clk,pinctrl,soc,tty}/`). Includes kbuild `CC`/`CHECK` lines, Smatch diagnostics (`file:line func() sev: msg`), `SMATCH_ABORT` wrapper lines for aborted files, and `===CHUNK_START/END===` markers from resuming `make` in ≤270 s blocks. |
| `linux74-arm64-defconfig-retry.log.gz` | Single-file `C=2 -j1` retries of the three Smatch-aborted `kernel/bpf/` files (`fixups.c`, `syscall.c`, `verifier.c`); all three still abort at Smatch's own guards. |
| `linux74-arm64-defconfig-recheck.log.gz` | Determinism re-check: `make ARCH=arm64 … -j3 C=2 CHECK=<wrapper> arch/arm64/mm/ drivers/gpio/ drivers/watchdog/` on the already-built tree (110 files). |
| `config-7.4.0-arm64-defconfig` | Exact `.config` (`make ARCH=arm64 CROSS_COMPILE=aarch64-linux-gnu- defconfig`; 3,310 `=y`, 1,592 `=m`, 5,039 not set; little-endian, `CONFIG_ARM64=y`, `CONFIG_64BIT=y`). |
| `smatch-version.txt` | Smatch commit `b8652e7d…` (identical to the x86_64 anchor), `--version`, submodule SHA, arm64 kbuild CHECKFLAGS (`--arch=arm64 -mlittle-endian -m64`). |
| `toolchain-and-environment.txt` | Cross compiler, binutils, exact commands, scope definition, observed Smatch guards. |

## Scope and completeness (as recorded in the logs)

* 1,887 distinct C files attempted, **1,884 completed**, 3 aborted inside Smatch's own
  guards (`kernel/bpf/fixups.c`, `kernel/bpf/syscall.c`, `kernel/bpf/verifier.c` —
  state-count OOM / xalloc OOM; partial diagnostics kept, aborted files excluded from
  completed counts).
* The scope is the *built-in* (`obj-y`) objects of those 15 directories under
  `arm64 defconfig`; loadable-module (`=m`) objects of the same directories are not
  part of this run. The x86_64 anchor in `../linux74/` is a full `x86_64_defconfig`
  build (2,994 files).

## Log grammar (2026 Smatch)

* Diagnostic: `path/file.c:<line> <func>() <error|warn|info>: <message>`.
* `  CHECK   path/file.c` — kbuild printed this before invoking Smatch on that file.
* `SMATCH_ABORT rc=<n> args=<checkflags> <c_flags> <file>.c` — written by the thin
  kbuild wrapper when Smatch exited non-zero (state-count OOM, 60 s implication guard,
  xalloc `out of memory`, or a signal); the preceding `parse error:` / `out of memory`
  line names the cause. Aborted files are listed in `data/derived/arm64_aborted_files.csv`.
* Non-diagnostic lines (kbuild `CC`/`AR`/`Error`/`Terminated`, container `whoami:`
  noise, the kbuild `Killed` line) are ignored by the parser; only the diagnostic
  grammar is counted.

## Reproduce the derived numbers

```bash
python3 scripts/analyze_arm64.py     # -> data/derived/arm64_*.csv (no source tree needed)
python3 scripts/test_parser.py       # asserts the published counts (R2 + R3 + R4 + R5)
```
