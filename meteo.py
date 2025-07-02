import requests
import logging
import json
import os
from datetime import datetime
from typing import Dict, List, Any, Tuple


class MeteoService:
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "http://api.weatherapi.com/v1/current.json"
        self.codes_presentiel = [1000, 1003, 1006, 1009]
        self.codes_visio = [1030, 1063, 1180, 1183, 1186, 1189, 1192, 1195, 1198, 1201, 1240, 1243, 1246, 1066, 1114, 1210, 1213, 1216, 1219, 1222, 1225, 1237, 1249, 1252, 1255, 1258, 1261, 1264, 1087, 1273, 1276, 1279, 1282, 1150, 1153, 1168, 1171]
    
    def obtenir_meteo(self, ville: str) -> Dict[str, Any]:
        # Récupère la météo via WeatherAPI
        try:
            params = {
                'key': self.api_key,
                'q': f"{ville},France",
                'lang': 'fr'
            }
            
            response = requests.get(self.base_url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                meteo_info = {
                    'ville': ville,
                    'condition_code': data['current']['condition']['code'],
                    'condition_text': data['current']['condition']['text'],
                    'description': data['current']['condition']['text'].lower(),
                    'temperature': round(data['current']['temp_c']),
                    'timestamp': datetime.now().isoformat()
                }
                
                logging.info(f"Météo obtenue pour {ville}: {meteo_info['condition_text']} ({meteo_info['condition_code']})")
                return meteo_info
                
            elif response.status_code == 401:
                logging.error("Clé API invalide pour WeatherAPI")
                raise Exception("Clé API invalide. Vérifiez votre configuration dans le fichier .env")
            elif response.status_code == 400:
                error_data = response.json()
                if error_data.get('error', {}).get('code') == 1006:
                    logging.error(f"Ville non trouvée : {ville}")
                    raise Exception(f"Ville '{ville}' non trouvée par l'API météo")
                else:
                    logging.error(f"Erreur API météo pour {ville}: {error_data}")
                    raise Exception(f"Erreur API météo pour {ville}: {error_data.get('error', {}).get('message', 'Erreur inconnue')}")
            else:
                logging.error(f"Erreur API météo pour {ville}: {response.status_code}")
                raise Exception(f"Erreur API météo pour {ville} (code {response.status_code})")
                
        except requests.exceptions.Timeout:
            logging.error(f"Timeout lors de l'appel API pour {ville}")
            raise Exception(f"Timeout de l'API météo pour {ville}")
        except requests.exceptions.RequestException as e:
            logging.error(f"Erreur réseau pour {ville}: {str(e)}")
            raise Exception(f"Erreur réseau pour {ville}: {str(e)}")
        except Exception as e:
            if "Clé API invalide" in str(e) or "Ville" in str(e) or "Timeout" in str(e) or "Erreur" in str(e):
                raise  # Re-lever les exceptions que nous avons déjà formatées
            logging.error(f"Erreur inattendue pour {ville}: {str(e)}")
            raise Exception(f"Erreur inattendue pour {ville}: {str(e)}")
    
    def decider_mode_cours(self, condition_code: int) -> Tuple[str, str]:
        # Décide présentiel ou visio selon le code météo
        if condition_code in self.codes_presentiel:
            return "présentiel", "🏢"
        elif condition_code in self.codes_visio:
            return "visioconférence", "💻"
        else:
            # Par défaut visio pour conditions inconnues
            logging.warning(f"Code météo inconnu : {condition_code}. Choix par défaut : visioconférence")
            return "visioconférence", "💻"
    
    def traiter_ville_meteo(self, ville: str, etudiants: List[Dict[str, Any]]) -> Dict[str, Any]:
        # Traite la météo et génère les décisions pour une ville
        meteo_info = self.obtenir_meteo(ville)
        mode_cours, emoji = self.decider_mode_cours(meteo_info['condition_code'])
        
        # Préparation des données pour chaque étudiant
        decisions_etudiants = []
        for etudiant in etudiants:
            decision = {
                'nom': etudiant['nom'],
                'email': etudiant['email'],
                'age': etudiant['age'],
                'ville': ville,
                'mode_cours': mode_cours,
                'meteo': meteo_info
            }
            decisions_etudiants.append(decision)
            
            # Affichage du message
            print(f"{emoji} Cours en {mode_cours} pour {etudiant['nom']} ({ville}) – Météo : {meteo_info['description']}")
        
        resultat_ville = {
            'ville': ville,
            'meteo': meteo_info,
            'mode_cours': mode_cours,
            'nombre_etudiants': len(etudiants),
            'etudiants': decisions_etudiants,
            'timestamp': datetime.now().isoformat()
        }
        
        logging.info(f"Traitement météo terminé pour {ville}: {mode_cours} ({len(etudiants)} étudiants)")
        
        return resultat_ville


def sauvegarder_decisions(decisions: List[Dict[str, Any]], dossier_export: str = "logs") -> str:
    # Sauvegarde les décisions dans un fichier JSON
    # Créer le dossier logs s'il n'existe pas
    if not os.path.exists(dossier_export):
        os.makedirs(dossier_export)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    nom_fichier = f"decisions_{timestamp}.json"
    chemin_fichier = os.path.join(dossier_export, nom_fichier)
    
    # Calcul des statistiques
    total_etudiants = sum(decision['nombre_etudiants'] for decision in decisions)
    etudiants_presentiel = sum(
        decision['nombre_etudiants'] 
        for decision in decisions 
        if decision['mode_cours'] == 'présentiel'
    )
    etudiants_visio = total_etudiants - etudiants_presentiel
    
    donnees_finales = {
        'timestamp': datetime.now().isoformat(),
        'date_generation': datetime.now().strftime("%d/%m/%Y à %H:%M"),
        'statistiques': {
            'total_villes': len(decisions),
            'total_etudiants': total_etudiants,
            'etudiants_presentiel': etudiants_presentiel,
            'etudiants_visio': etudiants_visio
        },
        'decisions_par_ville': decisions
    }
    
    try:
        with open(chemin_fichier, 'w', encoding='utf-8') as fichier:
            json.dump(donnees_finales, fichier, ensure_ascii=False, indent=2)
        
        logging.info(f"Décisions sauvegardées : {chemin_fichier}")
        
        # Affichage des statistiques
        print(f"\n📊 Statistiques globales :")
        print(f"   • {len(decisions)} villes traitées")
        print(f"   • {total_etudiants} étudiants au total")
        print(f"   • {etudiants_presentiel} en présentiel")
        print(f"   • {etudiants_visio} en visioconférence")
        print(f"   • Sauvegardé dans : {chemin_fichier}")
        
        return chemin_fichier
        
    except Exception as e:
        logging.error(f"Erreur lors de la sauvegarde des décisions : {str(e)}")
        raise


def generer_rapport_textuel(decisions: List[Dict[str, Any]], dossier_export: str = "reports") -> str:
    # Génère un rapport textuel des statistiques
    # Créer le dossier reports s'il n'existe pas
    if not os.path.exists(dossier_export):
        os.makedirs(dossier_export)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    nom_fichier = f"report_{timestamp}.txt"
    chemin_fichier = os.path.join(dossier_export, nom_fichier)
    
    total_etudiants = sum(decision['nombre_etudiants'] for decision in decisions)
    etudiants_presentiel = sum(
        decision['nombre_etudiants'] 
        for decision in decisions 
        if decision['mode_cours'] == 'présentiel'
    )
    etudiants_visio = total_etudiants - etudiants_presentiel
    
    contenu_rapport = f"""RAPPORT DE DECISIONS DE COURS - CAMPUS EDUCTIVE
=================================================

Date de génération : {datetime.now().strftime("%d/%m/%Y à %H:%M:%S")}

STATISTIQUES GLOBALES
--------------------
Nombre de villes traitées : {len(decisions)}
Nombre d'étudiants en présentiel : {etudiants_presentiel}
Nombre d'étudiants en visioconférence : {etudiants_visio}
Total d'étudiants : {total_etudiants}

DÉTAIL PAR VILLE
---------------
"""
    
    for decision in decisions:
                contenu_rapport += f"""
{decision['ville'].upper()}
  - Météo : {decision['meteo']['description']} (code {decision['meteo']['condition_code']})
  - Mode de cours : {decision['mode_cours']}
  - Nombre d'étudiants : {decision['nombre_etudiants']}
  - Température : {decision['meteo']['temperature']}°C
"""
    
    try:
        with open(chemin_fichier, 'w', encoding='utf-8') as fichier:
            fichier.write(contenu_rapport)
        
        logging.info(f"Rapport textuel généré : {chemin_fichier}")
        return chemin_fichier
        
    except Exception as e:
        logging.error(f"Erreur lors de la génération du rapport : {str(e)}")
        raise
