import socket
from unittest.mock import patch

def probe_01_unicode_dns_name_message_id():
    """O01: Message-ID header contains punycode when DNS_NAME is non-ASCII and encoding is iso-8859-1.
    Uses EmailMessage.message() with patched DNS_NAME and iso-8859-1 encoding.
    """
    from django.core.mail import EmailMessage
    from django.core.mail.utils import DNS_NAME
    
    # Patch DNS_NAME to be non-ASCII
    with patch("django.core.mail.utils.DNS_NAME", "漢字"):
        email = EmailMessage('subject', '', 'from@example.com', ['to@example.com'])
        email.encoding = 'iso-8859-1'
        message = email.message()
        return message['Message-ID']

def probe_02_ascii_dns_name_unchanged():
    """PRESERVE: Message-ID header is unchanged when DNS_NAME is ASCII.
    Verifies no regression for ASCII domain names.
    """
    from django.core.mail import EmailMessage
    from django.core.mail.utils import DNS_NAME
    
    # Patch DNS_NAME to be ASCII
    with patch("django.core.mail.utils.DNS_NAME", "example.com"):
        email = EmailMessage('subject', '', 'from@example.com', ['to@example.com'])
        email.encoding = 'iso-8859-1'
        message = email.message()
        return message['Message-ID']

def probe_03_idna_encoding_pattern():
    """O03: Uses domain.encode('idna').decode('ascii') pattern as in sanitize_address.
    Tests that the same IDNA encoding logic is applied.
    """
    from django.core.mail import EmailMessage
    from django.core.mail.utils import DNS_NAME
    
    # Patch DNS_NAME to be non-ASCII
    with patch("django.core.mail.utils.DNS_NAME", "漢字"):
        email = EmailMessage('subject', '', 'from@example.com', ['to@example.com'])
        email.encoding = 'iso-8859-1'
        message = email.message()
        msgid = message['Message-ID']
        # Extract domain part from Message-ID (e.g., <...@xn--p8s937b>)
        import re
        match = re.search(r'@([^\>]+)', msgid)
        if match:
            domain = match.group(1)
            return domain
        return None

def probe_04_unicode_dns_name_ascii_encoding():
    """O01: Message-ID header contains punycode when DNS_NAME is non-ASCII and encoding is ascii.
    Tests with ascii encoding explicitly.
    """
    from django.core.mail import EmailMessage
    from django.core.mail.utils import DNS_NAME
    
    with patch("django.core.mail.utils.DNS_NAME", "漢字"):
        email = EmailMessage('subject', '', 'from@example.com', ['to@example.com'])
        email.encoding = 'ascii'
        message = email.message()
        return message['Message-ID']

def probe_05_unicode_dns_name_utf8_encoding():
    """PRESERVE: Message-ID header works with UTF-8 encoding and non-ASCII DNS_NAME.
    Should not break existing UTF-8 behavior.
    """
    from django.core.mail import EmailMessage
    from django.core.mail.utils import DNS_NAME
    
    with patch("django.core.mail.utils.DNS_NAME", "漢字"):
        email = EmailMessage('subject', '', 'from@example.com', ['to@example.com'])
        email.encoding = 'utf-8'
        message = email.message()
        return message['Message-ID']

def probe_06_empty_dns_name():
    """O02: Behavior with empty DNS_NAME (edge case).
    Tests that empty string is handled without error.
    """
    from django.core.mail import EmailMessage
    from django.core.mail.utils import DNS_NAME
    
    with patch("django.core.mail.utils.DNS_NAME", ""):
        email = EmailMessage('subject', '', 'from@example.com', ['to@example.com'])
        email.encoding = 'iso-8859-1'
        message = email.message()
        return message['Message-ID']

def probe_07_none_dns_name():
    """O02: Behavior with None DNS_NAME (edge case).
    Tests that None is handled without error.
    """
    from django.core.mail import EmailMessage
    from django.core.mail.utils import DNS_NAME
    
    with patch("django.core.mail.utils.DNS_NAME", None):
        email = EmailMessage('subject', '', 'from@example.com', ['to@example.com'])
        email.encoding = 'iso-8859-1'
        try:
            message = email.message()
            return message['Message-ID']
        except Exception as e:
            return type(e).__name__

def probe_08_mixed_ascii_nonascii_domain():
    """O01: Message-ID header handles mixed ASCII/non-ASCII domains correctly.
    Tests domain like 'test.漢字.com'.
    """
    from django.core.mail import EmailMessage
    from django.core.mail.utils import DNS_NAME
    
    with patch("django.core.mail.utils.DNS_NAME", "test.漢字.com"):
        email = EmailMessage('subject', '', 'from@example.com', ['to@example.com'])
        email.encoding = 'iso-8859-1'
        message = email.message()
        return message['Message-ID']

