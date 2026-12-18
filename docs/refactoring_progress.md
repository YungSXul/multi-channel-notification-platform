# Implementation Summary

## Baseline

- Initial procedural implementation: `src/baseline/naive_notifier.py`.
- Supports simulated email, SMS, push, and messenger delivery.
- Includes retry, fallback, delivery history, and JSON reporting.

## Refactored implementation

- Domain models and application exceptions.
- Contracts for senders, factories, strategies, and handlers.
- Four channel adapters and four simulated providers.
- Factory-based sender creation.
- Logging and retry decorators.
- Three channel-priority strategies.
- A linked Chain of Responsibility for channel fallback.
- `NotificationService` coordination and JSON delivery reports.

## Automated tests

The recorded final test run completed with 36 passed. Run `python -m pytest tests/ -v` to verify the current checkout.

## Demonstration

`demo.py` contains four scenarios: immediate email success, push success after retries, push-to-SMS fallback, and complete delivery failure.
