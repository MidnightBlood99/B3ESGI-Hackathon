import os
import sys
import logging
from datetime import datetime
from dotenv import load_dotenv

from gestion import charger_etudiants, obtenir_villes_uniques, traiter_ville
from meteo import MeteoService, sauvegarder_decisions, generer_rapport_textuel


def configurer_logging():
    # Configure le système de logging
    if not os.path.exists('logs'):
        os.makedirs('logs')
    
    timestamp = datetime.now().strftime("%Y%m%d")
    log_filename = f"logs/campus_eductive_{timestamp}.log"
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_filename, encoding='utf-8'),
            logging.StreamHandler(sys.stdout)
        ]
    )
    
    return log_filename


def charger_configuration():
    # Charge la configuration depuis le fichier .env
    load_dotenv()
    
    api_key = os.getenv('API_KEY')
    csv_path = os.getenv('CSV_PATH', 'Fichier étudiants.csv')
    
    if not api_key:
        print("❌ ERREUR : Clé API météo non configurée !")
        print("   Veuillez modifier le fichier .env avec votre clé WeatherAPI")
        print("   Obtenez votre clé gratuite sur : https://www.weatherapi.com/signup.aspx")
        return None, csv_path
    
    return api_key, csv_path


def partie1_gestion_utilisateurs(csv_path: str):
    # Partie 1 : Gestion des utilisateurs
    print("\n" + "="*60)
    print("🎓 PARTIE 1 : GESTION DES UTILISATEURS")
    print("="*60)
    
    try:
        etudiants = charger_etudiants(csv_path)
        villes_disponibles = obtenir_villes_uniques(etudiants)
        
        print(f"\nVilles disponibles : {', '.join(villes_disponibles)}")
        
        while True:
            ville_choisie = input("\n🏙️  Entrez le nom d'une ville : ").strip()
            
            if not ville_choisie:
                print("❌ Veuillez entrer un nom de ville.")
                continue
                
            ville_trouvee = None
            for ville in villes_disponibles:
                if ville.lower() == ville_choisie.lower():
                    ville_trouvee = ville
                    break
            
            if ville_trouvee:
                ville_choisie = ville_trouvee
                break
            else:
                print(f"❌ Ville '{ville_choisie}' non trouvée.")
                print(f"   Villes disponibles : {', '.join(villes_disponibles)}")
                continue
        
        chemin_fichier = traiter_ville(csv_path, ville_choisie)
        
        if chemin_fichier:
            print(f"\n✅ Partie 1 terminée avec succès !")
            return True
        else:
            print(f"\n❌ Erreur lors du traitement de la ville {ville_choisie}")
            return False
            
    except Exception as e:
        logging.error(f"Erreur dans la partie 1 : {str(e)}")
        print(f"❌ Erreur : {str(e)}")
        return False


def partie2_organisation_cours_meteo(csv_path: str, api_key: str):
    # Partie 2 : Organisation des cours selon la météo
    print("\n" + "="*60)
    print("🌤️  PARTIE 2 : ORGANISATION DES COURS SELON LA MÉTÉO")
    print("="*60)
    
    try:
        etudiants = charger_etudiants(csv_path)
        villes = obtenir_villes_uniques(etudiants)
        
        print(f"\n📍 Traitement de {len(villes)} villes : {', '.join(villes)}")
        
        meteo_service = MeteoService(api_key)
        print("🌐 Service météo configuré avec l'API WeatherAPI.com")
        
        decisions_globales = []
        
        for ville in villes:
            print(f"\n🔄 Traitement de {ville}...")
            
            from gestion import filtrer_par_ville
            etudiants_ville = filtrer_par_ville(etudiants, ville)
            decision_ville = meteo_service.traiter_ville_meteo(ville, etudiants_ville)
            decisions_globales.append(decision_ville)
        
        chemin_decisions = sauvegarder_decisions(decisions_globales)
        chemin_rapport = generer_rapport_textuel(decisions_globales)
        
        print(f"\n✅ Partie 2 terminée avec succès !")
        print(f"📄 Rapport textuel généré : {chemin_rapport}")
        return decisions_globales, chemin_decisions
        
    except Exception as e:
        logging.error(f"Erreur dans la partie 2 : {str(e)}")
        print(f"❌ Erreur : {str(e)}")
        return [], ""


def main():
    # Fonction principale
    log_file = configurer_logging()
    
    print("🎓 " + "="*58)
    print("🎓 CAMPUS EDUCTIVE - SOLUTION DEVOPS DE GESTION DES COURS")
    print("🎓 " + "="*58)
    
    logging.info("Démarrage de l'application Campus Eductive")
    
    # Charger la configuration
    api_key, csv_path = charger_configuration()
    
    if not api_key:
        return 1
    
    # Vérifier l'existence du fichier CSV
    if not os.path.exists(csv_path):
        print(f"❌ Fichier CSV introuvable : {csv_path}")
        logging.error(f"Fichier CSV introuvable : {csv_path}")
        return 1
    
    print(f"📁 Fichier d'étudiants : {csv_path}")
    print(f"📋 Logs sauvegardés dans : {log_file}")
    
    try:
        # Partie 1 : Gestion des utilisateurs
        if not partie1_gestion_utilisateurs(csv_path):
            return 1
        
        # Demander si on continue avec la partie 2
        if input("\n🚀 Voulez-vous lancer la partie 2 (organisation automatique) ? (o/N) : ").lower().startswith('o'):
            decisions_globales, chemin_decisions = partie2_organisation_cours_meteo(csv_path, api_key)
        
        print("\n🎉 Application terminée avec succès !")
        logging.info("Application terminée avec succès")
        return 0
        
    except KeyboardInterrupt:
        print("\n\n👋 Application interrompue par l'utilisateur")
        logging.info("Application interrompue par l'utilisateur")
        return 0
    except Exception as e:
        print(f"\n❌ Erreur fatale : {str(e)}")
        logging.error(f"Erreur fatale : {str(e)}", exc_info=True)
        return 1


if __name__ == "__main__":
    sys.exit(main())
