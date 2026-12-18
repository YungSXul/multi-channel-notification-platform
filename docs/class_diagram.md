# Class Diagram

The diagram shows the main contracts and concrete implementations. It is a simplified view of the source code, not a generated diagram of every method and attribute.

```mermaid
classDiagram
    class NotificationSender {
        <<abstract>>
        +channel str
        +send(notification) DeliveryResult
    }
    class SenderCreator {
        <<abstract>>
        +create_sender() NotificationSender
    }
    class DeliveryStrategy {
        <<abstract>>
        +get_channel_order(notification) list~str~
    }
    class DeliveryHandler {
        <<abstract>>
        -_next_handler DeliveryHandler
        +set_next(handler) DeliveryHandler
        +handle(notification) DeliveryResult
    }

    class EmailAdapter
    class SMSAdapter
    class PushAdapter
    class MessengerAdapter
    class SenderDecorator
    class LoggingDecorator
    class RetryDecorator

    class EmailSenderCreator
    class SMSSenderCreator
    class PushSenderCreator
    class MessengerSenderCreator

    class PushFirstStrategy
    class EmailFirstStrategy
    class UrgentStrategy
    class ChannelDeliveryHandler
    class NotificationService

    NotificationSender <|.. EmailAdapter
    NotificationSender <|.. SMSAdapter
    NotificationSender <|.. PushAdapter
    NotificationSender <|.. MessengerAdapter
    NotificationSender <|.. SenderDecorator
    SenderDecorator <|-- LoggingDecorator
    SenderDecorator <|-- RetryDecorator

    SenderCreator <|-- EmailSenderCreator
    SenderCreator <|-- SMSSenderCreator
    SenderCreator <|-- PushSenderCreator
    SenderCreator <|-- MessengerSenderCreator

    DeliveryStrategy <|.. PushFirstStrategy
    DeliveryStrategy <|.. EmailFirstStrategy
    DeliveryStrategy <|.. UrgentStrategy
    DeliveryHandler <|-- ChannelDeliveryHandler

    SenderDecorator o--> NotificationSender : wraps
    ChannelDeliveryHandler --> SenderCreator : creates sender
    DeliveryHandler --> DeliveryHandler : successor
    NotificationService --> SenderCreator : configured creators
    NotificationService --> DeliveryStrategy : selects order
    NotificationService --> ChannelDeliveryHandler : builds chain
```
