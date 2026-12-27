from django.contrib import messages
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_GET, require_POST

from accounts.access import allowed_stores, choose_store
from catalogue.models import Product

from . import services
from .forms import ActionForm, BatchForm
from .models import Batch, BatchEvent


def _list_url(store):
    return f"{reverse('daily_list')}?store={store.pk}"


@require_GET
def daily_list(request):
    store = choose_store(request.user, request.GET.get("store"))
    today = timezone.localdate()
    context = {
        "store": store,
        "stores": allowed_stores(request.user),
        "today": today,
        "items": services.daily_list(store, today),
    }
    return render(request, "batches/daily_list.html", context)


def batch_new(request):
    store = choose_store(request.user, request.GET.get("store"))
    form = BatchForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        data = form.cleaned_data
        try:
            batch = services.register_batch(
                data["product"], store, data["expiry_date"], data["quantity"],
                request.user, timezone.localdate(),
            )
        except services.BatchError as error:
            form.add_error(None, str(error))
        else:
            messages.success(request, f"Сохранено: {batch.product.name}")
            return redirect(f"{reverse('batch_new')}?store={store.pk}")
    # After an error the page shows the chosen product again.
    selected = form.cleaned_data.get("product") if form.is_bound else None
    context = {"form": form, "store": store, "selected": selected}
    return render(request, "batches/batch_new.html", context)


@require_POST
def batch_action(request, pk):
    # A batch of another store is reported as missing (SEC-02).
    batch = get_object_or_404(Batch, pk=pk, store__in=allowed_stores(request.user))
    form = ActionForm(request.POST)
    today = timezone.localdate()
    if not form.is_valid():
        messages.error(request, "Проверьте количество.")
        return redirect(_list_url(batch.store))
    action, quantity = form.cleaned_data["action"], form.cleaned_data["quantity"]
    try:
        if action == BatchEvent.Kind.COUNTED:
            if quantity is None:
                raise services.BatchError("Укажите количество.")
            services.confirm_quantity(batch.pk, quantity, request.user, today)
        else:
            services.record_outcome(batch.pk, action, quantity, request.user, today)
    except services.BatchError as error:
        messages.error(request, str(error))
    else:
        messages.success(request, f"Записано: {batch.product.name}")
    return redirect(_list_url(batch.store))


@require_GET
def product_search(request):
    """All products with this exact barcode, or up to 10 with this text in the name."""
    query = request.GET.get("q", "").strip()
    if len(query) < 2:
        return JsonResponse({"products": []})
    products = Product.objects.filter(barcode=query).order_by("name")
    if not products:
        products = Product.objects.filter(name__icontains=query).order_by("name")[:10]
    return JsonResponse(
        {"products": [{"id": p.pk, "name": p.name, "barcode": p.barcode} for p in products]}
    )
