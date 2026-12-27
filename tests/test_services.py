from datetime import date, timedelta

import pytest

from batches import services
from batches.models import Batch, BatchEvent
from catalogue.models import DailySales, ProductGroup

from .conftest import TODAY


def names(items):
    return [item.batch.product.name for item in items]


def test_at07_daily_list(make_product, make_batch, stores):
    for number, day in enumerate((9, 10, 13, 14), 1):
        make_batch(make_product(number), date(2027, 1, day), 1)
    items = services.daily_list(stores[0], TODAY)
    assert names(items) == ["Product 1", "Product 2", "Product 3"]
    assert [item.is_expired for item in items] == [True, False, False]


def test_at07_batch_at_risk_is_listed_before_its_warning_period(
    make_product, make_batch, sell, stores
):
    product = make_product()
    sell(product, per_day=2)
    make_batch(product, date(2027, 1, 20), 50)
    [item] = services.daily_list(stores[0], TODAY)
    assert item.risk == "at_risk" and not item.is_expiring_soon


def test_at08_case_c_counts_the_earlier_batch(make_product, make_batch, sell, stores):
    product = make_product()
    sell(product, per_day=2)
    make_batch(product, date(2027, 1, 14), 6)
    assert services.daily_list(stores[0], TODAY) == []
    make_batch(product, date(2027, 1, 13), 3)
    items = services.daily_list(stores[0], TODAY)
    assert [(i.batch.expiry_date.day, i.risk) for i in items] == [
        (13, "not_at_risk"), (14, "at_risk"),
    ]


def test_expired_batch_does_not_raise_the_risk_of_a_fresh_one(
    make_product, make_batch, sell, stores
):
    product = make_product()
    sell(product, per_day=2)
    make_batch(product, date(2027, 1, 9), 100)
    make_batch(product, date(2027, 1, 14), 8)
    assert [i.is_expired for i in services.daily_list(stores[0], TODAY)] == [True]


def test_at03_warning_period_of_the_group(make_product, make_batch, stores):
    group = ProductGroup.objects.create(name="Group", warning_days=5)
    make_batch(make_product(1, group=group), TODAY + timedelta(days=5), 1)
    make_batch(make_product(2), TODAY + timedelta(days=5), 1)
    assert names(services.daily_list(stores[0], TODAY)) == ["Product 1"]


def test_at04_average_uses_the_last_28_imported_days(make_product, sell, stores):
    product, other = make_product(1), make_product(2)
    sell(product, per_day=2, days=40)
    DailySales.objects.create(store=stores[0], product=product, date=TODAY, quantity=500)
    averages = services.average_sales(stores[0], TODAY)
    assert averages == {product.pk: 2}
    assert other.pk not in averages


@pytest.mark.parametrize(
    "quantity, day, accepted", [(0, 14, False), (1, 14, True), (1, 9, False), (1, 10, True)]
)
def test_at06_validation(quantity, day, accepted, make_product, stores, seller):
    arguments = (make_product(), stores[0], date(2027, 1, day), quantity, seller, TODAY)
    if accepted:
        assert services.register_batch(*arguments).remaining_quantity == quantity
    else:
        with pytest.raises(services.BatchError):
            services.register_batch(*arguments)
        assert not Batch.objects.exists()


def test_at09_new_count_changes_the_flag(make_product, make_batch, sell, stores, seller):
    product = make_product()
    sell(product, per_day=2)
    batch = make_batch(product, date(2027, 1, 14), 9)
    assert services.daily_list(stores[0], TODAY)[0].risk == "at_risk"
    services.confirm_quantity(batch.pk, 8, seller, TODAY)
    assert services.daily_list(stores[0], TODAY) == []


def test_count_must_be_possible(make_product, make_batch, seller):
    batch = make_batch(make_product(), date(2027, 1, 14), 9)
    for quantity in (-1, 10):
        with pytest.raises(services.BatchError):
            services.confirm_quantity(batch.pk, quantity, seller, TODAY)


def test_at11_exchange_in_two_parts_closes_the_batch(make_product, make_batch, stores, seller):
    batch = make_batch(make_product(), date(2027, 1, 9), 10)
    assert services.record_outcome(batch.pk, "exchanged", 4, seller, TODAY).remaining_quantity == 6
    assert len(services.daily_list(stores[0], TODAY)) == 1
    assert services.record_outcome(batch.pk, "exchanged", 6, seller, TODAY).remaining_quantity == 0
    assert services.daily_list(stores[0], TODAY) == []


def test_at11_discount(make_product, make_batch, seller):
    fresh = make_batch(make_product(1), date(2027, 1, 10), 5)
    fresh = services.record_outcome(fresh.pk, "discounted", None, seller, TODAY)
    assert fresh.is_discounted and fresh.remaining_quantity == 5
    expired = make_batch(make_product(2), date(2027, 1, 9), 5)
    with pytest.raises(services.BatchError):
        services.record_outcome(expired.pk, "discounted", None, seller, TODAY)


@pytest.mark.parametrize("kind, quantity", [("sold", 0), ("sold", None), ("sold", 6), ("lost", 1)])
def test_wrong_outcome_changes_nothing(kind, quantity, make_product, make_batch, seller):
    batch = make_batch(make_product(), date(2027, 1, 14), 5)
    with pytest.raises(services.BatchError):
        services.record_outcome(batch.pk, kind, quantity, seller, TODAY)
    batch.refresh_from_db()
    assert batch.remaining_quantity == 5
    assert batch.events.count() == 1


def test_at14_history(make_product, make_batch, seller):
    batch = make_batch(make_product(), date(2027, 1, 14), 9)
    services.confirm_quantity(batch.pk, 8, seller, TODAY)
    event = batch.events.last()
    assert (event.kind, event.old_quantity, event.new_quantity) == (BatchEvent.Kind.COUNTED, 9, 8)
    assert event.user == seller and event.created_at is not None
