# accounts/templatetags/form_filters.py
from django import template

register = template.Library()

@register.filter(name='add_class')
def add_class(field, css_class):
    """Add a CSS class to a form field"""
    if hasattr(field, 'as_widget'):
        # Preserve existing classes + add new one
        existing_classes = field.field.widget.attrs.get('class', '')
        new_classes = f"{existing_classes} {css_class}".strip()
        return field.as_widget(attrs={'class': new_classes})
    return field

@register.filter(name='add_placeholder')
def add_placeholder(field, placeholder_text):
    """Add placeholder to form field"""
    if not hasattr(field, 'as_widget'):
        return field
    
    attrs = field.field.widget.attrs.copy()
    attrs['placeholder'] = placeholder_text
    
    return field.as_widget(attrs=attrs)