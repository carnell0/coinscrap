from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, WebDriverException
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup
import time
import sys
import json
import csv
from datetime import datetime

HEADLESS_MODE = True   
WAIT_TIMEOUT = 30    
EXTRA_WAIT = 5 
URL = "https://coinmarketcap.com/"
EXPORT_CSV = True 
EXPORT_JSON = True


def configure_chrome_options(headless=True):
    """Configure les options Chrome pour le scraping."""
    chrome_options = Options()
    
    if headless:
        chrome_options.add_argument("--headless")
        print("Mode: Headless (sans interface)")
    else:
        print("Mode: Avec interface graphique")
    
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument(
        "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.6778.265 Safari/537.36"
    )
    
    return chrome_options


def initialize_driver(chrome_options):
    """Initialise le driver Chrome."""
    try:
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=chrome_options)
        driver.set_page_load_timeout(120)
        return driver
    except WebDriverException as e:
        print(f"Erreur lors de l'initialisation du navigateur: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"Erreur inattendue: {e}")
        sys.exit(1)


def load_page(driver, url, wait_timeout, extra_wait):
    """Charge la page et attend le chargement des données."""
    try:
        print(f"Connexion à {url}...")
        driver.get(url)
        
        print(f"Attente du chargement du tableau (max {wait_timeout}s)...")
        WebDriverWait(driver, wait_timeout).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "table tbody tr"))
        )
        
        print(f"Attente finale du JavaScript ({extra_wait}s)...")
        time.sleep(extra_wait)
        print("Données chargées !")
        
        return True
    except TimeoutException:
        print(f"Erreur: Tableau non chargé en {wait_timeout} secondes.")
        print("Tentative de récupération des données disponibles...")
        return True  # On continue quand même
    except Exception as e:
        print(f"Erreur lors de l'attente des données: {e}")
        driver.quit()
        sys.exit(1)


def parse_table(html):
    """Parse le HTML et extrait les lignes du tableau."""
    soup = BeautifulSoup(html, "html.parser")
    
    try:
        table = soup.find("table")
        if not table:
            print("Erreur: Impossible de trouver le tableau des cryptomonnaies.")
            return None
        
        tbody = table.find("tbody")
        if not tbody:
            print("Erreur: Impossible de trouver le corps du tableau.")
            return None
        
        rows = tbody.find_all("tr")
        if not rows:
            print("Erreur: Aucune ligne trouvée dans le tableau.")
            return None
        
        print(f"\n✓ {len(rows)} cryptomonnaies trouvées sur CoinMarketCap")
        return rows
    except Exception as e:
        print(f"Erreur lors de l'analyse du HTML: {e}")
        return None


def extract_crypto_data(row, index):
    """Extrait les données d'une ligne de crypto."""
    try:
        cells = row.find_all("td")
        if len(cells) <= 2:
            return None
        
        # Rang
        rank = cells[0].get_text(strip=True) if len(cells) > 0 else str(index)
        
        # Nom et symbole
        name_cell = cells[2] if len(cells) > 2 else cells[1]
        paragraphs = name_cell.find_all("p")
        
        full_name = ""
        symbol = ""
        if len(paragraphs) >= 2:
            full_name = paragraphs[0].text.strip()
            symbol = paragraphs[1].text.strip()
        elif len(paragraphs) == 1:
            symbol = paragraphs[0].text.strip()
        
        # Prix
        price = ""
        if len(cells) > 3:
            price_text = cells[3].get_text(strip=True)
            if price_text and price_text.startswith('$'):
                price = price_text
        
        # Variation 24h
        change_24h = ""
        if len(cells) > 4:
            change_text = cells[4].get_text(strip=True)
            if '%' in change_text:
                change_24h = change_text
        
        # Market Cap
        market_cap = ""
        if len(cells) > 6:
            market_cap = cells[6].get_text(strip=True)
        
        # Volume 24h
        volume_24h = ""
        if len(cells) > 7:
            volume_24h = cells[7].get_text(strip=True)
        
        return {
            'rank': rank,
            'full_name': full_name,
            'symbol': symbol,
            'price': price,
            'change_24h': change_24h,
            'market_cap': market_cap,
            'volume_24h': volume_24h
        }
    except Exception:
        return None


