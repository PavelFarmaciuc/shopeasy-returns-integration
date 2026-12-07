# notification.py – second consumer: customer notifications.
# Receives the status events the customer must know about (see BINDINGS in common.py),
# looks up the customer's email address in the REST API (component A) and sends a real
# email via SMTP. In the demo the SMTP server is Mailpit: a fake mail server that keeps
# every email in a web inbox (http://localhost:8025) instead of delivering it.
#   sent                     -> ack
#   return unknown (404)     -> ack + log (nobody to inform)
#   mail server / API down   -> nack + requeue after a pause (email is sent later)

import json
import os
import smtplib
import time
from email.message import EmailMessage

import requests

from messaging.common import NOTIFICATION_QUEUE, connect, declare_topology
from rest_api.client import ApiError, MarketplaceClient

MAIL_HOST = os.environ.get("MAIL_HOST", "localhost")
MAIL_PORT = int(os.environ.get("MAIL_PORT", "1025"))
SENDER = "ShopEasy Returns <returns@shopeasy.example>"
RETRY_DELAY_SECONDS = 5

# status -> (subject, text). {id} is replaced by the returnId.
TEXTS = {
    "DENIED": ("Your return could not be accepted",
               "Unfortunately we cannot accept your return {id}: the order was not found "
               "or the 14-day return period has expired."),
    "LABEL_SENT": ("Your return label",
                   "Your return {id} has been approved. Please print your return label and "
                   "hand the parcel to the carrier within 14 days:\n"
                   "https://labels.shopeasy.example/{id}.pdf"),
    "EXPIRED": ("Your return has expired",
                "We did not receive a parcel for your return {id} within 14 days, "
                "so the return has been closed."),
    "RECEIVED": ("We have received your parcel",
                 "We have received your return {id} and will check it shortly."),
    "REJECTED": ("Your return could not be accepted",
                 "Unfortunately your return {id} could not be accepted after inspection. "
                 "The item is on its way back to you."),
    "REFUNDED": ("Your refund has been paid",
                 "The refund for your return {id} has been paid out. It can take 1-3 "
                 "business days to appear on your account."),
}

client = MarketplaceClient()
already_sent: set[str] = set()     # messageIds handled since start -> no double emails


def send_email(to: str, subject: str, text: str) -> None:
    message = EmailMessage()
    message["From"], message["To"], message["Subject"] = SENDER, to, subject
    message.set_content(text + "\n\nKind regards\nYour ShopEasy team")
    with smtplib.SMTP(MAIL_HOST, MAIL_PORT, timeout=5) as smtp:
        smtp.send_message(message)


def handle_message(channel, method, properties, body) -> None:
    tag = method.delivery_tag
    event = json.loads(body)
    return_id, status, message_id = event["returnId"], event["newStatus"], event.get("messageId")

    if message_id in already_sent:                       # duplicate delivery -> ignore
        channel.basic_ack(delivery_tag=tag)
        return
    if status not in TEXTS:                              # not customer-relevant
        channel.basic_ack(delivery_tag=tag)
        return

    try:
        customer_email = client.get_return(return_id)["customer"]["email"]
        subject, text = TEXTS[status]
        send_email(customer_email, f"{subject} ({return_id})", text.format(id=return_id))
        already_sent.add(message_id)
        print(f"[email] {return_id} -> {customer_email}: {subject}")
        channel.basic_ack(delivery_tag=tag)
    except ApiError as error:
        if error.status_code == 404:
            print(f"x  {return_id} unknown - no customer to inform")
            channel.basic_ack(delivery_tag=tag)
        else:
            print(f"!  API error {error} -> retry in {RETRY_DELAY_SECONDS}s")
            time.sleep(RETRY_DELAY_SECONDS)
            channel.basic_nack(delivery_tag=tag, requeue=True)
    except (requests.RequestException, OSError) as error:  # API or mail server not reachable
        print(f"!  cannot send yet ({error.__class__.__name__}) -> retry in {RETRY_DELAY_SECONDS}s")
        time.sleep(RETRY_DELAY_SECONDS)
        channel.basic_nack(delivery_tag=tag, requeue=True)


def main() -> None:
    connection = connect()
    channel = connection.channel()
    declare_topology(channel)
    channel.basic_qos(prefetch_count=1)
    channel.basic_consume(queue=NOTIFICATION_QUEUE, on_message_callback=handle_message)
    print(f"Notification service waiting on '{NOTIFICATION_QUEUE}', sending via {MAIL_HOST}:{MAIL_PORT}. Stop with Ctrl+C.")
    try:
        channel.start_consuming()
    except KeyboardInterrupt:
        channel.stop_consuming()
    connection.close()


if __name__ == "__main__":
    main()
