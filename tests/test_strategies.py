import pytest
from notification_platform.domain.models import Recipient, Notification
from notification_platform.strategies.delivery_strategies import PushFirstStrategy, EmailFirstStrategy, UrgentStrategy

def create_test_notification():
    recipient = Recipient(
        name="Alex",
        email="alex@example.com",
        phone="+15555550100",
        push_token="device_123",
        messenger_id="alex_messenger"
    )

    return Notification(
        notification_id="TEST-STRATEGY",
        recipient=recipient,
        message="Test message",
        subject="Strategy Test",
        priority="normal"
    )

@pytest.mark.parametrize(
    "strategy_class, expected_order",
    [(PushFirstStrategy, ["push", "sms", "email", "messenger"]),
        (EmailFirstStrategy, ["email", "push", "sms", "messenger"]),
        (UrgentStrategy, ["sms", "push", "email", "messenger"])
    ]
)
def test_strategy_returns_correct_order(strategy_class, expected_order):
    strategy = strategy_class()
    notification = create_test_notification()
    result = strategy.get_channel_order(notification)
    assert result == expected_order

def test_strategy_returns_independent_lists():
    strategy = PushFirstStrategy()
    notification = create_test_notification()
    first_result = strategy.get_channel_order(notification)
    first_result.pop()
    second_result = strategy.get_channel_order(notification)
    assert len(second_result) == 4