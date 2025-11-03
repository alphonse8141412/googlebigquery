# -*- coding: utf-8 -*-
"""
Générateur d'avis (1000 lignes) : assure cohérence entre Emoji/Emoticon et Sentiment.
Correction de la cohérence grammaticale des avis générés dans la fonction expand_templates.
Les anomalies (not-a-date, valeurs None, doublons) sont conservées.
"""

import pandas as pd
import random
from datetime import datetime, timedelta
import numpy as np
import os
import re

random.seed(123)
np.random.seed(123)

N = 50
OUT_FILE = "avis_senegal.csv"

CITIES = ["Dakar","Thiès","Saint-Louis","Ziguinchor","Kaolack","Touba","Mbour","Rufisque",
          "Kolda","Tambacounda","Diourbel","Louga","Sédhiou","Matam","Kédougou","Fatick"]
SOURCES = ["Twitter","Western Union","MoneyGram","Ria","Orange Money","Wave"]

CITY_SENTIMENT_PROBS = {
    "Dakar": (0.60,0.25,0.15), "Thiès": (0.55,0.25,0.20), "Saint-Louis": (0.50,0.30,0.20),
    "Ziguinchor": (0.58,0.22,0.20), "Kaolack": (0.52,0.28,0.20), "Touba": (0.57,0.23,0.20),
    "Mbour": (0.54,0.26,0.20), "Rufisque": (0.50,0.30,0.20), "Kolda": (0.48,0.32,0.20),
    "Tambacounda": (0.45,0.35,0.20), "Diourbel": (0.53,0.27,0.20), "Louga": (0.49,0.31,0.20),
    "Sédhiou": (0.51,0.29,0.20), "Matam": (0.46,0.34,0.20), "Kédougou": (0.47,0.33,0.20),
    "Fatick": (0.50,0.30,0.20)
}

