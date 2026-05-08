#!/bin/bash

# Couleurs pour l'affichage
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}"
echo "═══════════════════════════════════════════════════════════"
echo "  🚀 WhatsApp Business API - Déploiement Automatique 🚀"
echo "═══════════════════════════════════════════════════════════"
echo -e "${NC}"

# Vérifier si git est installé
if ! command -v git &> /dev/null; then
    echo -e "${RED}❌ Git n'est pas installé${NC}"
    echo "Installez Git d'abord"
    exit 1
fi

# Vérifier si Heroku CLI est installé
if ! command -v heroku &> /dev/null; then
    echo -e "${YELLOW}⚠️  Heroku CLI n'est pas installé${NC}"
    echo "Téléchargement et installation de Heroku CLI..."
    curl https://cli-assets.heroku.com/install.sh | sh
fi

echo -e "${BLUE}"
echo "Étape 1: Connexion à Heroku..."
echo -e "${NC}"
heroku login

if [ $? -ne 0 ]; then
    echo -e "${RED}❌ Erreur de connexion à Heroku${NC}"
    exit 1
fi

echo -e "${YELLOW}"
read -p "📝 Entrez le nom de votre application Heroku (ex: whatsapp-api-123): " APP_NAME
echo -e "${NC}"

if [ -z "$APP_NAME" ]; then
    APP_NAME="whatsapp-api-$(date +%s)"
    echo "Nom par défaut: $APP_NAME"
fi

echo -e "${BLUE}"
echo "Étape 2: Création de l'application Heroku..."
echo -e "${NC}"
heroku create $APP_NAME

if [ $? -ne 0 ]; then
    echo -e "${RED}❌ Erreur lors de la création de l'app${NC}"
    exit 1
fi

echo -e "${BLUE}"
echo "Étape 3: Configuration des variables d'environnement..."
echo -e "${NC}"

echo -e "${YELLOW}"
read -p "🔑 Business Account ID: " ACCOUNT_ID
read -p "🔑 Access Token: " ACCESS_TOKEN
read -p "📱 Phone Number ID: " PHONE_ID
read -p "🔐 Webhook Verify Token: " WEBHOOK_TOKEN
echo -e "${NC}"

echo -e "${BLUE}Configuration en cours...${NC}"

heroku config:set \
  WHATSAPP_BUSINESS_ACCOUNT_ID="$ACCOUNT_ID" \
  WHATSAPP_ACCESS_TOKEN="$ACCESS_TOKEN" \
  WHATSAPP_PHONE_NUMBER_ID="$PHONE_ID" \
  WEBHOOK_VERIFY_TOKEN="$WEBHOOK_TOKEN" \
  SECRET_KEY="$(openssl rand -hex 32)" \
  --app $APP_NAME

if [ $? -ne 0 ]; then
    echo -e "${RED}❌ Erreur lors de la configuration${NC}"
    exit 1
fi

echo -e "${BLUE}"
echo "Étape 4: Préparation du déploiement..."
echo -e "${NC}"

# Vérifier si nous sommes dans un dépôt git
if [ ! -d ".git" ]; then
    echo "Initialisation du dépôt Git..."
    git init
    git remote add origin https://github.com/zonevirtuel964-eng/DarkFly-Tool.git
    git fetch origin whatsapp-integration
    git checkout whatsapp-integration
fi

echo -e "${BLUE}"
echo "Étape 5: Déploiement sur Heroku..."
echo -e "${NC}"

git remote -v | grep heroku > /dev/null
if [ $? -ne 0 ]; then
    heroku git:remote -a $APP_NAME
fi

git push heroku whatsapp-integration:main

if [ $? -ne 0 ]; then
    echo -e "${RED}❌ Erreur lors du déploiement${NC}"
    exit 1
fi

echo -e "${GREEN}"
echo "═══════════════════════════════════════════════════════════"
echo "  🎉 DÉPLOIEMENT RÉUSSI! 🎉"
echo "═══════════════════════════════════════════════════════════"
echo -e "${NC}"

echo -e "${BLUE}Application Heroku:${NC}"
echo -e "  ${GREEN}Nom:${NC} $APP_NAME"
echo -e "  ${GREEN}URL:${NC} https://$APP_NAME.herokuapp.com"
echo ""
echo -e "${BLUE}Identifiants de connexion:${NC}"
echo -e "  ${GREEN}Utilisateur:${NC} admin"
echo -e "  ${GREEN}Mot de passe:${NC} admin123"
echo ""
echo -e "${YELLOW}⚠️  IMPORTANT: Changez le mot de passe après la première connexion!${NC}"
echo ""
echo -e "${BLUE}Commandes utiles:${NC}"
echo "  heroku logs --tail --app $APP_NAME"
echo "  heroku open --app $APP_NAME"
echo ""

read -p "Voulez-vous ouvrir l'application maintenant? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    heroku open --app $APP_NAME
fi
