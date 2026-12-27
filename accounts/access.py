"""The only place that decides which stores a user may see (SEC-02)."""
from django.core.exceptions import PermissionDenied

from catalogue.models import Store

from .models import Profile


def allowed_stores(user):
    profile = Profile.objects.filter(user=user).first()
    if profile is None:
        raise PermissionDenied("У пользователя нет роли.")
    if profile.role == Profile.Role.OWNER:
        return Store.objects.order_by("name")
    return Store.objects.filter(pk=profile.store_id)


def choose_store(user, store_id=None):
    """The requested store, or the first allowed one. Other stores raise an error."""
    stores = allowed_stores(user)
    if not store_id:
        store = stores.first()
    elif str(store_id).isdigit():
        store = stores.filter(pk=store_id).first()
    else:
        store = None
    if store is None:
        raise PermissionDenied("Нет доступа к этому магазину.")
    return store
