# Roadmap: built items

The finished items of [ROADMAP.md](../ROADMAP.md), each word for word as it stood (only its
relative links fixed for this folder), in the roadmap's order. In the roadmap each leaves a
one-line stub that links here. Items only partly built stay in the roadmap in full, and the
questions still open in these notes are gathered in [QUESTIONS.md](../QUESTIONS.md).

## A. Top priority: crashes, timeouts, broken builds and bugs

### N1. Check that all nine regression suites pass, and run them in one command

- <a id="n1"></a>N1. **Check that all nine regression suites pass, and run them in one command
  (S).** Added 9 December 2026, from the Claude sessions of 26–27 September 2026 that landed the
  last patches: "I didn't re-run that test after the rename." (`learning_regression.py`, in
  `d3a1bb5`) and "`python tests/micro_regression.py` failed because it calls `cl` and that isn't
  on PATH in this shell." (the combat patch, committed as `f21b3c6`).
  - The suites compile pieces of the bot with fakes for BWAPI, using `cl` (two fall back to
    `g++`). Most sessions that landed patches ran only some of them, or loaded Visual Studio's
    `vcvars` by hand first. The README lists seven of the nine: `placement_regression.py` and
    `learning_regression.py` are missing.
  - Run every suite once on `main` and fix any that fail. As far as the sessions show, the
    3 October combat change and `learning_regression.py` after its Windows rename were never run.
  - One command runs all nine, loads the Visual Studio build tools itself when `cl` isn't on
    PATH, and says which suites passed. The README names it and all nine suites.
  - **Done when:** that command, started from a plain shell, reports nine suites passed on
    `main`, and the README lists it.
  - ✅ **Built (11 December 2026).** `python tests/run_all.py` runs every `tests/*_regression.py`
    and prints one line per suite (passed, failed with its exit code, or timed out) and a total.
    When `cl` isn't on PATH it finds Visual Studio's C++ tools with `vswhere` and loads
    `vcvars32.bat` for the suites itself, so it works from Git Bash or a plain PowerShell. A
    failed suite prints the last 40 lines of its output; the command exits non-zero if any suite
    fails or runs past 10 minutes. Words after the command pick suites by name
    (`python tests/run_all.py micro mining`).
    - **Nothing to fix:** all nine suites pass on `main` (`50913b4`), the 3 October combat
      change (`micro_regression.py`) and `learning_regression.py` after its rename included. No
      suite leaves files in the repo.
    - **The numbers:** the nine suites take about 19 s together on this PC, 1–4 s each, most of
      it `cl`.
    - **Tests:** the runner itself was checked in a scratch copy with a passing, a failing and a
      hanging fake suite: it reported 1 of 3 passed, showed the failure's traceback, cut the
      hanging one off at its timeout, and exited 1. Run from Git Bash (9 of 9 passed) and from
      a plain PowerShell (2 of 2, with a filter).
    - **Try by hand:** `python tests/run_all.py` from any shell in the repo.
    - **The README** now names the command and lists all nine suites, `placement_regression.py`
      and `learning_regression.py` included.

## B. Small improvements

## C. Bigger improvements

## D. New strategies and features (last)

## E. Lower priority for now
