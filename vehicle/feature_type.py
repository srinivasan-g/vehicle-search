import re
from collections import Counter
from .feature_type_enum import FeatureType, PowerOption, CO2Option, EngineOption, FuelOption, SunroofOption

def clean_value(text: str, search: str) -> str:
   
    if isinstance(text, (list, dict)):
        text = str(text)
        
    search = search.lower()

    if search == FeatureType.POWER:
        matches = re.findall(r"[\d.,]+ ?kW(?: ?\([\d.,]+ ?hp\))?", text)
        grouped = {}
        for m in matches:
            if "298" in m or "219" in m:
                grouped["diesel_engine"] = m
            elif "11 kW" in m:
                grouped["charging_capacity"] = m
            elif "360" in m or "489" in m:
                grouped["system_output"] = m
            elif "230" in m or "313" in m:
                grouped["combustion_engine"] = m
            elif "145" in m or "197" in m:
                grouped["electric_motor"] = m
            else:
                grouped.setdefault("other", []).append(m)
        return grouped

    elif search == FeatureType.ENGINE.name.lower():
        matches = re.findall(r"(Petrol|Diesel|Plug-?in Hybrid|Hybrid|Electric)", text, re.IGNORECASE)
        clean = []
        for m in matches:
            m = m.strip().lower()
            if "plug" in m:
                val = "Plug-in Hybrid"
            else:
                val = m.capitalize()
            if val not in clean:
                clean.append(val)
        return clean

    elif search == FeatureType.FUEL.name.lower():
        fuel_section = re.search(r"Fuel consumption.*?[:\s]+([\d.,]+(?:-[\d.,]+)?)", text, re.IGNORECASE)
        if fuel_section:
            value = fuel_section.group(1).replace(',', '.')
            return [value]
        return []

    elif search == FeatureType.CO2.name.lower():
        co2_patterns = [
        re.compile(r"CO2 emissions.*?[:\s]+([\d.,]+(?:-[\d.,]+)?)", re.IGNORECASE),
        re.compile(r"Carbon Dioxide\s*\(CO2\)\s*Emissions\s*\(g/km\)\s*([\d\s\-]+)", re.IGNORECASE)
        ]

        matches = []
        for pattern in co2_patterns:
            for m in pattern.findall(text):
                numbers = re.findall(r"\d+", m.replace(',', '.'))
                matches.extend([num for num in numbers if float(num) > 0])

                if matches:
                    most_common = Counter(matches).most_common(1)[0][0]
                    return [f"{most_common} g/km"]

        return []

    elif search == FeatureType.SUNROOF.name.lower():
        matches = re.findall(r"(panoramic|glass|sunroof)", text, re.IGNORECASE)
        clean = []
        for m in matches:
            val = m.capitalize()
            if val not in clean:
                clean.append(val)
        return clean

    return text.split(".")[0].strip()