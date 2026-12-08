# Etape 4 - Selection du niveau (potentiometre + LED RGB + son + bouton OK) et bouton ON/OFF
# Le niveau est seulement affiche : il ne change pas encore la difficulte du jeu.
# Jeu de memoire (style Simon) - Arduino Nano ESP32, MicroPython
# Le jeu montre une serie aleatoire de couleurs, le joueur la repete.
# Chaque couleur = une LED + un triangle dans un coin de la matrice 8x8.
# Potentiometre = choix du niveau (LED RGB), bouton OK = confirmer, bouton ON/OFF = veille.

from machine import Pin, PWM, I2C, ADC
from time import ticks_ms, ticks_diff
import random
from pins import Pins

# ============================================================
# MATERIEL
# ============================================================
boutons = [Pin(g, Pin.IN, Pin.PULL_UP) for g in (Pins.D2, Pins.D3, Pins.D4, Pins.D5)]
leds = [Pin(g, Pin.OUT, value=0) for g in (Pins.D10, Pins.D11, Pins.D12, Pins.D13)]
bouton_ok = Pin(Pins.A3, Pin.IN, Pin.PULL_UP)
bouton_power = Pin(Pins.A1, Pin.IN, Pin.PULL_UP)
rgb = [PWM(Pin(g), freq=1000) for g in (Pins.D6, Pins.D7, Pins.D8)]
buzzer = PWM(Pin(Pins.D9), freq=1000, duty_u16=0)       # buzzer passif
pot = ADC(Pin(Pins.A0))
pot.atten(ADC.ATTN_11DB)                                 # lecture de 0 a 3,3 V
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

# Niveaux (selection seulement, pas encore de difficulte)
NIVEAUX = ["Facile", "Moyen", "Difficile"]
COULEURS_NIVEAU = [(0, 65535, 0), (65535, 30000, 0), (65535, 0, 0)]   # vert, jaune, rouge
NOTES_NIVEAU = [1000, 1600, 2400]                                       # Hz
SEUILS = (21845, 43690)                                                 # 1/3 et 2/3 de 65535

# Rythme (ms)
DUREE_ALLUMEE = 500    # une couleur de la serie reste allumee
DUREE_ETEINTE = 250    # pause entre deux couleurs
DUREE_PAUSE = 1000     # avant de montrer une nouvelle serie
DUREE_RETOUR = 400     # la derniere couleur appuyee reste allumee
DUREE_CLIGNOTE = 150   # clignotement d'erreur
NB_CLIGNOTES = 6       # 6 changements = 3 clignotements
DUREE_BIP = 100
ANTIREBOND = 50

# Son
NOTE_OK = 2000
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


def couleur_rgb(rgb_valeurs):
    for canal, valeur in zip(rgb, rgb_valeurs):
        canal.duty_u16(valeur)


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


def lire_niveau():
    valeur = pot.read_u16()
    if valeur < SEUILS[0]:
        return 0
    if valeur < SEUILS[1]:
        return 1
    return 2


# ============================================================
# JEU
# ============================================================
demarrer_matrice()

etat = "CHOIX"       # CHOIX -> PAUSE -> MONTRER -> JOUEUR -> PAUSE ou ERREUR ; VEILLE = OFF
niveau = None
serie = []
etape = 0
allumee = False
clignotes = 0
debut = ticks_ms()
fin_bip = None

print("Choisis un niveau avec le potentiometre, puis appuie sur OK")

while True:
    maintenant = ticks_ms()
    ecoule = ticks_diff(maintenant, debut)

    # Arreter le bip court sans bloquer
    if fin_bip is not None and ticks_diff(maintenant, fin_bip) > DUREE_BIP:
        silence()
        fin_bip = None

    # ON/OFF : veille logicielle
    if nouvel_appui(bouton_power, maintenant):
        if etat == "VEILLE":
            etat, niveau = "CHOIX", None        # niveau None -> la LED RGB se rallume
            print("ON : choisis un niveau")
        else:
            etat = "VEILLE"
            montrer(None)
            couleur_rgb((0, 0, 0))
            silence()
            print("OFF (veille)")

    if etat == "VEILLE":
        continue

    # 0. Choix du niveau : potentiometre -> LED RGB + son, OK -> on commence
    if etat == "CHOIX":
        nouveau = lire_niveau()
        if nouveau != niveau:
            niveau = nouveau
            couleur_rgb(COULEURS_NIVEAU[niveau])
            son(NOTES_NIVEAU[niveau])
            fin_bip = maintenant
            print("Niveau :", NIVEAUX[niveau])
        if nouvel_appui(bouton_ok, maintenant):
            son(NOTE_OK)
            fin_bip = maintenant
            print("Niveau confirme :", NIVEAUX[niveau])
            serie = [random.getrandbits(2)]     # nombre de 0 a 3
            etat, debut = "PAUSE", maintenant

    # 1. Pause avant de montrer la serie
    elif etat == "PAUSE":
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

    # 4. Erreur : tout clignote + buzz, puis retour au choix du niveau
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
                montrer(None)
                etat = "CHOIX"
                print("Choisis un niveau, puis appuie sur OK")
