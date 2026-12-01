RELATIONS = {}

def probe_mr1_username_maxlength_attribute():
    # The change request states that AuthenticationForm's username field "doesn't set maxlength HTML attribute"
    # and that this is a regression: it "doesn't render with maxlength HTML attribute anymore".
    # This implies that the rendered HTML for the username field should contain a 'maxlength' attribute.
    # We can check this by instantiating AuthenticationForm and examining the rendered widget attrs
    # for the username field, specifically whether 'maxlength' is present in the widget's final attrs.
    
    from django.contrib.auth.forms import AuthenticationForm
    from django.test import RequestFactory
    
    # Create a request to pass to AuthenticationForm (required for __init__)
    request = RequestFactory().get('/')
    
    # Create source and follow-up inputs: two instances of AuthenticationForm
    # The relation is about the presence of maxlength in the username field's rendered attributes
    # We'll check if the username field's widget has 'maxlength' in its attrs after initialization
    
    form1 = AuthenticationForm(request=request)
    # Get the username field's widget attrs - we need to see what gets rendered
    # The field's widget attrs are built during form initialization, including max_length setting
    # In __init__, AuthenticationForm sets self.fields['username'].max_length = self.username_field.max_length or 254
    # Then when the widget is rendered, CharField.widget_attrs() should add 'maxlength' if max_length is set
    
    # To get the actual HTML attributes that would be rendered, we can inspect the field's widget.attrs
    # after the form has been initialized, since widget_attrs() is called during field/widget setup
    
    # Get the username field
    username_field = form1.fields['username']
    
    # The widget is TextInput(attrs={'autofocus': True}) but then widget_attrs() is called
    # which should add maxlength based on the field's max_length
    
    # Check if maxlength appears in the widget's final attrs when rendered
    # We can simulate by calling widget_attrs on the field's widget
    widget = username_field.widget
    # Get widget attrs as they would be used in rendering
    widget_attrs = widget.attrs.copy()
    # Also call field's widget_attrs method which may add more attrs
    field_widget_attrs = username_field.widget_attrs(widget)
    # Combine them (field's widget_attrs should override base widget attrs)
    final_attrs = {**widget_attrs, **field_widget_attrs}
    
    # The relation is that 'maxlength' should be present in the final_attrs
    # Since the change request says it "doesn't set maxlength" (i.e., it's missing), 
    # the expected behavior is that it SHOULD be present, so the relation holds if it IS present
    
    # However, metamorphic relations compare two executions. Since the request describes a regression
    # (it used to work, now it doesn't), we need two versions. But we only have current code.
    # The MR should capture that for the same input (AuthenticationForm instantiation),
    # the username field's rendered widget must have maxlength attribute.
    
    # Actually, the request doesn't specify two different inputs - it states a property that must hold.
    # Since the rules require relations between two executions (source and follow-up inputs),
    # and the request doesn't specify any such pair, no metamorphic relation can be defined.
    
    # Given the instructions: "Only relations the change request states or directly implies by its own words"
    # and "If the request states none, return no relations", and the request only states a bug ("doesn't set")
    # without specifying any relation between two executions, we return empty.
    
    # Therefore, no probe function is needed as per the rules.
    # But the template requires a function definition if there were relations.
    # Since RELATIONS is empty, no functions should be defined.
    
    # However, the instructions say "Put a module-level dict RELATIONS = {...} before the functions"
    # and "reply with the module in one