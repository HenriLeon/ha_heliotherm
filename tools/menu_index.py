"""Brötje 7709620-05 pp. 40–60. Page means a menu topic, not a wire address."""
from pathlib import Path


def load_routes():
    routes = {}
    for line in Path(__file__).with_name("menu-routes.txt").read_text(encoding="utf8").splitlines():
        page, de, en, codes = line.split("|")
        for token in codes.split():
            kind = "MP" if token.startswith("M") else "SP"
            bounds = token.lstrip("M").split("-")
            for n in range(int(bounds[0]), int(bounds[-1]) + 1):
                key = f"{kind}{n}"
                if key in routes:
                    raise ValueError(f"Duplicate address {key}")
                routes[key] = ([de, en], int(page) if page != "-" else None)
    return routes