CORE_POS = [
    "Très satisfait du service {source}, opération rapide et sécurisée.",
    "Service {source} exceptionnel, je recommande vivement !",
    "Excellente expérience avec {source}, tout s'est parfaitement déroulé.",
    "Le personnel {source} a été d'une grande réactivité, merci !",
    "Transfert via {source} incroyablement fluide, aucun problème rencontré.",
    "Ravi des services de {source}, interface intuitive et efficace.",
    "Des frais très compétitifs chez {source}, j'en suis pleinement satisfait.",
    "Support client {source} disponible et à l'écoute, bravo !",
    "Transaction réalisée en moins de 2 minutes avec {source}, impressionnant.",
    "Sécurité optimale avec {source}, je me sens en confiance.",
    "Service {source} disponible 24h/24, ultra pratique.",
    "Aucun frais caché chez {source}, transparence appréciable.",
    "Processus simplissime avec {source}, idéal pour les débutants.",
    "Conversion de devises avantageuse chez {source}, très bon taux.",
    "Notification en temps réel de {source}, rassurant et professionnel.",
    "Interface {source} moderne et ergonomique, un plaisir à utiliser.",
    "Virement international accéléré avec {source}, délai tenu.",
    "Assistance {source} francophone, communication facile.",
    "Solution {source} fiable pour mes besoins professionnels.",
    "Expérience utilisateur impeccable avec {source}, chapeau !",
    "Réponse immédiate du service client {source}, problème résolu en 5min.",
    "Fonctionnalités avancées de {source} très utiles au quotidien.",
    "Service {source} dépasse mes attentes, continuez ainsi !",
    "Plateforme {source} sans bug, fonctionnement optimal.",
    "Transaction {source} sécurisée cryptographiquement, tranquillité d'esprit.",
    "Démarche écologique de {source}, engagement admirable.",
    "Processus de vérification {source} rapide et sans complication.",
    "Option de reprogrammation chez {source} très pratique.",
    "Remboursement express par {source} après une annulation.",
    "Application mobile {source} intuitive et réactive.",
    "Service {source} disponible même week-end, génial !",
    "Programme de fidélité {source} avantageux, belle surprise.",
    "Conversion automatique par {source} m'a fait gagner du temps.",
    "Alertes personnalisées de {source} très utiles.",
    "Intégration API {source} simple et documentée.",
    "Formulaires {source} pré-remplis intelligents, gain de temps.",
    "Historique des transactions {source} très détaillé.",
    "Service {source} respecte strictement les délais promis.",
    "Options de livraison multiples chez {source}, flexible.",
    "Assistance {source} proactive, ils ont devancé mes besoins.",
    "Transaction groupée possible avec {source}, pratique.",
    "Service {source} accessible même avec faible connexion.",
    "Messages de confirmation {source} clairs et précis.",
    "Processus de réclamation {source} simple et rapide.",
    "Service {source} recommandé par mon conseiller financier.",
    "Interface multilingue de {source} impeccable.",
    "Synchronisation bancaire {source} sans erreur.",
    "Service {source} a su gérer un montant important sans souci.",
    "Rapports mensuels {source} automatisés, parfait pour ma comptabilité.",
    "Expérience globale avec {source} tout simplement parfaite.",
    "L'application mobile {source} est d'une rapidité déconcertante.",
    "J'apprécie la conformité réglementaire de {source}, très professionnel.",
    "Le chat en direct de {source} est le meilleur que j'ai utilisé.",
    "La rapidité d'exécution de {source} me fait gagner un temps précieux.",
    "Service client {source} très aimable et courtois.",
    "Les options d'accessibilité de {source} sont excellentes.",
    "J'ai eu une excellente surprise avec les récompenses de fidélité {source}.",
    "Le système de double authentification de {source} est rassurant.",
    "Mes virements sont toujours instantanés avec {source}.",
    "{source} propose un excellent rapport qualité-prix.",
    "La procédure KYC (vérification) chez {source} est rapide et efficace.",
    "La fonction de suivi de transaction de {source} est très précise.",
    "J'ai été contacté pour un suivi proactif par {source}.",
    "Le design minimaliste de la plateforme {source} est très réussi.",
    "Je fais confiance à {source} pour toutes mes opérations sensibles.",
    "{source} a des frais fixes et justifiés, c'est très clair.",
    "Le service de rappel de {source} fonctionne parfaitement.",
    "L'outil de budget intégré de {source} est vraiment utile.",
    "J'ai pu personnaliser toutes mes alertes sur l'app {source}.",
    "La qualité de service de {source} justifie le tarif.",
    "{source} offre la meilleure expérience de remboursement du marché.",
    "La communauté d'aide de {source} est très active.",
    "C'est le seul service que j'utilise pour l'étranger, merci {source}.",
    "Le processus de création de compte chez {source} est sans friction.",
    "{source} est toujours à jour avec les dernières technologies.",
    "Les tutoriels vidéos de {source} sont très clairs.",
    "Ma transaction a été finalisée en moins de 60 secondes avec {source}.",
    "Le service après-vente de {source} est irréprochable.",
    "J'ai pu contacter le support {source} à minuit, très impressionnant.",
    "La fonction de paiement récurrent de {source} est très stable.",
    "{source} propose des cartes virtuelles sécurisées très pratiques.",
    "L'empreinte carbone de {source} est compensée, c'est génial.",
    "Le choix des partenaires de retrait de {source} est varié et pertinent.",
    "J'adore la possibilité de bloquer ma carte instantanément avec {source}.",
    "Les mises à jour de {source} apportent toujours des améliorations utiles.",
    "Le service d'assistance par téléphone de {source} est excellent.",
    "J'ai reçu mon code de confirmation de {source} immédiatement par SMS.",
    "La vérification biométrique de {source} est rapide et fiable.",
    "{source} propose des options d'épargne très avantageuses.",
    "L'intégration de {source} avec ma messagerie est parfaite.",
    "Les promotions et offres spéciales de {source} sont fréquentes.",
    "{source} est la solution la plus simple pour envoyer de l'argent à ma famille.",
    "Le système de cryptage de {source} me donne entière confiance.",
    "J'ai testé plusieurs concurrents, {source} est le meilleur.",
    "Le personnel {source} a été très patient face à mes questions.",
    "L'application {source} fonctionne très bien sur mon ancien téléphone.",
    "La politique de retour et d'annulation de {source} est très flexible.",
    "{source} est très transparent sur les taux de change appliqués.",
    "Je n'ai jamais eu de problème de connexion avec {source}.",
    "L'expérience de paiement en ligne avec {source} est un jeu d'enfant."
]

