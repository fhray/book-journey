import os

import resend

from books.models import Book

from .models import User


class EmailService:
    def __init__(self, book_id: int):
        self.api_key = os.getenv("RESEND_API_KEY")
        self.book = Book.objects.get(id=book_id)

    def get_recipients(self, checkin_by_user: User) -> list[User]:
        """Get the email addresses of the owner and all readers of the book, excluding the user who made the check-in."""
        recipients = []
        if self.book.created_by and self.book.created_by != checkin_by_user:
            recipients.append(self.book.created_by)
        for reader in self.book.readers.all():
            if reader != checkin_by_user:
                recipients.append(reader)
        return recipients

    def send_email(self, to: str, subject: str, html: str):
        resend.api_key = self.api_key
        r = resend.Emails.send(
            {
                "from": os.getenv("NO_REPLY_FROM_EMAIL"),
                "to": to,
                "subject": subject,
                "html": html,
            }
        )
        print(r)

    def create_checkin_notification_email(self, user: User, latest_location_name: str):
        subject = f"{self.book.title} travelled to a new place!"
        html = f"<p style='font-family:verdana'>Hello {user.username},<br/> your book '{self.book.title}' has a new check-in. It has now travelled to {latest_location_name}. Have a look at your profile for all details (maybe the new reader left a note?)!<br/><a href='https://book-journey.net'>Go to BookJourney</a><br><br>Have a great day!</p>"
        self.send_email(to=user.email, subject=subject, html=html)


def notify_followers_about_checkin(book: Book):
    """Send an email notification to the owner and all readers of the book about a new check-in."""
    email_service = EmailService(book.id)
    latest_checkin = book.get_latest_checkin()
    recipients = email_service.get_recipients(latest_checkin.by_user)
    for recipient in recipients:
        if recipient.receive_email_notifications:
            email_service.create_checkin_notification_email(recipient, latest_checkin.location_name)
