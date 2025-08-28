
from bs4 import BeautifulSoup
import requests
import re
import pdfplumber
from urllib.parse import urljoin
import os
import json

class WebScraper:
    def __init__(self, url):
        self.url = url
        self.soup = None
        self.html = None
        self.vehicle_data = {
            "engine": {},
            "dimensions": {},
            "trims": [],
            "features": {}
        }

    def fetch_data(self):
        # fetching data from the web
        try:
            response = requests.get(self.url, timeout=10)
            response.raise_for_status()
            self.html = response.text
            self.soup = BeautifulSoup(self.html, "html.parser")
            return self.html
        except requests.RequestException as e:
            print(f"Error fetching data: {e}")
            return None

    def title(self):
        if self.soup:
            return self.soup.title.string
        return None

    def paragraphs(self, keyword):
        if self.soup:
            return [
                p.get_text(strip=True) + "\n"
                for p in self.soup.find_all('p')
                if re.search(rf'\b{keyword}\b', p.get_text(), re.IGNORECASE)
            ]
        return []

    def fetch_vehicle_pdf_data(self, make, model, year):
        specs = {}
        try:
            response = requests.get(self.url, timeout=10)
            response.raise_for_status()
            self.html = response.text
            self.soup = BeautifulSoup(self.html, "html.parser")
        except requests.RequestException as e:
            print(f"Error fetching vehicle data: {e}")
            
            if not self.soup:
                print("Failed to parse HTML.")
                return specs
        print("HTML fetched successfully.", self.url)
        
        # Extracting PDF links
        
        try:
            pdf_links = [a['href'] for a in self.soup.find_all("a", href=True) if a['href'].lower().endswith(".pdf")]
            base_url = self.url
            vehicle_pdf_links = [pdf for pdf in pdf_links if make.lower() in pdf.lower() and model.lower() in pdf.lower()]

            for pdf in vehicle_pdf_links:
                pdf_url = urljoin(base_url, pdf)
                print(f"Downloading PDF: {pdf_url}")
                r = requests.get(pdf_url, timeout=10)
                r.raise_for_status()
                filename = pdf_url.split("/")[-1]
                with open(filename, "wb") as f:
                    f.write(r.content)
                print(f"Saved {filename}")

                text = ""
                with pdfplumber.open(filename) as pdf:
                    for page in pdf.pages:
                        page_text = page.extract_text()
                        if page_text:
                            text += page_text + "\n"

                specs = parse_vehicle_brochure(text)

                if os.path.exists(filename):
                    os.remove(filename)

            # If PDF returned valid data, return early
            if specs and any(specs.values()):
                return specs

        except Exception as e:
            print(f"Error processing PDF: {e}")

    def fetch_vehicle_webdata(self, make, model, year):
        specs = {
            "engine": {},
            "dimensions": {},
            "trims": [],
            "features": {}
        }

        try:
            response = requests.get(self.url, timeout=10)
            response.raise_for_status()
            self.html = response.text
            self.soup = BeautifulSoup(self.html, "html.parser")
        except requests.RequestException as e:
            print(f"Error fetching vehicle data: {e}")
            return specs

        # --- Extract structured JSON if available ---
        for script in self.soup.find_all("script", type="application/ld+json"):
            try:
                data = json.loads(script.string)
                new_data = extract_specs({"paragraphs": [json.dumps(data)]})
                merge_specs(specs, new_data)
            except Exception:
                continue

        # --- Parse visible text content ---
        elements = self.soup.find_all(["table", "li", "div", "p", "span", "dt", "dd"])
        for el in elements:
            text = el.get_text(" ", strip=True)
            if len(text) > 3:  # avoid noise
                new_data = extract_specs({"paragraphs": [text]})
                merge_specs(specs, new_data)

        # --- Smart link following ---
        keywords = ["spec", "specs", "specification", "features", "dimensions", "performance", "engine"]
        links = [
            urljoin(self.url, a['href'])
            for a in self.soup.find_all("a", href=True)
            if any(kw in a['href'].lower() for kw in keywords)
        ]

        for link in links[:10]:  # follow first 10 relevant links
            try:
                r = requests.get(link, timeout=10)
                r.raise_for_status()
                soup2 = BeautifulSoup(r.text, "html.parser")
                for el in soup2.find_all(["table", "li", "div", "p", "span", "dt", "dd"]):
                    text = el.get_text(" ", strip=True)
                    new_data = extract_specs({"paragraphs": [text]})
                    merge_specs(specs, new_data)
            except requests.RequestException:
                continue

        return specs

    def fetch_vehicle_pdf_data_deep(self, make, model, year, depth=2):
        specs = {}
        visited = set()
        to_visit = [self.url]

        while to_visit and depth > 0:
            page_url = to_visit.pop()
            if page_url in visited:
                continue
            visited.add(page_url)

            try:
                response = requests.get(page_url, timeout=10)
                response.raise_for_status()
                soup = BeautifulSoup(response.text, "html.parser")
            except Exception as e:
                print(f"Error fetching {page_url}: {e}")
                continue

            # 1. Gather all PDF links on this page
            pdf_links = [urljoin(page_url, a['href']) for a in soup.find_all("a", href=True) if a['href'].lower().endswith(".pdf")]
            for pdf_url in pdf_links:
                print(f"Processing PDF: {pdf_url}")
                try:
                    r = requests.get(pdf_url, timeout=15)
                    r.raise_for_status()
                    filename = pdf_url.split("/")[-1]
                    with open(filename, "wb") as f:
                        f.write(r.content)

                    text = ""
                    with pdfplumber.open(filename) as pdf:
                        for page in pdf.pages:
                            page_text = page.extract_text()
                            if page_text:
                                text += page_text + "\n"

                    pdf_specs = parse_vehicle_brochure(text)
                    if pdf_specs and any(pdf_specs.values()):
                        self.merge_specs(specs, pdf_specs)

                    os.remove(filename)
                except Exception as e:
                    print(f"Failed PDF {pdf_url}: {e}")

            # 2. Queue new links (recursive crawl)
            for a in soup.find_all("a", href=True):
                href = a['href']
                full_url = urljoin(page_url, href)
                if full_url not in visited and any(x in href.lower() for x in ["pdf", "brochure", "specs"]):
                    to_visit.append(full_url)

            depth -= 1

        return specs


