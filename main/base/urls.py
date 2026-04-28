from django.urls import path,include
from . import views

urlpatterns=[
    path('',views.home),
    path('generate/',views.generate),
    path('freelancers',views.freelancers)
]