import json
import os
import requests
import pprint

from geopy import distance
import folium
from flask import Flask

from dotenv import load_dotenv


def get_coordinates(apikey, address):
    url = "https://geocode-maps.yandex.ru/1.x"
    params = {
        "geocode": address,
        "apikey": apikey,
        "format": "json"
    }

    response = requests.get(url, params=params)
    response.raise_for_status()

    geo_objects = response.json()['response']['GeoObjectCollection']['featureMember']
    
    if not geo_objects:
        return None
    
    location = geo_objects[0]['GeoObject']['Point']['pos']
    longitude, latitude = location.split(" ")

    return latitude, longitude


def read_json_file():
    with open("stations.json", "r", encoding="UTF-8") as stations_file:
        stations = json.load(stations_file)
        return stations


def get_stations_info(stations, user_coords):
    all_stations_info = []
    for station in stations:
        station_coords = station["latitude"], station["longitude"]
        dist = distance.distance(user_coords, station_coords).km
        station_info = {
            "title": station["name"],
            "distance": dist,
            "latitude": station["latitude"],
            "longitude": station["longitude"]
        }
        all_stations_info.append(station_info)
    return all_stations_info


def create_map(user_coords, sorted_stations):
    m = folium.Map(location=user_coords)
    for station in sorted_stations:
        folium.Marker(
    location=[station["latitude"], station["longitude"]],
    tooltip="Нажми!",
    popup=station["title"],
    icon=folium.Icon(color="blue"),
        ).add_to(m)
    m.save("map.html")


def open_map():
    with open('map.html') as file:
        return file.read()


def main():
    load_dotenv()
    apikey = os.getenv("apikey")
    addres = input("Где Вы находитесь? ")
    user_coords = get_coordinates(apikey, addres)
    file_stations = read_json_file()
    all_stations_info = get_stations_info(file_stations, user_coords)
    sorted_stations = sorted(all_stations_info, key=lambda x: x["distance"])[0:15]
    create_map(user_coords, sorted_stations)

    app = Flask(__name__)
    app.add_url_rule('/', 'station_map', open_map)
    app.run('0.0.0.0')


if __name__ == "__main__":
    main()
    