CORE_NEG = [
    "Service {source} lent et peu fiable, attente interminable.",
    "Mauvaise expérience avec {source} : transaction bloquée sans explication.",
    "Service client {source} injoignable, très déçu.",
    "Frais cachés chez {source}, pratiques trompeuses.",
    "Erreur système chez {source} a causé une double facturation.",
    "Interface {source} confuse et buggée, difficile à utiliser.",
    "Délais de virement non respectés par {source}, inacceptable.",
    "Vérification d'identité chez {source} excessive et répétitive.",
    "Limites de transaction {source} trop basses sans justification.",
    "Application {source} plante fréquemment, très frustrant.",
    "Support {source} répond par des emails automatiques inutiles.",
    "Taux de change {source} moins avantageux que annoncé.",
    "Transaction {source} annulée arbitrairement après 48h d'attente.",
    "Données personnelles compromises avec {source}, très inquiétant.",
    "Processus de récupération de compte chez {source} kafkaïen.",
    "Paiement refusé par {source} sans raison valable.",
    "Frais de retrait {source} exorbitants, scandaleux.",
    "Service {source} indisponible pendant 3 jours consécutifs.",
    "Débit immédiat mais crédit retardé par {source}, incohérent.",
    "Documentation {source} obsolète et contradictoire.",
    "Réclamation traitée avec mépris par le service {source}.",
    "Conversion devise forcée chez {source} avec des frais cachés.",
    "Notifications {source} ne fonctionnent pas, trompeur.",
    "Intégration {source} avec mon compte bancaire impossible.",
    "Historique de transactions {source} incomplet et erroné.",
    "Service {source} ne respecte pas sa propre politique de confidentialité.",
    "Assistance technique {source} incapable de résoudre mon problème.",
    "Conditions générales {source} modifiées sans préavis.",
    "Plateforme {source} vulnérable aux erreurs de traitement.",
    "Virement émis vers la mauvaise destinataire à cause de {source}.",
    "Temps d'attente au téléphone avec {source} dépasse 45 minutes.",
    "Réponses incohérentes selon les conseillers {source}.",
    "Service {source} demande des documents déjà fournis.",
    "Impossible de clôturer mon compte {source} facilement.",
    "Système de sécurité {source} trop contraignant et inefficace.",
    "Pertes financières directes à cause d'une panne de {source}.",
    "Aucun numéro d'urgence fonctionnel chez {source}.",
    "Courriers recommandés ignorés par le service réclamation {source}.",
    "Défauts de conception évidents dans l'interface {source}.",
    "Service {source} utilise des pratiques commerciales agressives.",
    "Pas de remboursement possible chez {source} en cas d'erreur.",
    "Synchronisation avec outils comptables inexistante chez {source}.",
    "Notifications de sécurité {source} arrivées après une fraude.",
    "Service {source} a gelé mes fonds sans justification.",
    "Procédure de vérification {source} demande des documents introuvables.",
    "Traducteur automatique de {source} fait des erreurs critiques.",
    "Partenaires de retrait {source} souvent hors service.",
    "Solution de contournement proposée par {source} inefficace.",
    "Expérience globale avec {source} cauchemardesque.",
    "Déconseille fortement {source} pour tout usage professionnel.",
    "L'application mobile {source} est bourrée de publicités intrusives.",
    "J'ai été victime d'un phishing suite à une fuite de données chez {source}.",
    "Le service client {source} ne parle qu'anglais, pas pratique.",
    "Mon compte a été piraté et {source} n'a rien fait pour m'aider.",
    "La page de connexion {source} est constamment en maintenance.",
    "J'ai perdu de l'argent à cause d'un taux de change fluctuant de {source}.",
    "Le processus d'appel {source} est une boucle sans fin.",
    "{source} a facturé des frais de pénalité non stipulés.",
    "L'option de retrait d'argent chez {source} était indisponible en ville.",
    "L'assistance par e-mail de {source} a mis 15 jours à répondre.",
    "Le site web {source} est inaccessible depuis mon navigateur.",
    "{source} n'a pas mis à jour mon solde correctement pendant 2 jours.",
    "Le personnel {source} en agence était impoli et incompétent.",
    "J'ai eu une double erreur de transaction avec {source}, très pénible.",
    "L'interface {source} change tout le temps, on s'y perd.",
    "{source} m'a demandé de renvoyer mes documents quatre fois.",
    "Ma carte a été bloquée sans aucune alerte préalable de {source}.",
    "Le code de vérification SMS de {source} arrive toujours trop tard.",
    "L'historique des transferts de {source} est illisible.",
    "Le support de {source} m'a raccroché au nez.",
    "J'ai trouvé des erreurs de calcul dans la conversion de {source}.",
    "{source} m'a envoyé des notifications pour d'autres utilisateurs.",
    "La fonction de chat de {source} est gérée par un robot inutile.",
    "J'ai dû payer des frais de compte inattendus chez {source}.",
    "Le bouton de confirmation de {source} ne fonctionnait pas sur mobile.",
    "{source} a refusé de me donner le nom de mon interlocuteur.",
    "Les délais d'attente {source} sont tout simplement inacceptables en 2025.",
    "Ma réclamation a été fermée sans résolution par {source}.",
    "Je n'arrive pas à télécharger mes relevés de compte chez {source}.",
    "Le service {source} est truffé de bugs, très peu fiable.",
    "J'ai dû recommencer ma transaction trois fois avec {source}.",
    "{source} ne propose aucun moyen de joindre un humain réel.",
    "Le processus de validation des virements est trop long chez {source}.",
    "Les informations sur les taxes chez {source} sont très confuses.",
    "J'ai reçu un avertissement de sécurité tardif de la part de {source}.",
    "{source} m'a facturé des frais de conversion pour un virement en euros.",
    "Le formulaire de contact {source} renvoie une erreur 404.",
    "Le service client {source} m'a donné de fausses informations.",
    "J'ai perdu la trace d'un virement effectué avec {source}.",
    "{source} ne prend pas en charge ma banque pour le prélèvement.",
    "Les avis négatifs sur {source} sont systématiquement supprimés.",
    "{source} est le pire service de transfert d'argent que j'ai utilisé.",
    "Le support {source} est incapable de comprendre ma requête simple.",
    "J'ai dû créer un nouveau compte car l'ancien {source} était bloqué.",
    "Le design de l'application {source} est moche et illisible.",
    "{source} a ignoré ma demande de suppression de données.",
    "La connexion à {source} nécessite trop d'étapes de sécurité.",
    "Le service {source} semble ne pas être régulé, c'est risqué.",
    "Les conditions d'utilisation {source} sont illisibles.",
    "Fraude détectée par ma banque, pas par {source}."
]

