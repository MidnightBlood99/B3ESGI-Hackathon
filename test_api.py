import os
from dotenv import load_dotenv
from meteo import MeteoService

load_dotenv()
api_key = os.getenv('API_KEY')

if api_key:
    service = MeteoService(api_key)
    try:
        print("🧪 Test API sur Paris...")
        meteo = service.obtenir_meteo("Paris")
        print(f"✅ Météo: {meteo['condition_text']} ({meteo['temperature']}°C)")
        
        mode, emoji = service.decider_mode_cours(meteo['condition_code'])
        print(f"{emoji} Mode: {mode}")
    except Exception as e:
        print(f"❌ Erreur: {str(e)}")
else:
    print("❌ Pas de clé API")
