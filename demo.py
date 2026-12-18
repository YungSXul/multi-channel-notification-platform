import json
from dataclasses import asdict
from pathlib import Path
from notification_platform.domain.models import Recipient, Notification
from notification_platform.providers.fake_providers import FakeEmailProvider, FakeSMSProvider, FakePushProvider, FakeMessengerProvider
from notification_platform.factories.sender_creators import EmailSenderCreator, SMSSenderCreator, PushSenderCreator, MessengerSenderCreator
from notification_platform.strategies.delivery_strategies import PushFirstStrategy, EmailFirstStrategy, UrgentStrategy
from notification_platform.services.notification_service import NotificationService

BASE_DIR = Path(__file__).resolve().parent
REPORTS_DIR = BASE_DIR / "demo_reports"

def create_notification(notification_id, message, subject, priority):
    recipient = Recipient(
        name="Alex",
        email="alex@example.com",
        phone="+15555550100",
        push_token="device_123",
        messenger_id="alex_messenger"
    )

    return Notification(
        notification_id=notification_id,
        recipient=recipient,
        message=message,
        subject=subject,
        priority=priority
    )

def create_service(failure_plan=None):
    if failure_plan is None:
        failure_plan = {}

    email_provider = FakeEmailProvider(
        failure_plan.get("email", 0)
    )

    sms_provider = FakeSMSProvider(
        failure_plan.get("sms", 0)
    )

    push_provider = FakePushProvider(
        failure_plan.get("push", 0)
    )

    messenger_provider = FakeMessengerProvider(
        failure_plan.get("messenger", 0)
    )

    sender_creators = {
        "email": EmailSenderCreator(email_provider),
        "sms": SMSSenderCreator(sms_provider),
        "push": PushSenderCreator(push_provider),
        "messenger": MessengerSenderCreator(messenger_provider)
    }

    return NotificationService(
        sender_creators=sender_creators,
        max_attempts=3
    )

def print_report(report):
    print("\n========== DELIVERY REPORT ==========")
    print(f"Notification ID: {report.notification_id}")
    print(f"Recipient: {report.recipient}")
    print(f"Final Status: {report.final_status}")
    print(f"Successful Channel: {report.successful_channel}")
    print(f"Total Attempts: {report.total_attempts}")
    print("\nDelivery History:")
    for event in report.history:
        print(
            f"{event.timestamp} | "
            f"{event.channel.upper()} | "
            f"Attempt {event.attempt} | "
            f"{event.status} | "
            f"{event.details}"
        )
    print("=====================================")

def save_report(report):
    REPORTS_DIR.mkdir(exist_ok=True)
    report_file = REPORTS_DIR / (
        f"report_{report.notification_id}.json"
    )

    with report_file.open("w", encoding="utf-8") as file:
        json.dump(
            asdict(report),
            file,
            ensure_ascii=False,
            indent=4
        )
    print(f"\nReport saved: {report_file.name}")

def run_scenario(scenario_name, notification, strategy, failure_plan=None):
    print("\n" + "=" * 60)
    print(f"SCENARIO: {scenario_name}")
    print("=" * 60)
    service = create_service(failure_plan)
    report = service.send(
        notification,
        strategy
    )
    print_report(report)
    save_report(report)
    return report

def main():
    # SCENARIO 1: Successful Email delivery
    notification = create_notification(
        "FINAL-001",
        "Your order has been shipped!",
        "Order Update",
        "normal"
    )

    run_scenario(
        "Successful Email Delivery",
        notification,
        EmailFirstStrategy()
    )
    # SCENARIO 2: Push succeeds after retries
    notification = create_notification(
        "FINAL-002",
        "Your payment has been received!",
        "Payment Confirmation",
        "normal"
    )

    run_scenario(
        "Push Delivery After Retries",
        notification,
        PushFirstStrategy(),
        failure_plan={
            "push": 2
        }
    )
    # SCENARIO 3: Push fails, SMS succeeds
    notification = create_notification(
        "FINAL-003",
        "Your account security has been compromised!",
        "Security Alert",
        "urgent"
    )

    run_scenario(
        "Fallback From Push to SMS",
        notification,
        PushFirstStrategy(),
        failure_plan={
            "push": 3
        }
    )
    # SCENARIO 4: All channels fail
    notification = create_notification(
        "FINAL-004",
        "Important system notification.",
        "System Alert",
        "urgent"
    )

    run_scenario(
        "Complete Delivery Failure",
        notification,
        PushFirstStrategy(),
        failure_plan={
            "push": 3,
            "sms": 3,
            "email": 3,
            "messenger": 3
        }
    )

if __name__ == "__main__":
    main()