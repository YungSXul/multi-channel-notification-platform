from datetime import datetime
from notification_platform.contracts.sender import NotificationSender
from notification_platform.domain.models import Notification, DeliveryResult, DeliveryAttempt
from notification_platform.domain.exceptions import TemporaryDeliveryError, PermanentDeliveryError

class SenderDecorator(NotificationSender):
    def __init__(self, wrapped: NotificationSender):
        self._wrapped = wrapped

    @property
    def channel(self) -> str:
        return self._wrapped.channel

    def send(self, notification: Notification) -> DeliveryResult:
        return self._wrapped.send(notification)
class LoggingDecorator(SenderDecorator):
    def __init__(self, wrapped: NotificationSender, history: list[DeliveryAttempt]):
        super().__init__(wrapped)
        self.history = history

    def send(self, notification: Notification) -> DeliveryResult:
        attempt_number = sum( 1 for item in self.history if item.channel == self.channel) + 1
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        try:
            result = self._wrapped.send(notification)
            self.history.append(
                DeliveryAttempt(
                    timestamp=timestamp,
                    channel=self.channel,
                    attempt=attempt_number,
                    status="SUCCESS" if result.success else "FAILED",
                    details=result.error_message or "Delivery completed"
                )
            )
            return result
        except PermanentDeliveryError as error:
            self.history.append(
                DeliveryAttempt(
                    timestamp=timestamp,
                    channel=self.channel,
                    attempt=attempt_number,
                    status="PERMANENT_FAILURE",
                    details=str(error)
                )
            )
            raise
        except TemporaryDeliveryError as error:
            self.history.append(
                DeliveryAttempt(
                    timestamp=timestamp,
                    channel=self.channel,
                    attempt=attempt_number,
                    status="FAILED",
                    details=str(error)
                )
            )
            raise
        except Exception as error:
            self.history.append(
                DeliveryAttempt(
                    timestamp=timestamp,
                    channel=self.channel,
                    attempt=attempt_number,
                    status="ERROR",
                    details=str(error)
                )
            )
            raise
class RetryDecorator(SenderDecorator):
    def __init__(self, wrapped: NotificationSender, max_attempts: int = 3):
        super().__init__(wrapped)
        if max_attempts < 1:
            raise ValueError("Maximum attempts must be at least 1")
        self.max_attempts = max_attempts
    def send(self, notification: Notification) -> DeliveryResult:
        for attempt in range(1, self.max_attempts + 1):
            try:
                result = self._wrapped.send(notification)
                if not result.success:
                    raise TemporaryDeliveryError(
                        result.error_message or "Delivery failed"
                    )

                return DeliveryResult(
                    success=True,
                    channel=self.channel,
                    attempts=attempt
                )
            except TemporaryDeliveryError:
                if attempt == self.max_attempts:
                    raise
        raise TemporaryDeliveryError("Delivery failed")