CORE_NEU = [
    "Service {source} correct, sans plus.",
    "Transaction via {source} effectuée sans encombre.",
    "Le service {source} remplit sa fonction basique.",
    "Expérience avec {source} ni exceptionnelle ni mauvaise.",
    "Interface {source} un peu datée mais fonctionnelle.",
    "Délais de traitement {source} dans la moyenne du marché.",
    "Frais {source} comparables à ceux de la concurrence.",
    "Application {source} fait le minimum requis.",
    "Processus de vérification {source} standard.",
    "Service client {source} répond dans des délais raisonnables.",
    "Fonctionnalités de base présentes chez {source}.",
    "Sécurité {source} conforme aux attentes légales.",
    "Documentation {source} suffisante pour une utilisation simple.",
    "Pas de surprise particulière avec le service {source}.",
    "Expérience utilisateur {source} pourrait être améliorée.",
    "Service {source} acceptable pour des transactions ponctuelles.",
    "Plateforme {source} sans particularité notable.",
    "Taux de change {source} dans la fourchette standard.",
    "Notifications {source} basiques mais efficaces.",
    "Service {source} convient pour des petits montants.",
    "Procédure d'inscription chez {source} rapide et simple.",
    "Options de personnalisation limitées chez {source}.",
    "Historique des transactions {source} basique mais clair.",
    "Service {source} répond aux besoins élémentaires.",
    "Disponibilité géographique de {source} moyenne.",
    "Intégration {source} avec quelques services tiers.",
    "Temps de traitement {source} variable selon l'heure.",
    "Support {source} utile mais manque de proactivité.",
    "Design {source} fonctionnel sans être moderne.",
    "Fonctionnalités sociales absentes de {source}.",
    "Service {source} sans engagement long terme.",
    "Processus de fermeture de compte {source} simple.",
    "Rapports {source} fournissent l'essentiel des informations.",
    "Service {source} compatible avec les principaux navigateurs.",
    "Application mobile {source} consomme peu de batterie.",
    "Mises à jour {source} peu fréquentes mais stables.",
    "Service {source} moyenne gamme, ni premium ni low-cost.",
    "Options de paiement {source} limitées mais suffisantes.",
    "Service {source} recommandable pour un usage occasionnel.",
    "Procedure de réinitialisation mot de passe {source} standard.",
    "Service {source} sans atout majeur ni défaut rédhibitoire.",
    "Tarification {source} transparente mais peu flexible.",
    "Service {source} suit les standards du secteur.",
    "Expérience globale avec {source} oubliable rapidement.",
    "Service {source} fait ce qu'on lui demande, rien de plus.",
    "Capacité de personnalisation limitée chez {source}.",
    "Service {source} compatible avec l'essentiel des devises.",
    "Fonctions avancées payantes chez {source}.",
    "Service {source} convient pour des besoins simples.",
    "Rien à signaler de particulier avec le service {source}.",
    "Le site web {source} est très lent à charger sur mobile.",
    "Le taux de change {source} n'est ni meilleur ni pire qu'ailleurs.",
    "J'ai eu un léger décalage dans la réception de la notification {source}.",
    "Le service {source} est stable, mais je n'y trouve rien de neuf.",
    "L'authentification à deux facteurs {source} est un peu lourde.",
    "La qualité des agents de support {source} est inégale.",
    "La mise en place d'un virement {source} est un peu confuse.",
    "Je n'utilise {source} qu'en cas d'urgence, car c'est fiable.",
    "L'application {source} pourrait avoir plus de filtres de recherche.",
    "J'aurais aimé une confirmation par téléphone de {source}.",
    "{source} a pris le temps maximal annoncé pour le transfert.",
    "Le design {source} est fonctionnel mais manque d'attrait.",
    "La section d'aide de {source} est vaste mais peu organisée.",
    "Les alertes de sécurité {source} sont parfois trop fréquentes.",
    "Le système de points {source} n'est pas très généreux.",
    "J'ai dû contacter le support {source} pour un souci mineur.",
    "La navigation {source} est correcte sans être intuitive.",
    "J'utilise {source} par habitude, pas par conviction.",
    "La documentation API {source} est complète mais dense.",
    "Le temps de réponse de {source} aux requêtes est acceptable.",
    "Les mises à jour de {source} ne changent rien pour l'utilisateur.",
    "Service {source} ne propose pas de support par chat, dommage.",
    "Les formulaires {source} sont longs, mais clairs.",
    "J'ai eu un petit bug visuel sur le site {source}.",
    "Le système de géolocalisation {source} est imprécis.",
    "{source} est un bon choix si on n'a pas d'autres options.",
    "La vérification des documents {source} a pris 24 heures.",
    "Le montant de la transaction {source} était exact, c'est l'essentiel.",
    "Je n'ai pas eu de difficulté, mais pas de coup de cœur pour {source}.",
    "Le service {source} est comparable à celui d'il y a cinq ans.",
    "Les notifications de {source} manquent de détails.",
    "Service {source} est fiable pour des transferts locaux simples.",
    "Le processus de validation {source} est un peu archaïque.",
    "J'ai trouvé {source} en faisant une recherche rapide.",
    "Le support {source} a finalement résolu mon problème après 2 jours.",
    "Le site web {source} fonctionne mieux que l'application.",
    "Les frais {source} sont faciles à calculer, c'est un point positif.",
    "Le service {source} est ce à quoi je m'attendais.",
    "J'ai eu un doute sur l'horaire de coupure de {source}.",
    "L'enregistrement sur {source} s'est fait sans incident.",
    "Les options de retrait {source} sont suffisantes pour moi.",
    "{source} pourrait investir dans un meilleur service téléphonique.",
    "Je ne vois pas d'avantage clair à utiliser {source} plutôt qu'un autre.",
    "La performance de {source} est correcte, même en heure de pointe.",
    "J'utilise {source} uniquement parce que le destinataire le demande.",
    "L'interface {source} est facile à comprendre mais peu inspirante.",
    "Le service {source} semble stable et réglementé.",
    "Les options d'aide hors ligne de {source} sont basiques.",
    "L'historique {source} remonte juste un an en arrière.",
    "{source} est un outil de travail acceptable."
]