def probe_09_dns_name_with_hyphen():
    """O02: Behavior with hyphenated non-ASCII DNS_NAME (edge case).
    Tests domain like 'test-漢字.com'.
    """
    from django.core.mail import EmailMessage
    from django.core.mail.utils import DNS_NAME
    
    with patch("django.core.mail.utils.DNS_NAME", "test-漢字.com"):
        email = EmailMessage('subject', '', 'from@example.com', ['to@example.com'])
        email.encoding = 'iso-8859-1'
        message = email.message()
        return message['Message-ID']

def probe_10_unicode_dns_name_no_encoding_set():
    """PRESERVE: Message-ID header works when no encoding is set (uses DEFAULT_CHARSET).
    Tests default behavior preservation.
    """
    from django.core.mail import EmailMessage
    from django.core.mail.utils import DNS_NAME
    
    with patch("django.core.mail.utils.DNS_NAME", "漢字"):
        email = EmailMessage('subject', '', 'from@example.com', ['to@example.com'])
        # Don't set encoding - use default
        message = email.message()
        return message['Message-ID']

def probe_11_idna_failure_handling():
    """O03 [A vs C vs D]: Behavior when IDNA encoding fails (e.g., invalid unicode).
    Tests fallback behavior on UnicodeError vs other exceptions.
    """
    from django.core.mail import EmailMessage
    from django.core.mail.utils import DNS_NAME
    
    # Create a string that will cause IDNA encoding to fail
    # Using surrogate pairs or invalid sequences - but we'll use a known problematic one
    # Python's idna encoding fails on certain malformed inputs
    with patch("django.core.mail.utils.DNS_NAME", "\ud800"):
        email = EmailMessage('subject', '', 'from@example.com', ['to@example.com'])
        email.encoding = 'iso-8859-1'
        try:
            message = email.message()
            return message['Message-ID']
        except Exception as e:
            return type(e).__name__

def probe_12_ascii_dns_name_with_punycode():
    """O02: Behavior when DNS_NAME is already punycode (e.g., 'xn--p8s937b').
    Should not double-encode.
    """
    from django.core.mail import EmailMessage
    from django.core.mail.utils import DNS_NAME
    
    with patch("django.core.mail.utils.DNS_NAME", "xn--p8s937b"):
        email = EmailMessage('subject', '', 'from@example.com', ['to@example.com'])
        email.encoding = 'iso-8859-1'
        message = email.message()
        return message['Message-ID']

def probe_13_unicode_dns_name_in_reply_to():
    """O04: Fix applies to all email message classes that inherit from base.
    Test with EmailMultiAlternatives which inherits from EmailMessage.
    """
    from django.core.mail import EmailMultiAlternatives
    from django.core.mail.utils import DNS_NAME
    
    with patch("django.core.mail.utils.DNS_NAME", "漢字"):
        email = EmailMultiAlternatives('subject', '', 'from@example.com', ['to@example.com'])
        email.encoding = 'iso-8859-1'
        message = email.message()
        return message['Message-ID']

def probe_14_unicode_dns_name_with_cc():
    """O04: Fix applies when CC headers are present (tests interaction with header processing).
    """
    from django.core.mail import EmailMessage
    from django.core.mail.utils import DNS_NAME
    
    with patch("django.core.mail.utils.DNS_NAME", "漢字"):
        email = EmailMessage('subject', '', 'from@example.com', ['to@example.com'], cc=['cc@example.com'])
        email.encoding = 'iso-8859-1'
        message = email.message()
        return message['Message-ID']

def probe_15_unicode_dns_name_with_bcc():
    """O04: Fix applies when BCC headers are present.
    """
    from django.core.mail import EmailMessage
    from django.core.mail.utils import DNS_NAME
    
    with patch("django.core.mail.utils.DNS_NAME", "漢字"):
        email = EmailMessage('subject', '', 'from@example.com', ['to@example.com'], bcc=['bcc@example.com'])
        email.encoding = 'iso-8859-1'
        message = email.message()
        return message['Message-ID']

def probe_16_unicode_dns_name_with_reply_to():
    """O04: Fix applies when Reply-To headers are present.
    """
    from django.core.mail import EmailMessage
    from django.core.mail.utils import DNS_NAME
    
    with patch("django.core.mail.utils.DNS_NAME", "漢字"):
        email = EmailMessage('subject', '', 'from@example.com', ['to@example.com'], reply_to=['reply@example.com'])
        email.encoding = 'iso-8859-1'
        message = email.message()
        return message['Message-ID']

