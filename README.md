# CoinMarketCap Scraper 📊

Un scraper Python simple et efficace pour extraire les données des cryptomonnaies depuis CoinMarketCap.

## 🚀 Fonctionnalités

- ✅ Scraping des 100 premières cryptomonnaies
- ✅ Extraction des données : nom, symbole, prix, variation 24h, market cap, volume
- ✅ Export automatique en CSV et JSON
- ✅ Affichage formaté dans le terminal
- ✅ Mode headless (sans interface) ou graphique
- ✅ Gestion des erreurs robuste

## 📋 Prérequis

- Python 3.7+
- Chrome ou Chromium installé

## 🔧 Installation

1. Cloner le repository :
```bash
git clone https://github.com/votre-username/coinscrap.git
cd coinscrap
```

2. Créer un environnement virtuel (recommandé) :
```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux/Mac
source .venv/bin/activate
```

3. Installer les dépendances :
```bash
pip install -r requirements.txt
```

## 💻 Utilisation

Lancer le scraper :
```bash
python main.py
```

Le script va :
1. Se connecter à CoinMarketCap
2. Extraire les données des cryptomonnaies
3. Afficher les résultats dans le terminal
4. Créer deux fichiers avec timestamp :
   - `coinmarketcap_YYYYMMDD_HHMMSS.csv`
   - `coinmarketcap_YYYYMMDD_HHMMSS.json`

## ⚙️ Configuration

Vous pouvez modifier les paramètres dans `main.py` :

```python
HEADLESS_MODE = True   # False pour voir le navigateur
WAIT_TIMEOUT = 30      # Temps d'attente maximum
EXTRA_WAIT = 5         # Attente pour le JavaScript
EXPORT_CSV = True      # Activer/désactiver l'export CSV
EXPORT_JSON = True     # Activer/désactiver l'export JSON
```

## 📊 Format des données

### CSV
```csv
rank,full_name,symbol,price,change_24h,market_cap,volume_24h
1,Bitcoin,BTC,$86976.37,0.50%,$1.73T,$68.7B
```

### JSON
```json
{
  "timestamp": "2025-11-25T17:25:26",
  "total_cryptos": 12,
  "source": "https://coinmarketcap.com/",
  "cryptos": [...]
}
```

## 🛠️ Technologies utilisées

- **Selenium** : Automatisation du navigateur
- **BeautifulSoup4** : Parsing HTML
- **webdriver-manager** : Gestion automatique du chromedriver

## 📝 Structure du projet

```
coinscrap/
├── main.py              # Script principal
├── requirements.txt     # Dépendances Python
├── .gitignore          # Fichiers ignorés par Git
└── README.md           # Documentation
```

## ⚠️ Avertissement

Ce projet est à usage éducatif. Assurez-vous de respecter les conditions d'utilisation de CoinMarketCap et de ne pas surcharger leurs serveurs avec trop de requêtes.

## 📄 Licence

MIT

## 👤 Auteur

Carnell Thon

## 🤝 Contribution

Les contributions sont les bienvenues ! N'hésitez pas à ouvrir une issue ou une pull request.
