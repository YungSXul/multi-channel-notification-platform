from datetime import datetime
import json
from pathlib import Path
def create_recipient(name, email, phone, push_token, messenger_id):
    recipient = {
        "name": name,
        "email": email,
        "phone": phone,
        "push_token": push_token,
        "messenger_id": messenger_id
    }

    return recipient
def create_notification(notification_id, recipient, message, subject, priority):
    notification = {
        "notification_id": notification_id,
        "recipient": recipient,
        "message": message,
        "subject": subject,
        "priority": priority,
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }

    return notification
def send_email(notification):
    recipient = notification["recipient"]
    email = recipient["email"]
    if not email:
        print("Email address is missing!")
        return False

    print(f"Sending Email to {email}")
    print(f"Subject: {notification['subject']}")
    print(f"Message: {notification['message']}")
    print("Email sent successfully!")

    return True
def send_sms(notification):
    recipient = notification["recipient"]
    phone = recipient["phone"]
    if not phone:
        print("Phone number is missing!")
        return False

    print(f"Sending SMS to {phone}")
    print(f"Message: {notification['message']}")
    print("SMS sent successfully!")

    return True
def send_push(notification):
    recipient = notification["recipient"]
    push_token = recipient["push_token"]
    if not push_token:
        print("Push token is missing!")
        return False

    print(f"Sending Push Notification to {push_token}")
    print(f"Message: {notification['message']}")
    print("Push Notification sent successfully!")

    return True
def send_messenger(notification):
    recipient = notification["recipient"]
    messenger_id = recipient["messenger_id"]
    if not messenger_id:
        print("Messenger ID is missing!")
        return False

    print(f"Sending Messenger notification to {messenger_id}")
    print(f"Message: {notification['message']}")
    print("Messenger notification sent successfully!")

    return True
def send_through_channel(channel, notification, failure_plan=None):
    if failure_plan is not None:
        failures_left = failure_plan.get(channel, 0)
        if failures_left > 0:
            failure_plan[channel] -= 1
            print(f"Temporary error in {channel} provider!")
            return False
    if channel == "email":
        return send_email(notification)
    elif channel == "sms":
        return send_sms(notification)
    elif channel == "push":
        return send_push(notification)
    elif channel == "messenger":
        return send_messenger(notification)
    else:
        print("Unknown notification channel!")
        return False
def save_history_event(event):
    history_file = Path(__file__).with_name("delivery_history.jsonl")
    with history_file.open("a", encoding="utf-8") as file:
        file.write(json.dumps(event, ensure_ascii=False) + "\n")
def send_with_retry(channel, notification, max_attempts=3, failure_plan=None, delivery_history=None):
    if delivery_history is None:
        delivery_history = []
    recipient = notification["recipient"]
    contacts = {
        "email": recipient["email"],
        "sms": recipient["phone"],
        "push": recipient["push_token"],
        "messenger": recipient["messenger_id"]
    }
    if not contacts.get(channel):
        event = {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "channel": channel,
            "attempt": 0,
            "status": "SKIPPED",
            "details": "Required contact is missing"
        }

        delivery_history.append(event)
        save_history_event(event)
        print(f"Required contact for {channel} is missing!")

        return False
    for attempt in range(1, max_attempts + 1):
        print(f"\nAttempt {attempt}/{max_attempts} for {channel}")
        success = send_through_channel(
            channel,
            notification,
            failure_plan
        )

        event = {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "channel": channel,
            "attempt": attempt,
            "status": "SUCCESS" if success else "FAILED",
            "details": "Message sent successfully" if success
            else "Provider reported delivery failure"
        }

        delivery_history.append(event)
        save_history_event(event)

        if success:
            print(f"{channel} delivery successful!")
            return True
        print(f"{channel} delivery failed!")
    print(f"All attempts failed for {channel}.")

    return False