# ---------- fragments par sentiment ----------
PREFIXES_POS = ["Franchement,", "Honnêtement,", "À mon avis,", "Globalement,", "Récemment,"]
PREFIXES_NEG = ["Malheureusement,", "Honnêtement,", "Pour être franc,", "Franchement,", "Après plusieurs problèmes,"]
PREFIXES_NEU = ["En toute objectivité,", "Pour information,", "D’un point de vue neutre,", "Simple constat :"]

MODS_POS = ["sans aucun problème", "en moins de 5 minutes", "avec un suivi clair", "et une confirmation instantanée"]
MODS_NEG = ["après une longue attente", "malgré plusieurs tentatives", "sans obtenir de réponse claire", "avec beaucoup de difficultés"]
MODS_NEU = ["dans la moyenne", "comme prévu", "sans surprise", "ni bon ni mauvais"]

SUFFIXES_POS = ["Je recommande ce service.", "Ne changez rien.", "Satisfait à 100%."]
SUFFIXES_NEG = ["Je ne ferai pas confiance à nouveau.", "Très déçu du résultat.", "À éviter si possible."]
SUFFIXES_NEU = ["Service correct dans l’ensemble.", "Rien à signaler de spécial.", "Peut mieux faire."]

# ---------- expand templates function (paramétrable) ----------
def expand_templates(core_phrases, prefixes, modifiers, suffixes, target=200):
    templates = set(core_phrases)
    tries = 0
    while len(templates) < target and tries < target * 10:
        p = random.choice(prefixes + [""])
        c = random.choice(core_phrases)
        m = random.choice(modifiers + [""])
        s = random.choice(suffixes + [""])

        # LOGIQUE DE CORRECTION DE COHÉRENCE :
        # 1. Joindre le préfixe, la phrase centrale et le modificateur dans une seule déclaration.
        #    Ceci corrige les problèmes de "Franchement, Core Phrase. Modifier..."
        parts_list = [p.strip(), c.strip(), m.strip()]
        main_statement = " ".join(filter(None, parts_list)).strip()
        
        # 2. S'assurer que l'énoncé principal se termine par un point
        if main_statement and not main_statement.endswith(('.', '!', '?')):
            main_statement += "."
            
        # 3. Ajouter le suffixe (phrase de conclusion) comme une nouvelle phrase, bien séparée et capitalisée.
        if s.strip():
            # Supprimer les points doubles ou espaces avant de capitaliser et joindre
            main_statement = re.sub(r'\s*\.\s*\.', '.', main_statement).strip()
            suffix_sentence = s.strip().capitalize()
            main_statement = f"{main_statement} {suffix_sentence}"
            
        # 4. Nettoyage final et remplacement du placeholder {source}
        
        # Nettoyer les espaces multiples et les points
        main_statement = re.sub(r'\s+', ' ', main_statement).strip()
        main_statement = re.sub(r'\.\s*\.', '.', main_statement).strip()
        
        # Correction pour le placeholder {source}
        if "{source}" not in main_statement:
            # Si le placeholder n'a pas été inséré (car le template original ne le contenait pas), 
            # on le rajoute de manière cohérente à la fin.
             if main_statement.endswith(')'): # Si la source est déjà entre parenthèses
                 pass
             else:
                 main_statement = f"{main_statement} ({{source}})"
                 
        templates.add(main_statement.strip())
        tries += 1
        
    return list(templates)

