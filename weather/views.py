from django.http import HttpResponse
from django.shortcuts import render
from datetime import datetime

# For weather
import openmeteo_requests

import pandas as pd
import requests_cache
from retry_requests import retry

def get_weather_day():
    # Setup the Open-Meteo API client with cache and retry on error
    cache_session = requests_cache.CachedSession('.cache', expire_after=3600)
    retry_session = retry(cache_session, retries=5, backoff_factor=0.2)
    openmeteo = openmeteo_requests.Client(session=retry_session)

    # Make sure all required weather variables are listed here
    # The order of variables in hourly or daily is important to assign them correctly below
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": 55.0344,
        "longitude": 82.9434,
        "current": "temperature_2m",
        "forecast_days": 1,
    }
    responses = openmeteo.weather_api(url, params=params)

    # Process first location. Add a for-loop for multiple locations or weather models
    response = responses[0]
    print(f"Coordinates: {response.Latitude()}°N {response.Longitude()}°E")
    print(f"Elevation: {response.Elevation()} m asl")
    print(f"Timezone difference to GMT+0: {response.UtcOffsetSeconds()}s")

    # Process current data. The order of variables needs to be the same as requested.
    current = response.Current()
    current_temperature_2m = current.Variables(0).Value()

    print(f"\nCurrent time: {current.Time()}")
    print(f"Current temperature_2m: {current_temperature_2m}")

    return current_temperature_2m

def get_weather_month():
    # Setup the Open-Meteo API client with cache and retry on error
    cache_session = requests_cache.CachedSession('.cache', expire_after=3600)
    retry_session = retry(cache_session, retries=5, backoff_factor=0.2)
    openmeteo = openmeteo_requests.Client(session=retry_session)

    # Make sure all required weather variables are listed here
    # The order of variables in hourly or daily is important to assign them correctly below
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": 55.0344,
        "longitude": 82.9434,
        "daily": "temperature_2m_min",
        "past_days": 14,
        "forecast_days": 14,
    }
    responses = openmeteo.weather_api(url, params=params)

    # Process first location. Add a for-loop for multiple locations or weather models
    response = responses[0]
    # print(f"Coordinates: {response.Latitude()}°N {response.Longitude()}°E")
    # print(f"Elevation: {response.Elevation()} m asl")
    # print(f"Timezone difference to GMT+0: {response.UtcOffsetSeconds()}s")

    # Process daily data. The order of variables needs to be the same as requested.
    daily = response.Daily()
    daily_temperature_2m_min = daily.Variables(0).ValuesAsNumpy()

    daily_data = {"date": pd.date_range(
        start=pd.to_datetime(daily.Time(), unit="s", utc=True),
        end=pd.to_datetime(daily.TimeEnd(), unit="s", utc=True),
        freq=pd.Timedelta(seconds=daily.Interval()),
        inclusive="left"
    )}

    daily_data["temperature_2m_min"] = daily_temperature_2m_min

    daily_dataframe = pd.DataFrame(data=daily_data)
    print(daily_dataframe)

    return daily_dataframe

def get_weather_week():
    # Setup the Open-Meteo API client with cache and retry on error
    cache_session = requests_cache.CachedSession('.cache', expire_after=3600)
    retry_session = retry(cache_session, retries=5, backoff_factor=0.2)
    openmeteo = openmeteo_requests.Client(session=retry_session)

    # Make sure all required weather variables are listed here
    # The order of variables in hourly or daily is important to assign them correctly below
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": 55.0344,
        "longitude": 82.9434,
        "daily": "temperature_2m_min",
        "past_days": 0,
        "forecast_days": 7,
    }
    responses = openmeteo.weather_api(url, params=params)

    # Process first location. Add a for-loop for multiple locations or weather models
    response = responses[0]
    # print(f"Coordinates: {response.Latitude()}°N {response.Longitude()}°E")
    # print(f"Elevation: {response.Elevation()} m asl")
    # print(f"Timezone difference to GMT+0: {response.UtcOffsetSeconds()}s")

    # Process daily data. The order of variables needs to be the same as requested.
    daily = response.Daily()
    daily_temperature_2m_min = daily.Variables(0).ValuesAsNumpy()

    daily_data = {"date": pd.date_range(
        start=pd.to_datetime(daily.Time(), unit="s", utc=True),
        end=pd.to_datetime(daily.TimeEnd(), unit="s", utc=True),
        freq=pd.Timedelta(seconds=daily.Interval()),
        inclusive="left"
    )}

    daily_data["temperature_2m_min"] = daily_temperature_2m_min

    daily_dataframe = pd.DataFrame(data=daily_data)
    print(daily_dataframe)

    return daily_dataframe


def index(request):
    return render(request, "index.html")

def weather_day(request):
    datetime_ = datetime.now().strftime("%Y.%m.%d")
    current_time = datetime.now().strftime("%H:%M:%S")
    weather_data = get_weather_day()
    return render(request, "day.html", {'weather': weather_data, 'current_time': current_time, "datetime": datetime_})

def weather_week(request):
    datetime_ = datetime.now().strftime("%Y.%m.%d")
    current_time = datetime.now().strftime("%H:%M:%S")
    weather_data = get_weather_week()
    return render(request, "week.html", {'weather': weather_data["temperature_2m_min"], 'current_time': current_time, "datetime": datetime_})

def weather_month(request):
    datetime_ = datetime.now().strftime("%Y.%m.%d")
    current_time = datetime.now().strftime("%H:%M:%S")
    weather_data = get_weather_month()
    # print(f'\n\nHERE|{weather_data["temperature_2m_min"]}|\n\n')
    return render(request, "month.html", {'weather': weather_data["temperature_2m_min"], 'current_time': current_time, "datetime": datetime_})

