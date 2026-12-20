# ub-mode

`ub-mode` is an agent skill that enforces disciplined software engineering principles when writing or changing code. It is loosely based on portions of [@poteto](https://github.com/poteto)'s rules (`poteto-mode` / `pstack`), reduced and paired with deterministic quality-gate tools:

1. **First Make it Work** — Laziness Protocol, Foundational Thinking, TDD, Redesign From First Principles, Attack the Premise, Subtract Before You Add, Outcome-Oriented Execution, Build the Lever, and Architecture (Model the Domain, Boundary Discipline, Type System Discipline, Make Operations Idempotent, Separate Before Serializing Shared State).
2. **Then Make it Right** — Fix Root Causes, Sequence Work into Verifiable Units, Test Behavior (Not Implementation), [Crapper](https://github.com/unclebob/crapper) (`CRAP < 10`), [Dryer](https://github.com/unclebob/dryer) (duplication `< 0.8`), [Mutator](https://github.com/unclebob/mutator) (cover the uncovered, kill the survivors, delete dead code), and Refactoring.
3. **Practice** — Keep a Log, Guard the Context Window, Worktree Cleanup, and Commit and Push in small ordered commits.

## Companion Tool Repositories

`ub-mode` relies on deterministic quality-gate tools to enforce structure, complexity, duplication, and test thoroughness:

- [unclebob/crapper](https://github.com/unclebob/crapper) — Computes cyclomatic complexity, test coverage, and CRAP score per function so every function stays under the CRAP threshold (`< 10`).
- [unclebob/dryer](https://github.com/unclebob/dryer) — Detects structural code duplication so duplicate blocks (`>= 0.8` similarity) are eliminated.
- [unclebob/mutator](https://github.com/unclebob/mutator) — Runs mutation testing to expose uncovered code and surviving mutants that tests fail to catch.
- [unclebob/uml-viewer](https://github.com/unclebob/uml-viewer) — Visualizes components, coverage, CRAP, mutation scores, and dependency directions.

## C#/.NET Support

Those four tools read Clojure, Java, Go, TypeScript, Rust, Python, and Swift only. On C#/.NET projects `ub-mode` maps each gate onto the Microsoft toolchain (verified on .NET SDK 11.0.101):

| Gate | .NET replacement |
| --- | --- |
| crapper (complexity, coverage, CRAP) | `CA1502` analyzer (built into the SDK, disabled by default, default threshold 25; raise/lower via `CodeMetricsConfig.txt`) + Cobertura coverage (`dotnet-coverage` or the `XPlat Code Coverage` collector) + `tools/csharp/crapnet.py` |
| dryer (duplication) | `jscpd` — Microsoft ships no clone-detection CLI; jscpd matches exact token runs, so renamed-identifier clones need a lower `--min-tokens` or manual review |
| mutator (mutation testing) | `Stryker.NET` — Microsoft ships no mutation tool; Stryker is the de-facto standard |
| uml-viewer | Per-method complexity and coverage straight from the Cobertura report; Visual Studio's Code Metrics window for maintainability index and class coupling |

Setup per repo:

- `.editorconfig`: `[*.cs]` → `dotnet_diagnostic.CA1502.severity = warning`
- `CodeMetricsConfig.txt` with `CA1502: 10`, wired in as `AdditionalFiles` (for example from `Directory.Build.props`)
- `dotnet tool install dotnet-coverage` (or rely on the coverlet collector that ships in the `dotnet new xunit` template)
- `dotnet tool install dotnet-stryker`

Verified commands:

```powershell
# build-time complexity gate: CA1502 reports every method above the threshold
dotnet build

# coverage + CRAP gate
dotnet test --collect:"XPlat Code Coverage"
python tools/csharp/crapnet.py TestResults/*/coverage.cobertura.xml

# or with the official dotnet-coverage tool
dotnet-coverage collect --output-format cobertura --output cov.cobertura.xml "dotnet test --no-build"
python tools/csharp/crapnet.py cov.cobertura.xml

# mutation gate (run from the test project; it auto-detects the project under test)
dotnet stryker

# duplication review
npx jscpd src --min-tokens 30
```

`crapnet.py` scores every method as `CRAP = CC * CC * (1 - coverage)^3 + CC` — the formula crapper uses — from the `complexity` and `line-rate` attributes the Cobertura report carries per method, skips test classes by default (`--include-tests` to score them), and exits 1 when any method reaches the threshold. CA1502 and the Cobertura report count complexity slightly differently; the CRAP score uses the report's numbers.

## Installation

Copy the `ub-mode` folder into your agent's skills directory (for example `~/.grok/skills/`, `~/.claude/skills/`, or `~/.cursor/skills/`), keeping `SKILL.md` and `tools/` together, then invoke `/ub-mode`.
