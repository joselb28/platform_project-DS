# Matrice LED 8x8 - Keyestudio KS0396 (HT16K33, I2C)
# Test : chaque appui sur le bouton affiche le triangle du coin suivant

from machine import Pin, I2C
from time import ticks_ms, ticks_diff
from pins import Pins

# ============================================================
# CONSTANTES
# ============================================================
PIN_SDA = Pins.A4
PIN_SCL = Pins.A5
PIN_BOUTON = Pins.D2
ADRESSE = 0x70            # DIP A0, A1, A2 sur OFF

CMD_OSCILLATEUR = 0x21    # 0010 0001 : reveiller la puce
CMD_AFFICHAGE = 0x81      # 1000 0001 : affichage ON, sans clignotement
CMD_LUMINOSITE = 0xE0     # 1110 0000 : + niveau 0 a 15
LUMINOSITE = 8

ANTIREBOND = 50           # ms

# ============================================================
# TRIANGLES (un par coin)
# ============================================================
TRIANGLES = {
    "haut_gauche": [
        0b11110000,   # X X X X . . . .
        0b11100000,   # X X X . . . . .
        0b11000000,   # X X . . . . . .
        0b10000000,   # X . . . . . . .
        0b00000000,
        0b00000000,
        0b00000000,
        0b00000000,
    ],
    "haut_droite": [
        0b00001111,   # . . . . X X X X
        0b00000111,   # . . . . . X X X
        0b00000011,   # . . . . . . X X
        0b00000001,   # . . . . . . . X
        0b00000000,
        0b00000000,
        0b00000000,
        0b00000000,
    ],
    "bas_droite": [
        0b00000000,
        0b00000000,
        0b00000000,
        0b00000000,
        0b00000001,   # . . . . . . . X
        0b00000011,   # . . . . . . X X
        0b00000111,   # . . . . . X X X
        0b00001111,   # . . . . X X X X
    ],
    "bas_gauche": [
        0b00000000,
        0b00000000,
        0b00000000,
        0b00000000,
        0b10000000,   # X . . . . . . .
        0b11000000,   # X X . . . . . .
        0b11100000,   # X X X . . . . .
        0b11110000,   # X X X X . . . .
    ],
}
ORDRE = ["haut_gauche", "haut_droite", "bas_droite", "bas_gauche"]  # sens horaire

# ============================================================
# MATERIEL
# ============================================================
i2c = I2C(0, sda=Pin(PIN_SDA), scl=Pin(PIN_SCL))
bouton = Pin(PIN_BOUTON, Pin.IN, Pin.PULL_UP)   # 0 = appuye


# ============================================================
# MATRICE
# ============================================================
def envoyer_commande(octet):
    i2c.writeto(ADRESSE, bytes([octet]))


def demarrer():
    try:
        if ADRESSE not in i2c.scan():
            print("Matrice introuvable : verifier SDA/SCL/alimentation")
            return False
        envoyer_commande(CMD_OSCILLATEUR)
        envoyer_commande(CMD_AFFICHAGE)
        envoyer_commande(CMD_LUMINOSITE | LUMINOSITE)
        effacer()
        return True
    except OSError:
        print("Erreur I2C au demarrage")
        return False


def afficher(lignes):
    donnees = bytearray(17)              # octet 0 = adresse 0x00
    for i in range(8):
        donnees[1 + i * 2] = lignes[i]   # 2 octets par ligne, on remplit le 1er
    try:
        i2c.writeto(ADRESSE, donnees)
    except OSError:
        print("Erreur : matrice debranchee ?")


def effacer():
    afficher([0] * 8)


# ============================================================
# PROGRAMME
# ============================================================
demarrer()

index = 0
afficher(TRIANGLES[ORDRE[index]])
print("Coin :", ORDRE[index])

bouton_avant = 1
dernier_appui = 0

while True:
    maintenant = ticks_ms()
    etat = bouton.value()

    # Front descendant (1 -> 0) = nouvel appui, avec anti-rebond
    if etat == 0 and bouton_avant == 1 and ticks_diff(maintenant, dernier_appui) > ANTIREBOND:
        dernier_appui = maintenant
        index = (index + 1) % len(ORDRE)     # coin suivant, revient a 0 apres le dernier
        afficher(TRIANGLES[ORDRE[index]])
        print("Coin :", ORDRE[index])

    bouton_avant = etat