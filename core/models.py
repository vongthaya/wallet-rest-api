from django.conf import settings
from django.db import models
from django.db.models.functions import Now


class Wallet(models.Model):
    owner = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    balance = models.DecimalField(max_digits=18, decimal_places=0, db_default=0)
    created_dt = models.DateTimeField(db_default=Now())
    updated_dt = models.DateTimeField(db_default=Now())
    currency = models.CharField(max_length=3, db_default="LAK")

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(balance__gte=0),
                name="chk_core_wallet_balance_non_negative"
            ),
            models.CheckConstraint(
                condition=models.Q(currency="LAK"),
                name="chk_core_wallet_currency_lak"
            ),
        ]
