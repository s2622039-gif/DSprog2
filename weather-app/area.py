import requests


def get_areas():

    url = "https://www.jma.go.jp/bosai/common/const/area.json"

    response = requests.get(url, timeout=10)
    response.raise_for_status()

    data = response.json()

    centers = data["centers"]
    offices = data["offices"]

    regions = []

    for center_code, center_info in centers.items():

        areas = []

        for office_code, office_info in offices.items():

            if office_info["parent"] == center_code:

                areas.append({
                    "code": office_code,
                    "name": office_info["name"]
                })

        regions.append({
            "name": center_info["name"],
            "areas": areas
        })

    return regions