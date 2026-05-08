#!/usr/bin/env python3
"""
Script de déploiement automatique pour Heroku - WhatsApp Business API
Compatible: Linux, Mac, Android (Termux), Windows
"""

import os
import sys
import subprocess
import json
from datetime import datetime
import secrets
import string

# Couleurs ANSI
class Colors:
    BLUE = '\033[94m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    BOLD = '\033[1m'
    END = '\033[0m'

def print_header():
    print(f"{Colors.BLUE}{Colors.BOLD}")
    print("═" * 60)
    print("  🚀 WhatsApp Business API - Déploiement Automatique 🚀")
    print("═" * 60)
    print(f"{Colors.END}")

def print_step(step_num, title):
    print(f"\n{Colors.BLUE}Étape {step_num}: {title}{Colors.END}")
    print("─" * 60)

def print_success(message):
    print(f"{Colors.GREEN}✅ {message}{Colors.END}")

def print_error(message):
    print(f"{Colors.RED}❌ {message}{Colors.END}")
    sys.exit(1)

def print_warning(message):
    print(f"{Colors.YELLOW}⚠️  {message}{Colors.END}")

def run_command(command, error_message="Erreur lors de l'exécution de la commande"):
    """
    Exécuter une commande shell
    """
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        return result.stdout.strip()
    except subprocess.CalledProcessError as e:
        print_error(f"{error_message}\nDétails: {e.stderr}")
        return None

def check_requirements():
    """
    Vérifier les prérequis (git, heroku)
    """
    print_step(0, "Vérification des prérequis")
    
    # Vérifier git
    if not run_command("git --version", ""):
        print_error("Git n'est pas installé")
    print_success("Git est installé")
    
    # Vérifier heroku
    if not run_command("heroku --version", ""):
        print_warning("Heroku CLI n'est pas installé")
        print("Installation de Heroku CLI...")
        run_command(
            "curl https://cli-assets.heroku.com/install.sh | sh",
            "Erreur lors de l'installation de Heroku CLI"
        )
    print_success("Heroku CLI est installé")

def heroku_login():
    """
    Se connecter à Heroku
    """
    print_step(1, "Connexion à Heroku")
    print("Veuillez vous connecter à Heroku...")
    
    result = run_command("heroku login", "Erreur de connexion à Heroku")
    print_success("Connecté à Heroku")

def get_app_name():
    """
    Demander le nom de l'application
    """
    while True:
        app_name = input(f"\n{Colors.YELLOW}📝 Nom de l'application Heroku (ex: whatsapp-api-123): {Colors.END}").strip()
        if app_name:
            return app_name
        app_name = f"whatsapp-api-{int(datetime.now().timestamp())}"
        print(f"Utilisation du nom par défaut: {app_name}")
        return app_name

def create_heroku_app(app_name):
    """
    Créer l'application sur Heroku
    """
    print_step(2, "Création de l'application Heroku")
    print(f"Création de l'app: {app_name}...")
    
    run_command(f"heroku create {app_name}", "Erreur lors de la création de l'application")
    print_success(f"Application créée: {app_name}")

def get_credentials():
    """
    Demander les credentials WhatsApp
    """
    print_step(3, "Configuration des credentials")
    print(f"{Colors.YELLOW}")
    
    credentials = {
        'account_id': input("🔑 Business Account ID: ").strip(),
        'access_token': input("🔑 Access Token: ").strip(),
        'phone_id': input("📱 Phone Number ID: ").strip(),
        'webhook_token': input("🔐 Webhook Verify Token: ").strip(),
    }
    
    print(f"{Colors.END}")
    
    # Validation basique
    if not all(credentials.values()):
        print_error("Tous les champs sont obligatoires")
    
    return credentials

def configure_heroku(app_name, credentials):
    """
    Configurer les variables d'environnement sur Heroku
    """
    print_step(4, "Configuration des variables d'environnement")
    
    # Générer une clé secrète
    secret_key = ''.join(secrets.choice(string.ascii_letters + string.digits) for _ in range(32))
    
    config = {
        'WHATSAPP_BUSINESS_ACCOUNT_ID': credentials['account_id'],
        'WHATSAPP_ACCESS_TOKEN': credentials['access_token'],
        'WHATSAPP_PHONE_NUMBER_ID': credentials['phone_id'],
        'WEBHOOK_VERIFY_TOKEN': credentials['webhook_token'],
        'SECRET_KEY': secret_key,
    }
    
    print("Configuration en cours...")
    config_string = ' '.join([f'{k}="{v}"' for k, v in config.items()])
    run_command(
        f"heroku config:set {config_string} --app {app_name}",
        "Erreur lors de la configuration"
    )
    print_success("Variables d'environnement configurées")

def setup_git_repo():
    """
    Configurer le dépôt Git
    """
    print_step(5, "Préparation du dépôt Git")
    
    if not os.path.isdir(".git"):
        print("Initialisation du dépôt Git...")
        run_command("git init", "Erreur lors de l'initialisation de git")
        run_command(
            "git remote add origin https://github.com/zonevirtuel964-eng/DarkFly-Tool.git",
            "Erreur lors de l'ajout du remote"
        )
    
    print("Récupération de la branche whatsapp-integration...")
    run_command(
        "git fetch origin whatsapp-integration",
        "Erreur lors du fetch"
    )
    run_command(
        "git checkout whatsapp-integration",
        "Erreur lors du checkout"
    )
    print_success("Dépôt Git prêt")

def deploy_to_heroku(app_name):
    """
    Déployer sur Heroku
    """
    print_step(6, "Déploiement sur Heroku")
    
    # Ajouter le remote heroku s'il n'existe pas
    remotes = run_command("git remote -v", "")
    if "heroku" not in remotes:
        run_command(
            f"heroku git:remote -a {app_name}",
            "Erreur lors de l'ajout du remote heroku"
        )
    
    print("Déploiement en cours (cela peut prendre 2-3 minutes)...")
    run_command(
        "git push heroku whatsapp-integration:main",
        "Erreur lors du déploiement"
    )
    print_success("Déploiement réussi!")

def print_summary(app_name):
    """
    Afficher le résumé du déploiement
    """
    print(f"\n{Colors.GREEN}{Colors.BOLD}")
    print("═" * 60)
    print("  🎉 DÉPLOIEMENT RÉUSSI! 🎉")
    print("═" * 60)
    print(f"{Colors.END}")
    
    url = f"https://{app_name}.herokuapp.com"
    
    print(f"\n{Colors.BLUE}Application Heroku:{Colors.END}")
    print(f"  {Colors.GREEN}Nom:{Colors.END} {app_name}")
    print(f"  {Colors.GREEN}URL:{Colors.END} {url}")
    
    print(f"\n{Colors.BLUE}Identifiants de connexion:{Colors.END}")
    print(f"  {Colors.GREEN}Utilisateur:{Colors.END} admin")
    print(f"  {Colors.GREEN}Mot de passe:{Colors.END} admin123")
    
    print(f"\n{Colors.YELLOW}⚠️  IMPORTANT: Changez le mot de passe après la première connexion!{Colors.END}")
    
    print(f"\n{Colors.BLUE}Commandes utiles:{Colors.END}")
    print(f"  heroku logs --tail --app {app_name}")
    print(f"  heroku open --app {app_name}")
    print(f"\n{Colors.BLUE}Accédez à votre application:{Colors.END}")
    print(f"  {Colors.BOLD}{url}{Colors.END}")
    print()

def main():
    """
    Fonction principale
    """
    try:
        print_header()
        
        check_requirements()
        heroku_login()
        
        app_name = get_app_name()
        create_heroku_app(app_name)
        
        credentials = get_credentials()
        configure_heroku(app_name, credentials)
        
        setup_git_repo()
        deploy_to_heroku(app_name)
        
        print_summary(app_name)
        
        # Demander d'ouvrir l'application
        response = input(f"\n{Colors.YELLOW}Voulez-vous ouvrir l'application maintenant? (y/n): {Colors.END}").strip().lower()
        if response in ['y', 'yes', 'oui']:
            run_command(f"heroku open --app {app_name}", "")
    
    except KeyboardInterrupt:
        print(f"\n{Colors.YELLOW}Déploiement annulé par l'utilisateur{Colors.END}")
        sys.exit(0)
    except Exception as e:
        print_error(f"Une erreur inattendue s'est produite: {str(e)}")

if __name__ == "__main__":
    main()
