from django.urls import path

from . import views

urlpatterns = [
    path("", views.daily_list, name="daily_list"),
    path("batches/new/", views.batch_new, name="batch_new"),
    path("batches/<int:pk>/action/", views.batch_action, name="batch_action"),
    path("products/search/", views.product_search, name="product_search"),
]
