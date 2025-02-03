from django.core.validators import BaseValidator
from django.utils.deconstruct import deconstructible
from django.utils.translation import gettext_lazy as _


@deconstructible
class GreaterThanValidator(BaseValidator):
    message = _("Ensure value is greater than %(gt_value)s")
    code = "gt_value"

    def compare(self, a, b):
        print(f"{a=}, {b=}")
        return a <= b
