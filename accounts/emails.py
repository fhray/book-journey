import os

import resend

from books.models import Book

from .models import User


class EmailService:
    def __init__(self, book_id: int):
        self.api_key = os.getenv("RESEND_API_KEY")
        self.book = Book.objects.get(id=book_id)

    def get_recipients(self) -> list[str]:
        """Get the email addresses of the owner and all readers of the book."""
        recipients = []
        if self.book.created_by and self.book.created_by.email:
            recipients.append(self.book.created_by.email)
        for reader in self.book.readers.all():
            if reader.email:
                recipients.append(reader.email)
        print("Recipients for book", self.book.title, ":", recipients)
        return recipients

    def send_email(self, to: str, subject: str, html: str):
        print("Sending email to", to, "with subject", subject)
        print("Email content:", html)
        # resend.api_key = self.api_key
        # r = resend.Emails.send(
        #     {
        #         "from": "no-reply@book-journey.net",
        #         "to": self.user.email,
        #         "subject": subject,
        #         "html": html,
        #     }
        # )
        # print(r)

    def notify_user_of_new_checkin(self, user_email: str):
        latest_checkin = self.book.get_latest_checkin()
        subject = f"{self.book.title} travelled to a new place!"
        html = f"<p>Congratulations! Your book '{self.book.title}' has a new check-in. Check it out on your profile! It has travelled to {latest_checkin.location_name}.</p>"
        self.send_email(to=user_email, subject=subject, html=html)


def send_emails_to_followers(book: Book):
    """Send an email notification to the owner and all readers of the book about a new check-in."""
    print("EMAIL SERVICE")
    email_service = EmailService(book.id)
    recipients = email_service.get_recipients()
    for recipient in recipients:
        email_service.notify_user_of_new_checkin(recipient)
