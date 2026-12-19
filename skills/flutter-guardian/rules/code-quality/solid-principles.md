# SOLID and maintainability

## Look for

- Large classes that mix UI, networking, and persistence
- Functions that do several unrelated jobs
- Subclasses that break parent expectations
- Widgets that depend on concrete HTTP clients instead of a narrow interface already used in the project
- Copy-paste modules that must be edited together

## Practical Flutter reading of SOLID

- Single responsibility: a screen presents; a notifier coordinates; a repository fetches
- Open/closed: prefer composition of widgets and strategies over giant condition trees when the project already extends that way
- Liskov: fake repositories in tests must honor the same contract
- Interface segregation: do not force widgets to depend on a huge app service
- Dependency inversion: high-level features should not construct low-level clients if the project already injects them

## Do not flag

- Simple apps with a few screens and no test suite, unless a class is clearly unmaintainable
- Direct construction in `main()` as the composition root

## Size heuristics

- File over ~400–500 lines: inspect
- Method over ~50–80 lines: inspect
- These are signals, not automatic defects

## Fix

Split by responsibility, extract duplication, and inject dependencies only where the project already has that pattern or tests need it.
