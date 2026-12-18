from notification_platform.domain.models import Notification, DeliveryReport
from notification_platform.contracts.factory import SenderCreator
from notification_platform.contracts.strategy import DeliveryStrategy
from notification_platform.handlers.delivery_handlers import ChannelDeliveryHandler

class NotificationService:
    def __init__(self, sender_creators: dict[str, SenderCreator], max_attempts: int = 3):
        if max_attempts < 1:
            raise ValueError("Maximum attempts must be at least 1")

        self.sender_creators = sender_creators
        self.max_attempts = max_attempts

    def send(self, notification: Notification, strategy: DeliveryStrategy) -> DeliveryReport:
        channel_order = strategy.get_channel_order(notification)
        if not channel_order:
            raise ValueError("Delivery strategy returned an empty channel list")

        if len(channel_order) != len(set(channel_order)):
            raise ValueError("Delivery strategy contains duplicate channels")

        unknown_channels = [
            channel for channel in channel_order
            if channel not in self.sender_creators
        ]

        if unknown_channels:
            raise ValueError(
                f"Unknown delivery channels: {unknown_channels}"
            )

        history = []
        handlers = [
            ChannelDeliveryHandler(
                channel=channel,
                sender_creator=self.sender_creators[channel],
                history=history,
                max_attempts=self.max_attempts
            )
            for channel in channel_order
        ]

        for current, next_handler in zip(handlers, handlers[1:]):
            current.set_next(next_handler)

        result = handlers[0].handle(notification)
        total_attempts = len(history)

        report = DeliveryReport(
            notification_id=notification.notification_id,
            recipient=notification.recipient.name,
            final_status="SUCCESS" if result.success else "FAILED",
            successful_channel=result.channel if result.success else "",
            total_attempts=total_attempts,
            history=history
        )

        return report