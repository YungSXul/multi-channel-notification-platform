# Architecture Overview

## Scope

The application is an educational prototype. It processes notification requests and simulates delivery through email, SMS, push notifications, and a messaging application. It does not connect to live communication providers.

## Main components

- **Domain:** `Recipient`, `Notification`, `DeliveryAttempt`, `DeliveryResult`, `DeliveryReport`, and application exceptions.
- **Contracts:** abstract contracts for notification senders, sender creators, delivery strategies, and delivery handlers.
- **Providers:** fake providers that simulate success and failure conditions.
- **Adapters:** channel-specific adapters that expose the common `NotificationSender` interface.
- **Factories:** sender creators that instantiate adapters around providers.
- **Decorators:** `LoggingDecorator` records each attempt; `RetryDecorator` repeats temporary failures.
- **Strategies:** `PushFirstStrategy`, `EmailFirstStrategy`, and `UrgentStrategy` define channel order.
- **Handlers:** `ChannelDeliveryHandler` attempts delivery for one channel and forwards the notification to its successor when delivery fails.
- **Service:** `NotificationService` validates the channel order, builds a linked handler chain, starts delivery, and creates the final report.

## Delivery flow

```mermaid
flowchart TD
    A[Application / demo.py] --> B[NotificationService]
    B --> C[DeliveryStrategy]
    C -->|Channel order| D[Build handler chain]
    D --> E[ChannelDeliveryHandler]
    E --> F[SenderCreator]
    F --> G[Channel Adapter]
    G --> H[Fake Provider]
    G --> I[LoggingDecorator]
    I --> J[RetryDecorator]
    E -->|Failure after retries| K[Next handler]
    K --> E
    E --> L[DeliveryResult]
    B --> M[DeliveryReport]
    M --> N[JSON report]
```

The runtime decorator order in `ChannelDeliveryHandler` is `RetryDecorator(LoggingDecorator(sender))`. Each retry therefore passes through the logging decorator and records an individual attempt.

## Pattern mapping

| Pattern | Implementation | Responsibility |
|---|---|---|
| Factory Method | `SenderCreator` and concrete sender creators | Creates channel-specific adapters. |
| Adapter | `EmailAdapter`, `SMSAdapter`, `PushAdapter`, `MessengerAdapter` | Converts provider-specific operations to the common sender contract. |
| Decorator | `SenderDecorator`, `LoggingDecorator`, `RetryDecorator` | Adds reusable logging and retry behavior. |
| Strategy | `DeliveryStrategy` and concrete strategies | Selects the order in which channels are attempted. |
| Chain of Responsibility | `DeliveryHandler` and `ChannelDeliveryHandler` | Forwards a failed notification to the next handler. |

## Important limitations

- Providers are simulated; no external delivery is performed.
- Delivery policies use fixed channel orders.
- No persistent notification database, authentication system, or production deployment configuration is included.
- The prototype's tests validate controlled application behavior, not real-provider availability or large-scale performance.
