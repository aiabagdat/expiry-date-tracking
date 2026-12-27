from datetime import date

import pytest
from django.contrib.auth import get_user_model
from django.db import IntegrityError
from django.urls import reverse

from batches.models import Batch

LIST, NEW, SEARCH = reverse("daily_list"), reverse("batch_new"), reverse("product_search")


def action_url(batch):
    return reverse("batch_action", args=[batch.pk])


@pytest.mark.parametrize("url", [LIST, NEW, SEARCH])
def test_at01_anonymous_user_is_sent_to_login(client, db, url):
    response = client.get(url)
    assert response.status_code == 302 and response.url.startswith(reverse("login"))


def test_at01_seller_cannot_reach_another_store(
    client, seller, stores, make_product, make_batch, today
):
    batch = make_batch(make_product(), date(2027, 1, 12), 5, store=stores[1])
    client.force_login(seller)
    for url in (LIST, NEW):
        response = client.get(url, {"store": stores[1].pk})
        assert response.status_code == 403
        assert batch.product.name not in response.content.decode()
    assert client.post(action_url(batch), {"action": "sold", "quantity": 1}).status_code == 404
    batch.refresh_from_db()
    assert batch.remaining_quantity == 5


def test_at01_owner_sees_every_store(client, owner, stores, make_product, make_batch, today):
    for number, store in enumerate(stores, 1):
        make_batch(make_product(number), date(2027, 1, 12), 5, store=store)
    client.force_login(owner)
    for number, store in enumerate(stores, 1):
        page = client.get(LIST, {"store": store.pk}).content.decode()
        assert f"Product {number}" in page


def test_user_without_a_role_is_refused(client, stores):
    client.force_login(get_user_model().objects.create_user("nobody"))
    assert client.get(LIST).status_code == 403


def test_store_must_be_a_number(client, owner):
    client.force_login(owner)
    assert client.get(LIST, {"store": "abc"}).status_code == 403


def test_at05_search_by_code_and_by_name(client, seller, make_product):
    product = make_product(7)
    client.force_login(seller)
    for query in (product.barcode, "Product 7"):
        [found] = client.get(SEARCH, {"q": query}).json()["products"]
        assert found["id"] == product.pk
    assert client.get(SEARCH, {"q": "P"}).json()["products"] == []


def test_at05_shared_barcode_returns_every_dish(client, seller, make_product):
    code = "2000000000053"
    for number in range(12):
        make_product(number, barcode=code)
    client.force_login(seller)
    found = client.get(SEARCH, {"q": code}).json()["products"]
    assert len(found) == 12


def test_same_barcode_and_name_is_refused(make_product):
    make_product(7)
    with pytest.raises(IntegrityError):
        make_product(7)


def test_core_workflow_from_receipt_to_outcome(client, seller, stores, make_product, today):
    product = make_product()
    client.force_login(seller)
    data = {"product": product.pk, "expiry_date": "2027-01-12", "quantity": "5"}
    assert client.post(NEW, data).status_code == 302
    batch = Batch.objects.get()
    assert batch.store == stores[0]
    assert product.name in client.get(LIST).content.decode()

    client.post(action_url(batch), {"action": "counted", "quantity": "3"})
    client.post(action_url(batch), {"action": "sold", "quantity": "3"})
    batch.refresh_from_db()
    assert batch.remaining_quantity == 0
    assert [event.kind for event in batch.events.all()] == ["created", "counted", "sold"]
    assert "Сегодня проверять нечего" in client.get(LIST).content.decode()


def test_at06_errors_are_shown_and_nothing_is_saved(client, seller, make_product, today):
    product = make_product()
    client.force_login(seller)
    page = client.post(NEW, {"product": product.pk, "quantity": "5"}).content.decode()
    assert "Укажите срок годности" in page and product.name in page
    page = client.post(
        NEW, {"product": product.pk, "expiry_date": "2027-01-09", "quantity": "5"}
    ).content.decode()
    assert "Срок годности уже истёк" in page
    assert not Batch.objects.exists()


@pytest.mark.parametrize("data", [{"action": "sold", "quantity": "abc"}, {"action": "counted"}])
def test_wrong_action_data_changes_nothing(client, seller, make_product, make_batch, today, data):
    batch = make_batch(make_product(), date(2027, 1, 12), 5)
    client.force_login(seller)
    client.post(action_url(batch), data)
    batch.refresh_from_db()
    assert batch.remaining_quantity == 5
