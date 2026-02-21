from django import template

register = template.Library()


@register.filter
def to(value, end):
    """Створює діапазон чисел від value до end (невключно)"""
    return range(value, end)

@register.filter
def get_item(dictionary, key):
    return dictionary.get(key)
