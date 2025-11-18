import os
from twilio.rest import Client
import smtplib
from dotenv import load_dotenv

load_dotenv()

class NotificationManager:
    def __init__(self):
        self.account_sid = os.getenv("TWILIO_ACCOUNT_SID")
        self.auth_token = os.getenv("TWILIO_AUTH_TOKEN")
        self.gmail_account = os.getenv("GMAIL_ADDRESS")
        self.gmail_password = os.getenv("GMAIL_PASSWORD")
        self.client = Client(self.account_sid, self.auth_token)

    def send_msg(self, flight):
        msg = (
            f"✈️ Low Price Alert!\n"
            f"Only ${flight.price} to fly from {flight.origin} to {flight.destination}.\n\n"
            f"Departure Date: {flight.out_date}\n"
            f"Return Date: {flight.return_date if flight.return_date else 'N/A'}\n"
        )

        message = self.client.messages.create(
            body=msg,
            from_="+16185646221",
            to="+962791992582",
        )

    def send_emails(self, flight, dm):
        msg = (
            f"Subject: ✈️ Low Price Alert!\n\n"
            f"Only ${flight.price} to fly from {flight.origin} to {flight.destination}.\n\n"
            f"Departure Date: {flight.out_date}\n"
            f"Return Date: {flight.return_date if flight.return_date else 'N/A'}\n"
        )
        with smtplib.SMTP("smtp.gmail.com") as connection:
            connection.starttls()
            connection.login(
                user=self.gmail_account,
                password=self.gmail_password
            )
            for row in dm.get_customer_emails():
                connection.sendmail(
                    from_addr=self.gmail_account,
                    to_addrs=row["whatIsYourGmailAddress"],
                    msg=msg
                    )
