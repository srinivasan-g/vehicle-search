from datetime import datetime
from googlesearch import search

class MakeModelYear:
    def __init__(self, make, model):
        self.make = make
        self.model = model

    def display_info(self):
        print(f"Vehicle Information: {self.make} {self.model}")

    def getCompanyUrl(self):
        query = f"{self.make} {self.model} official site"
        urls = list(search(query, num_results=5))
        
        # First try exact brand match
        for url in urls:
            if self.make.lower() in url.lower():
                return url
        
        # If no match, return first result
        if urls:
            return urls[0]
        
        return None

#Inheritance

