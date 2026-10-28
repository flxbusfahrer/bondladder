from django import template

from ads.services import serve

register = template.Library()


@register.inclusion_tag("ads/_slot.html")
def sponsored_slot(placement):
    """Usage: {% sponsored_slot "ladder_results_sidebar" %}"""
    return {"campaign": serve(placement)}
