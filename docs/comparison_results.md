# Comparative Analysis: Baseline vs. Refactored Architecture

The metrics below are the recorded results from the project's Radon analysis. They are descriptive indicators, not a complete measure of software quality.

## Code size

| Metric | Baseline | Refactored |
|---|---:|---:|
| LOC | 360 | 744 |
| SLOC | 295 | 530 |
| LLOC | 158 | 341 |

The refactored version is larger because responsibilities are distributed across additional classes, contracts, adapters, factories, decorators, strategies, and handlers.

## Cyclomatic Complexity

| Metric | Baseline | Refactored |
|---|---:|---:|
| Analyzed blocks | 14 | 81 |
| Average complexity | 2.64 | 2.00 |
| Maximum complexity | 7 | 10 |
| Average rank | A | A |

The average complexity decreased, while maximum complexity increased. Because the analyzed block counts and function sets differ, the average values are not a strictly like-for-like comparison.

## Maintainability Index

Baseline:
- `naive_notifier.py`: 31.24 (Radon grade A)

Selected refactored modules:
- `sender_decorators.py`: 46.56
- `sender_creators.py`: 58.07
- `delivery_handlers.py`: 58.69
- `fake_providers.py`: 50.48
- `notification_service.py`: 55.96

These are individual module measurements. They must not be added or averaged into an architecture-wide Maintainability Index. Radon's MI is a heuristic and should be interpreted cautiously.

## Architectural observations

- Responsibilities are separated into dedicated components.
- Provider-specific operations are isolated behind adapters.
- Sender creation is delegated to factories.
- Logging and retries are reusable decorators.
- Channel priority is represented by strategies.
- Failed delivery is forwarded through a linked handler chain.

## Limitations

- The refactored code contains more lines and more analyzed blocks.
- Maximum Cyclomatic Complexity increased from 7 to 10.
- The current providers are simulated.
- The comparison does not include load, concurrency, or real-provider performance testing.