# Application de la logique de construction cohérente
POS_TEMPLATES = expand_templates(CORE_POS, PREFIXES_POS, MODS_POS, SUFFIXES_POS, target=200)
NEG_TEMPLATES = expand_templates(CORE_NEG, PREFIXES_NEG, MODS_NEG, SUFFIXES_NEG, target=200)
NEU_TEMPLATES = expand_templates(CORE_NEU, PREFIXES_NEU, MODS_NEU, SUFFIXES_NEU, target=200)


# Emoji / emoticon dictionaries (FR)
emoji_meanings = {
    "😀":"Heureux","😞":"Triste","😄":"Très heureux","😐":"Neutre","😮":"Surpris",
    "❤️":"j'aime","😉":"Clin d'œil","😛":"Enjoué","😕":"Confus","😘":"Bisou",
    "😢":"Ému","😂":"Mort de rire","😸":"Mignon","😡":"En colère","😲":"Choqué",
    "🤖":"Robot","😏":"Malicieux","😊":"Content","😳":"Gêné","😑":"Sans expression",
    "😶":"Silencieux","😎":"Cool","💃":"Danse","😒":"Pas amusé","🤔":"Pensif",
    "👍":"Pouce levé","👎":"Pouce baissé","🙌":"Fête","🙏":"Merci","😴":"Endormi",
    "🫡" :"Respectueux", "🥰":"j'adore", "🤩 ":"impressionné", "😉":"Clin d’œil","☺️":"Reconnaissant",
    "🤬":"Très en colère","🥵":"incapable","😡":"très faché", "🥶":"Impassible"
}
emoticon_meanings = {
    ":)":"Heureux",":(":"Triste",":D":"Très heureux",":|":"Neutre",":O":"Surpris",
    "<3":"j'aime",";)":"Clin d'œil",":P":"Enjoué",":/":"Perplexe",":*":"Bisou",
    "XD":"Mort de rire",":3":"Mignon",">:(":"En colère",":-O":"Choqué",":|]":"Robot",
    "^_^":"Heureux","O_o":"Perplexe",":-|":"Sans expression",":X":"Silencieux","B-)":"Cool",
    "(>_<)":"Contrarié","(-_-)":"Ennuyé","(¬‿¬)":"Sarcastique"
}

