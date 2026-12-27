"""Operations on batches. Views call these functions and never change batches directly."""
from collections import defaultdict
from dataclasses import dataclass
from datetime import timedelta

from django.db import transaction
from django.db.models import Max, Sum

from catalogue.models import DailySales
from risk import rules

from .models import Batch, BatchEvent


class BatchError(Exception):
    """A change that the business rules do not allow. The text is shown to the seller."""


@dataclass
class ListItem:
    batch: Batch
    days_left: int
    is_expired: bool
    is_expiring_soon: bool
    risk: str


def average_sales(store, today):
    """Average daily sales per product id over the last 28 imported days before today."""
    sales = DailySales.objects.filter(store=store, date__lt=today)
    last_day = sales.aggregate(last=Max("date"))["last"]
    if last_day is None:
        return {}
    first_day = last_day - timedelta(days=rules.SALES_PERIOD_DAYS - 1)
    totals = (
        sales.filter(date__gte=first_day).values_list("product").annotate(total=Sum("quantity"))
    )
    return {product: rules.average_daily_sales(total) for product, total in totals}


def daily_list(store, today):
    """Open batches that are expired, expire soon or are at risk (FR-07, FR-08)."""
    batches = (
        Batch.objects.filter(store=store, remaining_quantity__gt=0)
        .select_related("product__group", "product__supplier")
        .order_by("expiry_date", "product__name", "pk")
    )
    averages = average_sales(store, today)
    earlier = defaultdict(list)
    items = []
    for batch in batches:
        expired = rules.is_expired(batch.expiry_date, today)
        soon = rules.is_expiring_soon(batch.expiry_date, today, batch.product.warning_days)
        risk = None
        if not expired:
            stock = rules.Stock(batch.remaining_quantity, batch.confirmed_on, batch.expiry_date)
            before = [s for s in earlier[batch.product_id] if s.expiry_date < batch.expiry_date]
            risk = rules.assess_risk(stock, before, averages.get(batch.product_id))
            earlier[batch.product_id].append(stock)
        if expired or soon or risk == rules.AT_RISK:
            left = rules.days_left(batch.expiry_date, today)
            items.append(ListItem(batch, left, expired, soon, risk))
    return items


@transaction.atomic
def register_batch(product, store, expiry_date, quantity, user, today):
    """FR-05 and FR-06."""
    if quantity <= 0:
        raise BatchError("Количество должно быть больше 0.")
    if rules.is_expired(expiry_date, today):
        raise BatchError("Срок годности уже истёк. Не принимайте этот товар.")
    batch = Batch.objects.create(
        product=product,
        store=store,
        expiry_date=expiry_date,
        received_quantity=quantity,
        remaining_quantity=quantity,
        confirmed_on=today,
    )
    _log(batch, BatchEvent.Kind.CREATED, 0, user)
    return batch


@transaction.atomic
def confirm_quantity(batch_id, quantity, user, today):
    """FR-09: a count on the shelf replaces the stored quantity."""
    batch = Batch.objects.select_for_update().get(pk=batch_id)
    if quantity < 0:
        raise BatchError("Количество не может быть меньше 0.")
    if quantity > batch.received_quantity:
        raise BatchError("Количество больше, чем было принято.")
    old = batch.remaining_quantity
    batch.remaining_quantity = quantity
    batch.confirmed_on = today
    batch.save(update_fields=["remaining_quantity", "confirmed_on"])
    _log(batch, BatchEvent.Kind.COUNTED, old, user)
    return batch


@transaction.atomic
def record_outcome(batch_id, kind, quantity, user, today):
    """FR-11, BR-07 and BR-08."""
    batch = Batch.objects.select_for_update().get(pk=batch_id)
    old = batch.remaining_quantity
    if kind == BatchEvent.Kind.DISCOUNTED:
        if rules.is_expired(batch.expiry_date, today):
            raise BatchError("Просроченный товар нельзя продать со скидкой. Обменяйте его.")
        batch.is_discounted = True
        batch.save(update_fields=["is_discounted"])
    elif kind in (BatchEvent.Kind.SOLD, BatchEvent.Kind.EXCHANGED):
        if quantity is None or quantity <= 0:
            raise BatchError("Количество должно быть больше 0.")
        if quantity > old:
            raise BatchError("Количество больше остатка.")
        batch.remaining_quantity = old - quantity
        batch.save(update_fields=["remaining_quantity"])
    else:
        raise BatchError("Неизвестное действие.")
    _log(batch, kind, old, user)
    return batch


def _log(batch, kind, old_quantity, user):
    BatchEvent.objects.create(
        batch=batch,
        kind=kind,
        old_quantity=old_quantity,
        new_quantity=batch.remaining_quantity,
        user=user,
    )
