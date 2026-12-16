from django.urls import path
from django.utils.translation import gettext_lazy as _

from . import views

app_name = 'sectors'

urlpatterns = [
    path(_('secteurs/'), views.sector_list, name='list'),
    path(_('secteurs/') + '<slug:slug>/', views.sector_detail, name='detail'),
]
