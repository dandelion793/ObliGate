import socket
from unittest.mock import patch

def probe_01_idna_conversion_on_unicode_dns():
    """O01: message() converts DNS_NAME to IDNA when generating Message-ID for non-ASCII domain"""
    from django.core.mail import EmailMessage
    from django.core.mail.utils import DNS_NAME
    with patch('django.core.mail.utils.DNS_NAME', '漢字'):
        email = EmailMessage('subject', '', 'from@example.com', ['to@example.com'])
        email.encoding = 'iso-8859-1'
        msg = email.message()
        return msg['Message-ID']

def probe_02_idna_preserves_ascii_dns():
    """PRESERVE: message() preserves ASCII DNS_NAME without modification"""
    from django.core.mail import EmailMessage
    from django.core.mail.utils import DNS_NAME
    with patch('django.core.mail.utils.DNS_NAME', 'example.com'):
        email = EmailMessage('subject', '', 'from@example.com', ['to@example.com'])
        email.encoding = 'iso-8859-1'
        msg = email.message()
        return msg['Message-ID']

def probe_03_idna_pattern_match():
    """O03: uses domain.encode('idna').decode('ascii') pattern as in sanitize_address"""
    # This probe verifies the pattern is used by checking behavior consistency
    # with sanitize_address's known IDNA handling on same input
    from django.core.mail import EmailMessage
    from django.core.mail.message import sanitize_address
    from django.core.mail.utils import DNS_NAME
    with patch('django.core.mail.utils.DNS_NAME', '漢字.example.com'):
        # Get Message-ID domain part
        email = EmailMessage('subject', '', 'from@example.com', ['to@example.com'])
        email.encoding = 'iso-8859-1'
        msg = email.message()
        msgid = msg['Message-ID']
        # Extract domain from Message-ID (format: <...@domain>)
        import re
        match = re.search(r'@([^>]+)>', msgid)
        msgid_domain = match.group(1) if match else None
        
        # Get sanitized domain via sanitize_address pattern
        try:
            # sanitize_address needs an address, so construct one
            addr = 'test@漢字.example.com'
            # We'll extract the domain part after sanitization
            sanitized = sanitize_address(addr, 'iso-8859-1')
            # Parse domain from sanitized result
            sanitized_match = re.search(r'@([^>]+)>', sanitized)
            sanitized_domain = sanitized_match.group(1) if sanitized_match else None
        except Exception:
            sanitized_domain = None
            
        return {'msgid_domain': msgid_domain, 'sanitized_domain': sanitized_domain}

def probe_04_idna_applies_to_all_subclasses():
    """O04: fix applies to all email message classes inheriting from base"""
    from django.core.mail import EmailMessage, EmailMultiAlternatives
    from django.core.mail.utils import DNS_NAME
    with patch('django.core.mail.utils.DNS_NAME', '漢字'):
        # Test EmailMultiAlternatives which inherits from EmailMessage
        email = EmailMultiAlternatives('subject', '', 'from@example.com', ['to@example.com'])
        email.encoding = 'iso-8859-1'
        msg = email.message()
        return msg['Message-ID']

def probe_05_idna_empty_domain():
    """O01: handles empty DNS_NAME gracefully"""
    from django.core.mail import EmailMessage
    from django.core.mail.utils import DNS_NAME
    with patch('django.core.mail.utils.DNS_NAME', ''):
        email = EmailMessage('subject', '', 'from@example.com', ['to@example.com'])
        email.encoding = 'iso-8859-1'
        msg = email.message()
        return msg['Message-ID']

def probe_06_idna_none_domain():
    """O01: handles None DNS_NAME gracefully"""
    from django.core.mail import EmailMessage
    from django.core.mail.utils import DNS_NAME
    with patch('django.core.mail.utils.DNS_NAME', None):
        email = EmailMessage('subject', '', 'from@example.com', ['to@example.com'])
        email.encoding = 'iso-8859-1'
        msg = email.message()
        return msg['Message-ID']

def probe_07_idna_mixed_unicode_ascii():
    """O01: handles mixed Unicode/ASCII domains correctly"""
    from django.core.mail import EmailMessage
    from django.core.mail.utils import DNS_NAME
    with patch('django.core.mail.utils.DNS_NAME', '漢字.example.com'):
        email = EmailMessage('subject', '', 'from@example.com', ['to@example.com'])
        email.encoding = 'iso-8859-1'
        msg = email.message()
        return msg['Message-ID']

def probe_08_idna_utf8_encoding():
    """PRESERVE: behavior unchanged when encoding is utf-8"""
    from django.core.mail import EmailMessage
    from django.core.mail.utils import DNS_NAME
    with patch('django.core.mail.utils.DNS_NAME', '漢字'):
        email = EmailMessage('subject', '', 'from@example.com', ['to@example.com'])
        email.encoding = 'utf-8'
        msg = email.message()
        return msg['Message-ID']

def probe_09_idna_default_charset():
    """PRESERVE: behavior unchanged when using default charset"""
    from django.core.mail import EmailMessage
    from django.core.mail.utils import DNS_NAME
    with patch('django.core.mail.utils.DNS_NAME', '漢字'):
        email = EmailMessage('subject', '', 'from@example.com', ['to@example.com'])
        # Don't set encoding, use default
        msg = email.message()
        return msg['Message-ID']

def probe_10_idna_no_message_id_header():
    """O01: handles case where Message-ID is already set in extra_headers"""
    from django.core.mail import EmailMessage
    from django.core.mail.utils import DNS_NAME
    with patch('django.core.mail.utils.DNS_NAME', '漢字'):
        email = EmailMessage(
            'subject', '', 'from@example.com', ['to@example.com'],
            headers={'Message-ID': '<custom@example.com>'}
        )
        email.encoding = 'iso-8859-1'
        msg = email.message()
        return msg['Message-ID']

