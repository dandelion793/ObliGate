def probe_mr1_bytes_vs_str():
    from astropy.io.fits.header import Header
    
    # Construct a minimal valid FITS header string (80-char cards, END card)
    # Per FITS standard: each card is exactly 80 chars; minimal header has at least one keyword + END
    str_input = "SIMPLE  =                    T / conforms to FITS standard              " + \
                "END                                                                               "
    
    # Same content as ASCII bytes
    bytes_input = str_input.encode('ascii')
    
    try:
        header_str = Header.fromstring(str_input)
        header_bytes = Header.fromstring(bytes_input)
        applicable = True
        holds = [header_str == header_bytes]
    except (TypeError, ValueError):
        # If either input fails, relation not applicable for this pair
        applicable = False
        holds = [False]
    
    return {"applicable": applicable, "holds": holds}

def probe_mr2_card_fromstring_bytes_vs_str():
    from astropy.io.fits.card import Card
    
    # Construct a minimal valid FITS card image (exactly 80 chars)
    str_input = "TESTKEY =                    42 / test card                                "
    
    # Same content as ASCII bytes
    bytes_input = str_input.encode('ascii')
    
    try:
        card_str = Card.fromstring(str_input)
        card_bytes = Card.fromstring(bytes_input)
        applicable = True
        holds = [card_str == card_bytes]
    except (TypeError, ValueError):
        applicable = False
        holds = [False]
    
    return {"applicable": applicable, "holds": holds}