def send_notification_with_fallback(notification, channel_order, max_attempts=3, failure_plan=None, delivery_history=None):
    if delivery_history is None:
        delivery_history = []
    print("\n===== NOTIFICATION DELIVERY STARTED =====")
    for channel in channel_order:
        print(f"\nTrying channel: {channel.upper()}")
        success = send_with_retry(
            channel,
            notification,
            max_attempts,
            failure_plan,
            delivery_history
        )

        if success:
            print("\n===== DELIVERY COMPLETED =====")
            print(f"Successful channel: {channel}")
            return channel
        print("Switching to next channel...")

    print("\n===== DELIVERY FAILED =====")
    print("All available channels failed.")

    return None
def create_delivery_report(notification, successful_channel, delivery_history):
    total_attempts = sum(
        1 for event in delivery_history
        if event["attempt"] > 0
    )

    report = {
        "notification_id": notification["notification_id"],
        "recipient": notification["recipient"]["name"],
        "message": notification["message"],
        "final_status": "SUCCESS" if successful_channel else "FAILED",
        "successful_channel": successful_channel,
        "total_attempts": total_attempts,
        "delivery_history": delivery_history
    }

    return report
def save_delivery_report(report):
    notification_id = report["notification_id"]
    report_file = Path(__file__).with_name(
        f"delivery_report_{notification_id}.json"
    )
    with report_file.open("w", encoding="utf-8") as file:
        json.dump(report, file, ensure_ascii=False, indent=4)
    print("\nDelivery report saved successfully!")
def run_demo_scenario(scenario_name, notification_id, message, subject, priority, channel_order, failure_plan):
    print("\n" + "=" * 55)
    print(f"SCENARIO: {scenario_name}")
    print("=" * 55)

    recipient = create_recipient(
        "Alex",
        "alex@example.com",
        "+15555550100",
        "device_123",
        "alex_messenger"
    )

    notification = create_notification(notification_id, recipient, message, subject, priority)
    delivery_history = []
    result = send_notification_with_fallback(
        notification,
        channel_order,
        max_attempts=3,
        failure_plan=failure_plan,
        delivery_history=delivery_history
    )

    report = create_delivery_report(
        notification,
        result,
        delivery_history
    )

    print_delivery_report(report)
    save_delivery_report(report)

    return report
def print_delivery_report(report):
    print("\n========== DELIVERY REPORT ==========")
    print(f"Notification ID: {report['notification_id']}")
    print(f"Recipient: {report['recipient']}")
    print(f"Final status: {report['final_status']}")
    print(f"Successful channel: {report['successful_channel']}")
    print(f"Total attempts: {report['total_attempts']}")
    print("\nDelivery history:")
    for event in report["delivery_history"]:
        print(
            f"{event['timestamp']} | "
            f"{event['channel']} | "
            f"Attempt {event['attempt']} | "
            f"{event['status']}"
        )

    print("=====================================")
if __name__ == "__main__":
    run_demo_scenario(
        scenario_name="Successful Email Delivery",
        notification_id="DEMO-001",
        message="Your order has been shipped!",
        subject="Order Update",
        priority="normal",
        channel_order=["email", "sms", "push", "messenger"],
        failure_plan={
            "email": 0,
            "sms": 0,
            "push": 0,
            "messenger": 0
        }
    )

    run_demo_scenario(
        scenario_name="Push Delivery After Retries",
        notification_id="DEMO-002",
        message="Your payment has been received!",
        subject="Payment Confirmation",
        priority="normal",
        channel_order=["push", "sms", "email", "messenger"],
        failure_plan={
            "email": 0,
            "sms": 0,
            "push": 2,
            "messenger": 0
        }
    )


    run_demo_scenario(
        scenario_name="Fallback From Push to SMS",
        notification_id="DEMO-003",
        message="Your account security has been compromised!",
        subject="Security Alert",
        priority="urgent",
        channel_order=["push", "sms", "email", "messenger"],
        failure_plan={
            "email": 0,
            "sms": 0,
            "push": 3,
            "messenger": 0
        }
    )


    run_demo_scenario(
        scenario_name="Complete Delivery Failure",
        notification_id="DEMO-004",
        message="Important system notification.",
        subject="System Alert",
        priority="urgent",
        channel_order=["push", "sms", "email", "messenger"],
        failure_plan={
            "email": 3,
            "sms": 3,
            "push": 3,
            "messenger": 3
        }
    )