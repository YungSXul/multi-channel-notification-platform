import pytest
from notification_platform.domain.models import Recipient, Notification
from notification_platform.domain.exceptions import TemporaryDeliveryError, PermanentDeliveryError
from notification_platform.providers.fake_providers import FakeEmailProvider
from notification_platform.adapters.email_adapter import EmailAdapter
from notification_platform.decorators.sender_decorators import LoggingDecorator, RetryDecorator

def create_test_notification(email="alex@example.com"):
    recipient = Recipient(
        name="Alex",
        email=email,
        phone="+15555550100",
        push_token="device_123",
        messenger_id="alex_messenger"
    )

    return Notification(
        notification_id="TEST-DECORATOR",
        recipient=recipient,
        message="Test message",
        subject="Decorator Test",
        priority="normal"
    )

def test_logging_decorator_records_success():
    provider = FakeEmailProvider()
    adapter = EmailAdapter(provider)
    history = []
    sender = LoggingDecorator(adapter, history)
    result = sender.send(create_test_notification())

    assert result.success is True
    assert len(history) == 1
    assert history[0].status == "SUCCESS"
    assert history[0].channel == "email"

def test_retry_succeeds_after_two_failures():
    provider = FakeEmailProvider(
        failures_before_success=2
    )
    adapter = EmailAdapter(provider)
    history = []
    logging_sender = LoggingDecorator(adapter, history)
    retry_sender = RetryDecorator(logging_sender, max_attempts=3)
    result = retry_sender.send(create_test_notification())

    assert result.success is True
    assert result.attempts == 3
    assert len(history) == 3
    assert history[0].status == "FAILED"
    assert history[1].status == "FAILED"
    assert history[2].status == "SUCCESS"

def test_retry_stops_after_max_attempts():
    provider = FakeEmailProvider(
        failures_before_success=5
    )

    adapter = EmailAdapter(provider)
    history = []
    logging_sender = LoggingDecorator(
        adapter,
        history
    )

    retry_sender = RetryDecorator(
        logging_sender,
        max_attempts=3
    )

    with pytest.raises(TemporaryDeliveryError):
        retry_sender.send(
            create_test_notification()
        )
    assert len(history) == 3
    for event in history:
        assert event.status == "FAILED"

def test_permanent_error_is_not_retried():
    provider = FakeEmailProvider()
    adapter = EmailAdapter(provider)
    history = []

    logging_sender = LoggingDecorator(
        adapter,
        history
    )

    retry_sender = RetryDecorator(
        logging_sender,
        max_attempts=3
    )

    notification = create_test_notification(email="")
    with pytest.raises(PermanentDeliveryError):
        retry_sender.send(notification)

    assert len(history) == 1
    assert history[0].status == "PERMANENT_FAILURE"

def test_retry_rejects_invalid_attempt_count():
    provider = FakeEmailProvider()
    adapter = EmailAdapter(provider)
    history = []

    logging_sender = LoggingDecorator(
        adapter,
        history
    )

    with pytest.raises(ValueError):
        RetryDecorator(
            logging_sender,
            max_attempts=0
        )