def extract_specs(data):
    specs = {
        "engine": {},
        "dimensions": {},
        "trims": [],
        "features": {}
    }

    paragraphs = data.get("paragraphs", [])

    for p in paragraphs:
        # --- Engine ---
        if match := re.search(r"(\d+)\s*PS", p):
            specs["engine"]["max_power_ps"] = int(match.group(1))
        if match := re.search(r"(\d+)\s*hp", p, re.IGNORECASE):
            specs["engine"]["max_power_hp"] = int(match.group(1))
        if match := re.search(r"(\d+)\s*Nm", p):
            specs["engine"]["max_torque_nm"] = int(match.group(1))
        if match := re.search(r"0[-–]60\s*mph\s*in\s*([\d\.]+)\s*sec", p, re.IGNORECASE):
            specs["engine"]["acceleration_0_60_mph_s"] = float(match.group(1))

        # --- Dimensions ---
        if match := re.search(r"Length\s*[:\-]?\s*(\d+)\s*mm", p, re.IGNORECASE):
            specs["dimensions"]["length_mm"] = int(match.group(1))
        if match := re.search(r"Width\s*[:\-]?\s*(\d+)\s*mm", p, re.IGNORECASE):
            specs["dimensions"]["width_mm"] = int(match.group(1))
        if match := re.search(r"Height\s*[:\-]?\s*(\d+)\s*mm", p, re.IGNORECASE):
            specs["dimensions"]["height_mm"] = int(match.group(1))
        if match := re.search(r"Wheelbase\s*[:\-]?\s*(\d+)\s*mm", p, re.IGNORECASE):
            specs["dimensions"]["wheelbase_mm"] = int(match.group(1))
        if match := re.search(r"Curb weight\s*[:\-]?\s*(\d+)\s*kg", p, re.IGNORECASE):
            specs["dimensions"]["curb_weight_kg"] = int(match.group(1))

        # --- Trims ---
        trims_keywords = ["GT-Line", "Sport", "Black Edition", "S line", "Platinum", "EX", "LX"]
        for t in trims_keywords:
            if t.lower() in p.lower() and t not in specs["trims"]:
                specs["trims"].append(t)

        # --- Features ---
        feature_keywords = [
            "dimensions","sunroof", "head-up display", "adaptive cruise", "LED headlights",
            "climate control", "apple carplay", "android auto", "lane assist",
            "reverse camera", "parking sensors", "wireless charging"
        ]
        for kw in feature_keywords:
            if kw.lower() in p.lower():
                specs["features"].setdefault(kw, []).append(p)

    return specs