def probe_11_idna_make_msgid_called_with_idna():
    """O01: verify make_msgid is called with IDNA-encoded domain"""
    from django.core.mail import EmailMessage
    from django.core.mail.utils import DNS_NAME
    from email.utils import make_msgid
    import unittest.mock
    
    # Capture the domain argument passed to make_msgid
    captured_domains = []
    
    def capturing_make_msgid(domain=None, **kwargs):
        captured_domains.append(domain)
        return make_msgid(domain=domain, **kwargs)
    
    with patch('django.core.mail.message.make_msgid', side_effect=capturing_make_msgid), \
         patch('django.core.mail.utils.DNS_NAME', '漢字'):
        email = EmailMessage('subject', '', 'from@example.com', ['to@example.com'])
        email.encoding = 'iso-8859-1'
        email.message()
        return captured_domains[0] if captured_domains else None

def probe_12_idna_punycode_format():
    """O01: verifies resulting domain is proper punycode format (starts with xn--)"""
    from django.core.mail import EmailMessage
    from django.core.mail.utils import DNS_NAME
    import re
    with patch('django.core.mail.utils.DNS_NAME', '漢字'):
        email = EmailMessage('subject', '', 'from@example.com', ['to@example.com'])
        email.encoding = 'iso-8859-1'
        msg = email.message()
        msgid = msg['Message-ID']
        # Extract domain from Message-ID
        match = re.search(r'@([^>]+)>', msgid)
        domain = match.group(1) if match else ''
        return {'domain': domain, 'starts_with_xn': domain.startswith('xn--')}

def probe_13_idna_ascii_only_domain():
    """PRESERVE: ASCII-only domains remain unchanged"""
    from django.core.mail import EmailMessage
    from django.core.mail.utils import DNS_NAME
    with patch('django.core.mail.utils.DNS_NAME', 'example.com'):
        email = EmailMessage('subject', '', 'from@example.com', ['to@example.com'])
        email.encoding = 'iso-8859-1'
        msg = email.message()
        msgid = msg['Message-ID']
        import re
        match = re.search(r'@([^>]+)>', msgid)
        domain = match.group(1) if match else ''
        return domain

def probe_14_idna_unicode_hostname_edge_case():
    """O01: handles unicode hostname with special characters (emoji, etc.)"""
    from django.core.mail import EmailMessage
    from django.core.mail.utils import DNS_NAME
    with patch('django.core.mail.utils.DNS_NAME', '🌍.test'):
        email = EmailMessage('subject', '', 'from@example.com', ['to@example.com'])
        email.encoding = 'iso-8859-1'
        msg = email.message()
        return msg['Message-ID']

def probe_15_idna_long_unicode_domain():
    """O01: handles long unicode domain names"""
    from django.core.mail import EmailMessage
    from django.core.mail.utils import DNS_NAME
    # 20+ character unicode domain
    long_unicode = '漢字' * 10 + '.com'
    with patch('django.core.mail.utils.DNS_NAME', long_unicode):
        email = EmailMessage('subject', '', 'from@example.com', ['to@example.com'])
        email.encoding = 'iso-8859-1'
        msg = email.message()
        return msg['Message-ID']

def probe_16_idna_subclass_custom_message():
    """O04: verify custom subclasses that override message() still get IDNA handling"""
    from django.core.mail import EmailMessage
    from django.core.mail.utils import DNS_NAME
    
    class CustomEmailMessage(EmailMessage):
        # Override message but call parent to ensure IDNA logic is exercised
        def message(self):
            return super().message()
    
    with patch('django.core.mail.utils.DNS_NAME', '漢字'):
        email = CustomEmailMessage('subject', '', 'from@example.com', ['to@example.com'])
        email.encoding = 'iso-8859-1'
        msg = email.message()
        return msg['Message-ID']

def probe_17_idna_dns_name_property():
    """O01: handles DNS_NAME as property/cached object correctly"""
    from django.core.mail import EmailMessage
    from django.core.mail.utils import DNS_NAME
    # Test with actual DNS_NAME behavior - mock get_fqdn to return unicode
    with patch('django.core.mail.utils.socket.getfqdn', return_value='漢字.local'), \
         patch('django.core.mail.utils.DNS_NAME._fqdn', new_callable=lambda: None):
        # Force cache reset
        if hasattr(DNS_NAME, '_fqdn'):
            delattr(DNS_NAME, '_fqdn')
        email = EmailMessage('subject', '', 'from@example.com', ['to@example.com'])
        email.encoding = 'iso-8859-1'
        msg = email.message()
        return msg['Message-ID']

def probe_18_idna_no_encoding_set():
    """PRESERVE: behavior when no encoding is explicitly set (uses DEFAULT_CHARSET)"""
    from django.core.mail import EmailMessage
    from django.core.mail.utils import DNS_NAME
    from django.conf import settings
    original_default = settings.DEFAULT_CHARSET
    try:
        # Temporarily set DEFAULT_CHARSET to iso-8859-1 to test
        settings.DEFAULT_CHARSET = 'iso-8859-1'
        with patch('django.core.mail.utils.DNS_NAME', '漢字'):
            email = EmailMessage('subject', '', 'from@example.com', ['to@example.com'])
            # Don't set encoding explicitly
            msg = email.message()
            return msg['Message-ID']
    finally:
        settings.DEFAULT_CHARSET = original_default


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