def display_crypto(index, crypto_data):
    """Affiche les données d'une crypto de manière formatée."""
    if not crypto_data:
        return
    
    full_name = crypto_data['full_name']
    symbol = crypto_data['symbol']
    price = crypto_data['price']
    change_24h = crypto_data['change_24h']
    market_cap = crypto_data['market_cap']
    
    if full_name and symbol:
        print(f"\n[{index}] {full_name} ({symbol})")
        if price:
            print(f"    💰 Prix: {price}")
        if change_24h:
            indicator = "📉" if change_24h.startswith('-') else "📈"
            print(f"    {indicator} Variation 24h: {change_24h}")
        if market_cap and market_cap.startswith('$'):
            print(f"    💎 Market Cap: {market_cap}")
    elif symbol:
        print(f"\n[{index}] {symbol}")
        if price:
            print(f"    💰 Prix: {price}")


def save_to_csv(crypto_list, filename=None):
    """Sauvegarde les données dans un fichier CSV."""
    if not crypto_list:
        return
    
    if filename is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"coinmarketcap_{timestamp}.csv"
    
    try:
        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = ['rank', 'full_name', 'symbol', 'price', 'change_24h', 'market_cap', 'volume_24h']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            
            writer.writeheader()
            for crypto in crypto_list:
                writer.writerow(crypto)
        
        print(f"✓ Données sauvegardées dans {filename}")
        return filename
    except Exception as e:
        print(f"⚠️  Erreur lors de la sauvegarde CSV: {e}")
        return None


def save_to_json(crypto_list, filename=None):
    """Sauvegarde les données dans un fichier JSON."""
    if not crypto_list:
        return
    
    if filename is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"coinmarketcap_{timestamp}.json"
    
    try:
        data = {
            'timestamp': datetime.now().isoformat(),
            'total_cryptos': len(crypto_list),
            'source': URL,
            'cryptos': crypto_list
        }
        
        with open(filename, 'w', encoding='utf-8') as jsonfile:
            json.dump(data, jsonfile, indent=2, ensure_ascii=False)
        
        print(f"✓ Données sauvegardées dans {filename}")
        return filename
    except Exception as e:
        print(f"⚠️  Erreur lors de la sauvegarde JSON: {e}")
        return None


def main():
    """Fonction principale."""
    # Configuration du driver
    chrome_options = configure_chrome_options(headless=HEADLESS_MODE)
    driver = initialize_driver(chrome_options)
    
    # Chargement de la page
    load_page(driver, URL, WAIT_TIMEOUT, EXTRA_WAIT)
    
    # Parsing du HTML
    html = driver.page_source
    rows = parse_table(html)
    
    if not rows:
        driver.quit()
        sys.exit(1)
    
    # Extraction et affichage des cryptos
    print(f"\n{'─' * 80}")
    crypto_list = []
    
    for i, row in enumerate(rows[:12], start=1):
        crypto_data = extract_crypto_data(row, i)
        if crypto_data:
            crypto_list.append(crypto_data)
            display_crypto(i, crypto_data)
        else:
            # Tentative de récupération en cas d'erreur
            try:
                text = row.get_text(strip=True)
                if text:
                    print(f"\n[{i}] ⚠️  Erreur d'extraction: {text[:50]}...")
            except:
                continue
    
    print(f"\n{'─' * 80}")
    print(f"✓ Scraping terminé avec succès ! ({len(crypto_list)} cryptos extraites)")
    
    # Export des données
    if EXPORT_CSV and crypto_list:
        print(f"\n📊 Export CSV...")
        save_to_csv(crypto_list)
    
    if EXPORT_JSON and crypto_list:
        print(f"\n📄 Export JSON...")
        save_to_json(crypto_list)
    
    # Fermeture du driver
    driver.quit()


if __name__ == "__main__":
    main()