def merge_specs(main, new):
    main["engine"].update(new.get("engine", {}))
    main["dimensions"].update(new.get("dimensions", {}))
    for trim in new.get("trims", []):
        if trim not in main["trims"]:
            main["trims"].append(trim)
    for feat, descs in new.get("features", {}).items():
        if feat not in main["features"]:
            main["features"][feat] = descs
        else:
            main["features"][feat].extend(d for d in descs if d not in main["features"][feat])
            
            
            
def parse_vehicle_brochure(text):
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    
    vehicle_data = {
        "engine": {},
        "dimensions": {},
        "trims": [],
        "features": {}
    }
    
    # Extract engine specs
    for line in lines:
        if "Displacement" in line:
            vehicle_data["engine"]["displacement"] = line.split()[-1]
        elif "Fuel Type" in line:
            vehicle_data["engine"]["fuel_type"] = line.split()[-1]
        elif "Max. Power" in line:
            match = re.search(r"(\d+)", line)
            if match:
                vehicle_data["engine"]["max_power"] = match.group(1)
        elif "Max. Torque" in line:
            match = re.search(r"(\d+)", line)
            if match:
                vehicle_data["engine"]["max_torque"] = match.group(1)
        elif "Seating Capacity" in line:
            match = re.search(r"(\d+)", line)
            if match:
                vehicle_data["seating_capacity"] = int(match.group(1))
        elif "Boot Space" in line:
            match = re.search(r"(\d+)", line)
            if match:
                vehicle_data["boot_space"] = int(match.group(1))
        elif "Fuel Tank Capacity" in line:
            match = re.search(r"(\d+)", line)
            if match:
                vehicle_data["fuel_tank"] = int(match.group(1))
    
    # Extract trims
    trim_line = next((line for line in lines if line.startswith("Trims")), "")
    vehicle_data["trims"] = re.findall(r"\w[\w\+\(\)\-]*", trim_line)
    
    # Extract features per trim
    current_trim = None
    for line in lines:
        if any(trim in line for trim in vehicle_data["trims"]):
            current_trim = next(trim for trim in vehicle_data["trims"] if trim in line)
            vehicle_data["features"][current_trim] = []
        elif line.startswith("•") and current_trim:
            vehicle_data["features"][current_trim].append(line[1:].strip())
    
    # Optional: extract dimensions
    for line in lines:
        if re.match(r"\d+\s+\d+\s+\d+", line):  # lines like 1800 2610 4365
            dims = line.split()
            if len(dims) == 3:
                vehicle_data["dimensions"]["width"] = int(dims[0])
                vehicle_data["dimensions"]["wheelbase"] = int(dims[1])
                vehicle_data["dimensions"]["length"] = int(dims[2])


    print('Vehicle Data:', vehicle_data)

    return vehicle_data


def merge_pdf_specs(main, new):
    main["engine"].update(new.get("engine", {}))
    main["dimensions"].update(new.get("dimensions", {}))
    main["trims"].extend([t for t in new.get("trims", []) if t not in main["trims"]])
    for feat, descs in new.get("features", {}).items():
        main["features"].setdefault(feat, []).extend(descs)
