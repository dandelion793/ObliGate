def probe_mr1_maxlength_present():
    # Build AuthenticationForm instance — use minimal valid setup to trigger username field rendering logic
    from django.contrib.auth.forms import AuthenticationForm
    from django.test import RequestFactory

    # Create a minimal request to satisfy __init__ requirement
    request = RequestFactory().get('/login/')

    # Instantiate form — this triggers __init__ which sets fields['username'].max_length
    form = AuthenticationForm(request=request)

    # Extract username field widget attrs via get_context (standard public rendering path)
    # We simulate what happens when the field is rendered: get_context on the widget
    username_field = form.fields['username']
    widget = username_field.widget

    # Get widget context — this calls widget_attrs() and builds attrs dict
    # Per Django widget contract: widget.get_context(name, value, attrs) returns dict with 'widget' key containing attrs
    context = widget.get_context('username', '', {})

    # The 'attrs' inside context['widget'] contains the final HTML attributes
    widget_attrs = context['widget']['attrs']

    # Check if 'maxlength' is present — this is the core MR: it *must* be present
    # The change request states it is *missing*, so the relation is: maxlength must be in attrs
    applicable = True
    holds = ['maxlength' in widget_attrs]

    return {"applicable": applicable, "holds": holds}