from django.urls import path
from weather import views
 
urlpatterns = [
    path('', views.index),
    path('weather_day', views.weather_day),
    path('weather_week', views.weather_week),
    path('weather_month', views.weather_month),
]