import django_filters
from django.core.exceptions import ValidationError

EMPTY_VALUES = ['' , None ,[] , {}]


class CharInFilter(django_filters.BaseInFilter , django_filters.CharFilter):
    """Comma-seperated : ?status=paid,shipeed"""

class StableOrderingFilter(django_filters.OrderingFilter):
    def filter(self, queryset, value):
        if not value:
            return queryset
        ordering  =  [self.get_ordering_value(param) for param in  value]
        return queryset.order_by(*ordering , 'id')
def apply_filter(filterset_class , filters , queryset):

    if filters is None:
        filters ={}
    cleaned_filters = {}

    for key, value in filters.items():
        if value not in EMPTY_VALUES:
            cleaned_filters[key] = value
    filterset = filterset_class(cleaned_filters , queryset)
    if not filterset.is_valid():
        raise ValidationError(
            {field:list(messages) for field ,messages in filterset.errors.items()}
        )
    return filterset.qs