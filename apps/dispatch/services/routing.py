import requests


OSRM_URL = "https://router.project-osrm.org"


def get_osrm_time_matrix(locations):
    coordinates = ";".join(
        f"{location['lng']},{location['lat']}"
        for location in locations
    )

    url = f"{OSRM_URL}/table/v1/driving/{coordinates}"

    response = requests.get(
        url,
        params={"annotations": "duration"},
        timeout=3,
    )

    response.raise_for_status()

    data = response.json()

    if data.get("code") != "Ok":
        raise RuntimeError(
            f"OSRM error: {data.get('code')}"
        )

    return data["durations"]