from notification_platform.contracts.handler import DeliveryHandler
from notification_platform.contracts.factory import SenderCreator
from notification_platform.domain.models import Notification, DeliveryResult, DeliveryAttempt
from notification_platform.domain.exceptions import TemporaryDeliveryError, PermanentDeliveryError
from notification_platform.decorators.sender_decorators import LoggingDecorator, RetryDecorator

class ChannelDeliveryHandler(DeliveryHandler):
    def __init__(self, channel: str, sender_creator: SenderCreator, history: list[DeliveryAttempt], max_attempts: int = 3):
        super().__init__()
        self.channel = channel
        self.sender_creator = sender_creator
        self.history = history
        self.max_attempts = max_attempts

    def handle(self, notification: Notification) -> DeliveryResult:
        print(f"\nTrying delivery through {self.channel.upper()}")
        sender = self.sender_creator.create_sender()
        logging_sender = LoggingDecorator(
            sender,
            self.history
        )

        retry_sender = RetryDecorator(
            logging_sender,
            self.max_attempts
        )

        try:
            result = retry_sender.send(notification)
            if result.success:
                print(f"{self.channel.upper()} delivery successful!")
                return result
        except (TemporaryDeliveryError, PermanentDeliveryError) as error:
            print(f"{self.channel.upper()} delivery failed: {error}")

        if self._next_handler is not None:
            print("Passing notification to the next handler...")
            return self._next_handler.handle(notification)

        attempts = sum(
            1 for item in self.history
            if item.channel == self.channel
        )
        print("No more delivery handlers available.")
        return DeliveryResult(
            success=False,
            channel=self.channel,
            attempts=attempts,
            error_message="All available delivery channels failed"
        )