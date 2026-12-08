# Etape 2 - Jeu de memoire avec LED + buzzer
# Ajout : serie aleatoire, rythme, verification des reponses, buzz d'erreur.

from machine import Pin, PWM
from time import ticks_ms, ticks_diff
import random
from pins import Pins

# ============================================================
# MATERIEL
# ============================================================
boutons = [Pin(g, Pin.IN, Pin.PULL_UP) for g in (Pins.D2, Pins.D3, Pins.D4, Pins.D5)]
leds = [Pin(g, Pin.OUT, value=0) for g in (Pins.D10, Pins.D11, Pins.D12, Pins.D13)]
buzzer = PWM(Pin(Pins.D9), freq=1000, duty_u16=0)       # buzzer passif

# ============================================================
# CONSTANTES
# ============================================================
# Rythme (ms)
DUREE_ALLUMEE = 500    # une couleur de la serie reste allumee
DUREE_ETEINTE = 250    # pause entre deux couleurs
DUREE_PAUSE = 1000     # avant de montrer une nouvelle serie
DUREE_RETOUR = 400     # la derniere couleur appuyee reste allumee
DUREE_CLIGNOTE = 150   # clignotement d'erreur
NB_CLIGNOTES = 6       # 6 changements = 3 clignotements
ANTIREBOND = 50

# Son
NOTE_ERREUR = 800
VOLUME = 32768         # 50 % = le plus fort


# ============================================================
# SORTIES
# ============================================================
def montrer(couleur):
    """Allume une seule LED, ou tout eteint si None."""
    for i, led in enumerate(leds):
        led.value(i == couleur)


def tout(actif):
    for led in leds:
        led.value(actif)


def son(note):
    buzzer.freq(note)
    buzzer.duty_u16(VOLUME)


def silence():
    buzzer.duty_u16(0)


# ============================================================
# ENTREES
# ============================================================
memoire_boutons = {}


def nouvel_appui(bouton, maintenant):
    """True une seule fois par appui (passage relache -> appuye), avec anti-rebond."""
    cle = id(bouton)
    avant, temps = memoire_boutons.get(cle, (1, 0))
    valeur = bouton.value()
    if valeur != avant and ticks_diff(maintenant, temps) > ANTIREBOND:
        memoire_boutons[cle] = (valeur, maintenant)
        return valeur == 0
    return False


# ============================================================
# JEU
# ============================================================
etat = "PAUSE"       # PAUSE -> MONTRER -> JOUEUR -> PAUSE ou ERREUR
serie = [random.getrandbits(2)]     # nombre de 0 a 3
etape = 0
allumee = False
clignotes = 0
debut = ticks_ms()

print("Jeu de memoire : demarre")

while True:
    maintenant = ticks_ms()
    ecoule = ticks_diff(maintenant, debut)

    # 1. Pause avant de montrer la serie
    if etat == "PAUSE":
        if ecoule >= DUREE_RETOUR:
            montrer(None)
        if ecoule >= DUREE_PAUSE:
            etat, etape, allumee, debut = "MONTRER", 0, False, maintenant

    # 2. Montrer la serie au rythme choisi
    elif etat == "MONTRER":
        if not allumee and ecoule >= DUREE_ETEINTE:
            montrer(serie[etape])
            allumee, debut = True, maintenant
        elif allumee and ecoule >= DUREE_ALLUMEE:
            montrer(None)
            allumee, debut = False, maintenant
            etape += 1
            if etape == len(serie):
                etat, etape = "JOUEUR", 0
                print("A toi ! Serie de", len(serie))

    # 3. Le joueur repete la serie
    elif etat == "JOUEUR":
        appuye = None
        for i, bouton in enumerate(boutons):
            if bouton.value() == 0:
                appuye = i
            if nouvel_appui(bouton, maintenant):
                if i != serie[etape]:
                    print("Erreur ! Score :", len(serie) - 1)
                    etat, clignotes, debut = "ERREUR", 0, maintenant
                    break
                etape += 1
                if etape == len(serie):
                    print("Bravo !")
                    serie.append(random.getrandbits(2))
                    etat, debut = "PAUSE", maintenant
                    break
        montrer(appuye)       # LED allumee tant qu'on appuie

    # 4. Erreur : tout clignote + buzz, puis on recommence
    elif etat == "ERREUR":
        if ecoule >= DUREE_CLIGNOTE:
            clignotes += 1
            actif = clignotes % 2
            tout(actif)
            if actif:
                son(NOTE_ERREUR)
            else:
                silence()
            debut = maintenant
            if clignotes >= NB_CLIGNOTES:
                serie = [random.getrandbits(2)]
                etat, debut = "PAUSE", maintenant
