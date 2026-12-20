import socket
import os
import time
import platform
import sys
import urllib.request

# Fonction pour afficher les logs avec l'heure
def afficher_log(message, statut="INFO"):
    heure = time.strftime('%H:%M:%S')
    print(f"[{heure}] [{statut}] {message}")

# Test Ping - vérifie si l'IAD répond
def test_ping(adresse):
    afficher_log(f"Ping vers {adresse}...")
    # Windows utilise -n, Linux utilise -c
    option = "-n" if platform.system() == "Windows" else "-c"
    resultat = os.system(f"ping {option} 1 {adresse} > {os.devnull} 2>&1")
    if resultat == 0:
        afficher_log(f"Ping OK - {adresse} répond", "PASS")
        return True
    else:
        afficher_log(f"Ping FAIL - {adresse} ne répond pas", "FAIL")
        return False

# Test DNS - vérifie que l'IAD résout les noms de domaine
def test_dns(domaine):
    afficher_log(f"Test DNS pour {domaine}...")
    try:
        adresse_ip = socket.gethostbyname(domaine)
        afficher_log(f"DNS OK - {domaine} → {adresse_ip}", "PASS")
        return True
    except:
        afficher_log(f"DNS FAIL - {domaine} non résolu", "FAIL")
        return False

# Test TCP - vérifie qu'un flux OTT peut passer (TCP unicast)
def test_tcp(hote, port):
    afficher_log(f"Test TCP vers {hote}:{port}...")
    try:
        connexion = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        connexion.settimeout(3)
        connexion.connect((hote, port))
        afficher_log(f"TCP OK - connexion établie vers {hote}:{port}", "PASS")
        connexion.close()
        return True
    except:
        afficher_log(f"TCP FAIL - impossible de joindre {hote}:{port}", "FAIL")
        return False

# Test UDP - vérifie qu'un flux IPTV peut passer (UDP multicast)
def test_udp(hote, port):
    afficher_log(f"Test UDP vers {hote}:{port}...")
    try:
        connexion = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        connexion.sendto(b"test_iptv", (hote, port))
        afficher_log(f"UDP OK - paquet envoyé vers {hote}:{port}", "PASS")
        return True
    except:
        afficher_log(f"UDP FAIL - envoi impossible vers {hote}:{port}", "FAIL")
        return False

# Test HTTP - vérifie qu'un site web répond
def test_http(url):
    afficher_log(f"Test HTTP vers {url}...")
    try:
        reponse = urllib.request.urlopen(url, timeout=5)
        afficher_log(f"HTTP OK - code {reponse.status}", "PASS")
        return True
    except Exception as erreur:
        afficher_log(f"HTTP FAIL - {erreur}", "FAIL")
        return False

# Lancement des tests
if __name__ == "__main__":
    resultats = [
        test_ping("127.0.0.1"),
        test_dns("github.com"),
        test_tcp("github.com", 443),
        test_http("https://github.com"),
    ]
    # Si un seul test échoue, on signale l'échec au pipeline
    if not all(resultats):
        sys.exit(1)