# Map meaning -> sentiment
positive_words = {"impressionné","j'adore","Heureux","Très heureux","j'aime","Clin d'œil","Enjoué","Bisou","Mort de rire","Mignon","Content","Pouce levé","Fête","Merci","Cool", "Respectueux","Clin d’œil","Reconnaissant"}
negative_words = {"Triste","En colère","Choqué","Contrarié","Ennuyé","Pas amusé","Perplexe","Pensif","Très en colère", "incapable","très faché", "Impassible"}
# rest => neutral

def meaning_to_sentiment(meaning):
    if not meaning:
        return None
    if meaning in positive_words:
        return "Positive"
    if meaning in negative_words:
        return "Negative"
    return "Neutral"

# probabilities to include emoji/emoticon
P_EMOJI = 0.35
P_EMOTICON = 0.20

START = datetime(2024,1,1)
END = datetime(2025,10,1)
def rnd_date(s,e):
    delta = e - s
    d = random.randrange(delta.days + 1)
    sec = random.randrange(24*3600)
    return (s + timedelta(days=d, seconds=sec)).strftime("%Y-%m-%d %H:%M:%S")

rows = []
for i in range(1, N+1):
    city = random.choice(CITIES)
    pos_p, neg_p, neu_p = CITY_SENTIMENT_PROBS[city]
    source = random.choice(SOURCES)

    # decide emoji/emoticon first
    emoji_char = ""
    emoticon_char = ""
    emoji_mean = ""
    emoticon_mean = ""
    emoji_sent = None
    emoticon_sent = None

    if random.random() < P_EMOJI:
        emoji_char = random.choice(list(emoji_meanings.keys()))
        emoji_mean = emoji_meanings.get(emoji_char)
        emoji_sent = meaning_to_sentiment(emoji_mean)

    if random.random() < P_EMOTICON:
        emoticon_char = random.choice(list(emoticon_meanings.keys()))
        emoticon_mean = emoticon_meanings.get(emoticon_char)
        emoticon_sent = meaning_to_sentiment(emoticon_mean)

    # determine final sentiment:
    if emoji_sent and emoticon_sent:
        # if conflict, prefer emoji_sent; if equal take that
        if emoji_sent == emoticon_sent:
            sentiment = emoji_sent
        else:
            sentiment = emoji_sent  # prioritize unicode emoji
    elif emoji_sent:
        sentiment = emoji_sent
    elif emoticon_sent:
        sentiment = emoticon_sent
    else:
        # no emoji -> sample from city distribution
        sentiment = random.choices(["Positive","Negative","Neutral"], weights=[pos_p, neg_p, neu_p])[0]

    # choose template matching sentiment
    if sentiment == "Positive":
        template = random.choice(POS_TEMPLATES)
    elif sentiment == "Negative":
        template = random.choice(NEG_TEMPLATES)
    else:
        template = random.choice(NEU_TEMPLATES)

    # fill template and attach emoji/emoticon in natural position
    # L'avis est déjà cohérent grâce à la fonction expand_templates corrigée
    text = template.format(source=source)
    
    # -------------------------------------------------------------
    # Conserver la logique d'ajout des emojis/emoticons à la fin de la phrase
    # (cela correspond à votre logique initiale dans les deux scripts)
    if emoji_char:
        # put emoji at end with a space
        text = f"{text} {emoji_char}"
    if emoticon_char:
        text = f"{text} {emoticon_char}"
    # -------------------------------------------------------------


    # inject occasional anomalies (Logique intacte)
    if random.random() < 0.02:
        text = ""  # empty text
    dt = rnd_date(START, END) if random.random() > 0.01 else "not-a-date"
    # note generation consistent with sentiment
    if sentiment == "Positive":
        base = 4 + random.random()
    elif sentiment == "Negative":
        base = 1 + random.random()*1.5
    else:
        base = 2.5 + random.random()
    # small chance of extreme anomaly in note
    if random.random() < 0.01:
        note = random.choice([-2,0,6,10])
    else:
        note = round(min(5.0, max(1.0, base + (pos_p-neg_p))), 1)

    user_id = f"user{random.randint(1, int(N*0.9)):04d}" if random.random() > 0.01 else None
    location = city if random.random() > 0.01 else None

    row = {
        "Text": text,
        "Sentiment": sentiment,
        "Source": source,
        "Date_Heure": dt,
        "User ID": user_id,
        "Location": location,
        "Note_Service": note,
        "Emoji": emoji_char,
        "Emoji Meaning": emoji_mean,
        "Emoticon": emoticon_char,
        "Emoticon Meaning": emoticon_mean
    }
    
    # Logic to inject duplicates (Logique intacte)
    if random.random() < 0.03 and len(rows) > 0:
        dup = random.choice(rows)
        rows.append(dup.copy())
        continue

    rows.append(row)

df = pd.DataFrame(rows)

# ensure CSV clean (no stray separators) by using pandas to_csv (it escapes as necessary)
df.to_csv(OUT_FILE, index=False, encoding="utf-8")
print(f"[OK] Fichier généré avec une cohérence améliorée et les anomalies conservées : {OUT_FILE} (lignes : {len(df)})")
