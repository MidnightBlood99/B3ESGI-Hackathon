import csv
import json
import os
import logging
from typing import List, Dict, Any


def charger_etudiants(csv_path: str) -> List[Dict[str, Any]]:
    # Charge la liste des étudiants depuis le fichier CSV
    etudiants = []
    try:
        with open(csv_path, 'r', encoding='utf-8') as fichier:
            lecteur = csv.DictReader(fichier)
            for ligne in lecteur:
                ligne['age'] = int(ligne['age'])  # Conversion en entier
                etudiants.append(ligne)
        
        logging.info(f"Chargement réussi de {len(etudiants)} étudiants depuis {csv_path}")
        return etudiants
        
    except FileNotFoundError:
        logging.error(f"Fichier CSV non trouvé : {csv_path}")
        raise
    except Exception as e:
        logging.error(f"Erreur lors du chargement du CSV : {str(e)}")
        raise


def filtrer_par_ville(etudiants: List[Dict[str, Any]], ville: str) -> List[Dict[str, Any]]:
    # Filtre les étudiants par ville
    etudiants_ville = [etudiant for etudiant in etudiants if etudiant['ville'].lower() == ville.lower()]
    logging.info(f"Filtrage par ville '{ville}': {len(etudiants_ville)} étudiants trouvés")
    return etudiants_ville


def trier_par_age(etudiants: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    # Trie les étudiants par âge croissant
    etudiants_tries = sorted(etudiants, key=lambda x: x['age'])
    logging.info(f"Tri par âge effectué pour {len(etudiants_tries)} étudiants")
    return etudiants_tries


def sauvegarder_json(etudiants: List[Dict[str, Any]], ville: str, dossier_export: str = "exports") -> str:
    # Sauvegarde les étudiants dans un fichier JSON
    if not os.path.exists(dossier_export):
        os.makedirs(dossier_export)
    
    nom_fichier = f"{ville.lower().replace(' ', '_')}.json"
    chemin_fichier = os.path.join(dossier_export, nom_fichier)
    
    try:
        with open(chemin_fichier, 'w', encoding='utf-8') as fichier:
            json.dump(etudiants, fichier, ensure_ascii=False, indent=2)
        
        logging.info(f"Sauvegarde réussie : {chemin_fichier} ({len(etudiants)} étudiants)")
        return chemin_fichier
        
    except Exception as e:
        logging.error(f"Erreur lors de la sauvegarde : {str(e)}")
        raise


def obtenir_villes_uniques(etudiants: List[Dict[str, Any]]) -> List[str]:
    # Obtient la liste des villes uniques
    villes = list(set([etudiant['ville'] for etudiant in etudiants]))
    logging.info(f"Villes uniques trouvées : {', '.join(villes)}")
    return sorted(villes)


def traiter_ville(csv_path: str, ville: str) -> str:
    # Traite une ville complète : charge, filtre, trie et sauvegarde
    logging.info(f"Début du traitement pour la ville : {ville}")
    
    # Charger tous les étudiants
    etudiants = charger_etudiants(csv_path)
    
    # Filtrer par ville
    etudiants_ville = filtrer_par_ville(etudiants, ville)
    
    if not etudiants_ville:
        message = f"Aucun étudiant trouvé pour la ville '{ville}'"
        logging.warning(message)
        print(message)
        return ""
    
    # Trier par âge
    etudiants_tries = trier_par_age(etudiants_ville)
    
    # Sauvegarder
    chemin_fichier = sauvegarder_json(etudiants_tries, ville)
    
    print(f"✅ Traitement terminé pour {ville} : {len(etudiants_tries)} étudiants sauvegardés dans {chemin_fichier}")
    
    return chemin_fichier
