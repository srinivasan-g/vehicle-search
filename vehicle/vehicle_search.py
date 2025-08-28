import requests
import json
import re
from urllib.parse import urljoin
from bs4 import BeautifulSoup

class VehicleScraper:
    def __init__(self, make, model, url):
        self.make = make
        self.model = model
        self.url = url
        self.soup = None
        self.specs = {
            "engine": {},
            "trims": [],
            "features": {}
        }

    def title(self):
        if self.soup:
            return self.soup.title.string
        return None

    def fetch_vehicle_webdata(self):
        if not hasattr(self, 'specs') or self.specs is None:
            self.specs = {}
        
        try:
            response = requests.get(self.url, timeout=10)
            response.raise_for_status()
            self.soup = BeautifulSoup(response.text, "html.parser")
        except requests.RequestException as e:
            print(f"Error fetching vehicle data: {e}")
            return self.specs

        self._extract_json_ld()
        self._extract_from_body()
        self._follow_relevant_links()
        
        # Ensure specs is a dict
        if self.specs is None:
            self.specs = {}

        return self.specs


    def _extract_json_ld(self):
        for script in self.soup.find_all("script", type="application/ld+json"):
            try:
                data = json.loads(script.string)
                self.merge_specs(self._extract_specs_from_data(json.dumps(data)))
                # print("Extracted data from JSON-LD.")
            except (json.JSONDecodeError, AttributeError):
                continue

    def _extract_from_body(self):
        spec_sections = self.soup.select("table.specs, div.specs, section#specifications, .specs-table")
        
        if not spec_sections:
            spec_sections = self.soup.find_all(["p", "li", "span", "dt", "dd", "h1", "h2", "h3", "div"])

        for section in spec_sections:
            text = section.get_text(" ", strip=True)
            if len(text) > 3:
                self.merge_specs(self._extract_specs_from_data(text))
                
    def _follow_relevant_links(self):
        keywords = ["spec", "specs", "specification", "features", "dimensions", "performance", "engine"]
        links = {
            urljoin(self.url, a['href'])
            for a in self.soup.find_all("a", href=True)
            if any(kw in a['href'].lower() for kw in keywords) and not urljoin(self.url, a['href']) == self.url
        }
        
        for link in list(links)[:3]:
            try:
                r = requests.get(link, timeout=10)
                r.raise_for_status()
                soup2 = BeautifulSoup(r.text, "html.parser")
                text_content = soup2.get_text(" ", strip=True)
                self.merge_specs(self._extract_specs_from_data(text_content))
            except requests.RequestException:
                print(f"Failed to fetch {link}")
                continue

    def _extract_specs_from_data(self, data):
        new_specs = {
            "features": {}
        }

        # --- Features ---
        feature_keywords = ["sunroof", "head-up display", "adaptive cruise", "LED headlights",
                            "climate control", "apple carplay", "android auto", "lane assist",
                            "reverse camera", "parking sensors", "wireless charging", "dimensions", 
                            "length", "width", "height", "curb weight", "engine", "trims", "features",
                            "safety ratings", "crash test ratings", "trim", "variant"]
        for kw in feature_keywords:
            if re.search(re.escape(kw), data, re.IGNORECASE):
                if kw not in new_specs["features"]:
                    new_specs["features"][kw] = []
                new_specs["features"][kw].append(data)

        return new_specs

    def merge_specs(self, new):
        for feat, descs in new.get("features", {}).items():
            if feat not in self.specs["features"]:
                self.specs["features"][feat] = []
            for d in descs:
                if d not in self.specs["features"][feat]:
                    self.specs["features"][feat].append(d)