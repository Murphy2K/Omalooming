import requests
from bs4 import BeautifulSoup

# URL, mida soovime parseldada
url = "https://www.example.com"

# Laadime veebilehe sisu
response = requests.get(url)

# Kontrollime, kas päring õnnestus
if response.status_code == 200:
    # Loome BeautifulSoup objekti, kasutades veebilehe sisu
    soup = BeautifulSoup(response.content, 'html.parser')
    
    # Leiame kõik <a> elemendid
    links = soup.find_all('a')
    
    # Trükime kõik lingid välja
    for link in links:
        href = link.get('href')
        if href:
            print(href)
else:
    print(f"Failed to retrieve the webpage. Status code: {response.status_code}")
