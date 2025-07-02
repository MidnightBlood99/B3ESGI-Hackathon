# 🎓 Campus Eductive - Solution DevOps de Gestion des Cours

Solution automatisée pour la gestion des étudiants et l'organisation des cours selon les conditions météorologiques.

## 📋 Description du Projet

Cette application permet au Campus Eductive de :
- ✅ Gérer automatiquement ses listes d'étudiants  
- 📊 Générer des statistiques simples
- 🌤️ Décider automatiquement du mode de cours (présentiel/visioconférence) selon la météo
- 💾 Sauvegarder les données importantes

### 🎯 Règles de Décision Météo
- **Présentiel** : Temps clair (code 1000) ou partiellement nuageux (code 1003)
- **Visioconférence** : Pluie, neige, orage, bruine (codes météo WeatherAPI correspondants)

## 🛠️ Installation

### Prérequis
- Python 3.8+ installé
- Clé API WeatherAPI (gratuite sur https://www.weatherapi.com/signup.aspx)

### Configuration
1. **Installer les dépendances**
```bash
pip install -r requirements.txt
```

2. **Configurer la clé API**
   - Votre clé API est déjà configurée dans le fichier `.env`
   - Si besoin, modifiez le fichier `.env` :
   ```env
   API_KEY=votre_cle_weatherapi
   CSV_PATH=Fichier étudiants.csv
   ```

## 🚀 Utilisation

### Lancement Simple
```bash
python main.py
```

L'application vous guidera à travers :
1. **Partie 1** : Choix d'une ville et génération du fichier JSON trié
2. **Partie 2** : Traitement automatique de toutes les villes avec données météo

### Données Traitées
- **30 étudiants** dans **8 villes françaises**
- Villes : Bordeaux, Lille, Lyon, Marseille, Nantes, Nice, Paris, Toulouse

## 📊 Fichiers Générés

### Exports JSON par ville (`exports/`)
```json
[
  {
    "nom": "Vincent-Laurent Klein",
    "age": 18,
    "email": "ymary@vallet.fr",
    "ville": "Paris"
  }
]
```

### Décisions météo (`decisions_<timestamp>.json`)
Contient les décisions pour tous les étudiants avec données météo WeatherAPI

### Rapport textuel (`report_<timestamp>.txt`)
Statistiques complètes par ville avec température et mode de cours

## 🔧 Structure du Projet

```
📦 Campus-Eductive/
├── 🐍 main.py              # Application principale
├── 👥 gestion.py           # Module gestion étudiants  
├── 🌤️ meteo.py             # Module WeatherAPI
├── 📋 requirements.txt     # Dépendances
├── ⚙️ .env                 # Configuration API
├── 📊 Fichier étudiants.csv
├── 📁 exports/             # Fichiers JSON par ville
├── 📝 logs/                # Logs de l'application
└── 📖 README.md
```

## 🌤️ API Météo WeatherAPI

- **Service** : WeatherAPI.com (gratuit)
- **Calls gratuits** : 1 million par mois
- **Données** : Météo actuelle, prévisions, historique
- **Qualité** : Données fiables et précises

### Codes Météo Supportés
- **1000** : Ensoleillé/Dégagé → Présentiel
- **1003** : Partiellement nuageux → Présentiel  
- **1063, 1180-1201, 1240-1246** : Pluie → Visioconférence
- **1066, 1210-1225, 1255-1264** : Neige → Visioconférence
- **1087, 1273-1282** : Orage → Visioconférence

## 📝 Logs et Suivi

- **Logs automatiques** : `logs/campus_eductive_<date>.log`
- **Traçabilité complète** : Appels API, décisions, erreurs
- **Format structuré** : Horodatage, niveau, message

## ✅ Fonctionnalités Implémentées

🎯 **Partie 1 - Gestion des utilisateurs**
- ✅ Lecture CSV avec validation
- ✅ Filtrage et tri par ville/âge
- ✅ Export JSON automatique

🌤️ **Partie 2 - Décisions météo**
- ✅ Intégration WeatherAPI.com
- ✅ Traitement de toutes les villes
- ✅ Affichage temps réel des décisions
- ✅ Génération rapports complets

🏗️ **Architecture**
- ✅ Structure modulaire propre
- ✅ Gestion d'erreurs robuste
- ✅ Configuration externalisée
- ✅ Logging professionnel

---

*Développé pour le Campus Eductive - Hackathon DevOps 2025*  
*Powered by WeatherAPI.com*
