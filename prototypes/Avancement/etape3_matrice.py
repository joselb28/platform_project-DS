# Etape 3 - Jeu de memoire avec LED + buzzer + matrice 8x8
# Ajout : chaque couleur affiche aussi un triangle dans un coin de la matrice.

from machine import Pin, PWM, I2C
from time import ticks_ms, ticks_diff
import random
from pins import Pins

# ============================================================
# MATERIEL
# ============================================================
boutons = [Pin(g, Pin.IN, Pin.PULL_UP) for g in (Pins.D2, Pins.D3, Pins.D4, Pins.D5)]
leds = [Pin(g, Pin.OUT, value=0) for g in (Pins.D10, Pins.D11, Pins.D12, Pins.D13)]
buzzer = PWM(Pin(Pins.D9), freq=1000, duty_u16=0)       # buzzer passif
i2c = I2C(0, sda=Pin(Pins.A4), scl=Pin(Pins.A5))         # matrice 8x8

# ============================================================
# CONSTANTES
# ============================================================
# Couleurs du jeu : blanc, jaune, vert, rouge (meme ordre que boutons et leds)
# Un triangle par couleur, dans le coin de son bouton
TRIANGLES = [
    [0b00001111, 0b00000111, 0b00000011, 0b00000001, 0, 0, 0, 0],   # blanc : haut droite
    [0, 0, 0, 0, 0b10000000, 0b11000000, 0b11100000, 0b11110000],   # jaune : bas gauche
    [0b11110000, 0b11100000, 0b11000000, 0b10000000, 0, 0, 0, 0],   # vert  : haut gauche
    [0, 0, 0, 0, 0b00000001, 0b00000011, 0b00000111, 0b00001111],   # rouge : bas droite
]
VIDE = [0] * 8
PLEIN = [0xFF] * 8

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

# Matrice HT16K33
ADRESSE = 0x70
COMMANDES = (0x21, 0x81, 0xE0 | 8)   # oscillateur ON, affichage ON, luminosite 8/15


# ============================================================
# MATRICE
# ============================================================
matrice_ok = False
image_actuelle = None


def demarrer_matrice():
    global matrice_ok
    try:
        if ADRESSE in i2c.scan():
            for cmd in COMMANDES:
                i2c.writeto(ADRESSE, bytes([cmd]))
            matrice_ok = True
        else:
            print("Matrice introuvable : le jeu continue sans elle")
    except OSError:
        print("Erreur I2C : le jeu continue sans la matrice")


def afficher(lignes):
    """Envoie l'image seulement si elle a change."""
    global matrice_ok, image_actuelle
    if not matrice_ok or lignes is image_actuelle:
        return
    image_actuelle = lignes
    donnees = bytearray(17)                 # octet 0 = adresse memoire 0x00
    for i in range(8):
        donnees[1 + i * 2] = lignes[i]      # 2 octets par ligne, on remplit le 1er
    try:
        i2c.writeto(ADRESSE, donnees)
    except OSError:
        print("Matrice debranchee : le jeu continue sans elle")
        matrice_ok = False


# ============================================================
# SORTIES
# ============================================================
def montrer(couleur):
    """Allume une couleur (LED + triangle), ou tout eteint si None."""
    for i, led in enumerate(leds):
        led.value(i == couleur)
    afficher(VIDE if couleur is None else TRIANGLES[couleur])


def tout(actif):
    """Toutes les LED + matrice pleine (pour l'erreur)."""
    for led in leds:
        led.value(actif)
    afficher(PLEIN if actif else VIDE)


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
demarrer_matrice()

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
        montrer(appuye)       # LED + triangle tant qu'on appuie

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