def probe_17_unicode_dns_name_with_extra_headers():
    """O04: Fix applies when extra headers are present (tests interaction with extra_headers processing).
    """
    from django.core.mail import EmailMessage
    from django.core.mail.utils import DNS_NAME
    
    with patch("django.core.mail.utils.DNS_NAME", "漢字"):
        email = EmailMessage(
            'subject', 
            '', 
            'from@example.com', 
            ['to@example.com'],
            headers={'X-Custom': 'value'}
        )
        email.encoding = 'iso-8859-1'
        message = email.message()
        return message['Message-ID']

def probe_18_unicode_dns_name_socket_failure():
    """O03 [C vs D]: Behavior when socket.getfqdn() returns something that IDNA encoding fails on.
    Tests different fallback strategies between patches.
    """
    from django.core.mail import EmailMessage
    from django.core.mail.utils import DNS_NAME
    import socket
    
    # Mock socket.getfqdn to return problematic value
    original_getfqdn = socket.getfqdn
    def mock_getfqdn():
        return "\ud800"  # Invalid surrogate pair
    
    with patch("socket.getfqdn", mock_getfqdn):
        # Also patch DNS_NAME to avoid cache interference
        with patch("django.core.mail.utils.DNS_NAME", "\ud800"):
            email = EmailMessage('subject', '', 'from@example.com', ['to@example.com'])
            email.encoding = 'iso-8859-1'
            try:
                message = email.message()
                return message['Message-ID']
            except Exception as e:
                return type(e).__name__

def probe_19_unicode_dns_name_long_domain():
    """O01: Message-ID header handles long non-ASCII domains correctly.
    Tests domain like 'very-long-domain-name-with-unicode-漢字.com'.
    """
    from django.core.mail import EmailMessage
    from django.core.mail.utils import DNS_NAME
    
    with patch("django.core.mail.utils.DNS_NAME", "very-long-domain-name-with-unicode-漢字.com"):
        email = EmailMessage('subject', '', 'from@example.com', ['to@example.com'])
        email.encoding = 'iso-8859-1'
        message = email.message()
        return message['Message-ID']

def probe_20_unicode_dns_name_with_numbers():
    """O02: Behavior with DNS_NAME containing numbers and unicode (e.g., 'test123.漢字').
    Tests mixed alphanumeric + unicode.
    """
    from django.core.mail import EmailMessage
    from django.core.mail.utils import DNS_NAME
    
    with patch("django.core.mail.utils.DNS_NAME", "test123.漢字"):
        email = EmailMessage('subject', '', 'from@example.com', ['to@example.com'])
        email.encoding = 'iso-8859-1'
        message = email.message()
        return message['Message-ID']


# ---- harness (appended by m4/probes.py) ----
if __name__ == "__main__":
    import json as _json, re as _re, signal as _signal, sys as _sys

    def _canon(x, depth=0):
        if depth > 6:
            return "<deep>"
        if isinstance(x, dict):
            return {str(k): _canon(v, depth + 1) for k, v in sorted(x.items(), key=lambda kv: repr(kv[0]))}
        if isinstance(x, (set, frozenset)):
            return sorted((_canon(v, depth + 1) for v in x), key=repr)
        if isinstance(x, (list, tuple)):
            return [_canon(v, depth + 1) for v in x]
        if isinstance(x, (str, int, float, bool)) or x is None:
            return x
        return type(x).__name__ + ":" + repr(x)

    def _norm(s):
        s = _re.sub(r"0x[0-9a-fA-F]+", "0x?", s)
        return _re.sub(r"/tmp/[^\s'\"]+", "/tmp/?", s)[:2000]

    def _alarm(*_):
        raise TimeoutError("probe timeout")
    _signal.signal(_signal.SIGALRM, _alarm)
    _names = sorted(n for n, f in list(globals().items()) if n.startswith("probe_") and callable(f))
    for _n in _names:
        _f = globals()[_n]
        _tag = ((_f.__doc__ or "").strip().split(":", 1)[0] or "?")[:12]
        _signal.alarm(20)
        try:
            _out = "RET " + _norm(_json.dumps(_canon(_f()), sort_keys=True, default=repr))
        except BaseException as _e:
            _out = "EXC " + type(_e).__name__ + ": " + _norm(str(_e))[:300]
        finally:
            _signal.alarm(0)
        _sys.__stdout__.write("@@PROBE " + _json.dumps({"id": _n, "tag": _tag, "out": _out}) + "\n")
        _sys.__stdout__.flush()
