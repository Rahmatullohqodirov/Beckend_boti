from django.urls import path
from .views import CheckView, SearchView

urlpatterns = [
    path("check/", CheckView.as_view(), name="check"),
    path("search/", SearchView.as_view(), name="search"),

]
