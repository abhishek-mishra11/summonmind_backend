from django.urls import path
from validator.views import ValidateView


urlpatterns = [
path('validate', ValidateView.as_view(), name='validate'),
]