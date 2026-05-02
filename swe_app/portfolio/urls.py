from django.urls import path
from . import views

urlpatterns = [
    path('', views.portfolio, name='portfolio'),
    path('add_holding', views.add_holding, name='add_holding'),
    path('remove_holding', views.remove_holding, name='remove_holding'),
    path('clear_watchlist', views.clear_watchlist, name='clear_watchlist'),
]
