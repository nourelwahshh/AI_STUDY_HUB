import ssl

from django.core.mail.backends.smtp import EmailBackend as SMTPEmailBackend
from django.utils.functional import cached_property


class EmailBackend(SMTPEmailBackend):
    """SMTP backend that keeps certificate verification on Python 3.13+.

    Python 3.13 enables ssl.VERIFY_X509_STRICT in create_default_context().
    That extra RFC 5280 check rejects some locally trusted CA certificates
    (commonly injected by antivirus mail shields) whose Basic Constraints
    extension is present but not marked critical.

    verify_mode and hostname checking remain enabled.
    """

    @cached_property
    def ssl_context(self):
        context = super().ssl_context
        if hasattr(ssl, "VERIFY_X509_STRICT"):
            context.verify_flags &= ~ssl.VERIFY_X509_STRICT
        return context
