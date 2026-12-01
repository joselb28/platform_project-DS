# Livrable 2 - Entrees et sorties
# Potentiometre (analogique) + bouton (numerique)
# -> LED RGB (PWM) + buzzer passif (PWM) + LED blanche (ON/OFF)

from machine import Pin, PWM, ADC
from time import ticks_ms, ticks_diff
from pins import Pins

# ---------- Entrees ----------
pot = ADC(Pin(Pins.A0))
pot.atten(ADC.ATTN_11DB)                    # lecture de 0 a 3,3 V
bouton = Pin(Pins.D2, Pin.IN, Pin.PULL_UP)  # 0 = appuye

# ---------- Sorties ----------
led_r = PWM(Pin(Pins.D6), freq=1000)
led_g = PWM(Pin(Pins.D7), freq=1000)
led_b = PWM(Pin(Pins.D8), freq=1000)
buzzer = PWM(Pin(Pins.D9), freq=2000, duty_u16=0)  # le buzzer est passif so il faut une frequence
led_blanche = Pin(Pins.A1, Pin.OUT, value=0)       # sortie numerique ON/OFF

# ---------- Constantes ----------
SEUIL_MOYEN = 21845        # 1/3 de 65535
SEUIL_DIFFICILE = 43690    # 2/3 de 65535
DUREE_BIP = 100            # ms
NOTE_BIP = 2000            # Hz : hauteur du son (aigu = plus grand)
VOLUME = 32768             # 50 % du temps = son le plus fort

COULEURS = {
    "Facile":    (0, 65535, 0),       # vert
    "Moyen":     (65535, 30000, 0),   # jaune
    "Difficile": (65535, 0, 0),       # rouge
}


def lire_niveau():
    valeur = pot.read_u16()
    if valeur < SEUIL_MOYEN:
        return "Facile"
    if valeur < SEUIL_DIFFICILE:
        return "Moyen"
    return "Difficile"


def bip_on():
    buzzer.freq(NOTE_BIP)
    buzzer.duty_u16(VOLUME)


def bip_off():
    buzzer.duty_u16(0)


def couleur(r, g, b):
    led_r.duty_u16(r)
    led_g.duty_u16(g)
    led_b.duty_u16(b)


# ---------- Boucle principale ----------
niveau_actuel = None
bouton_avant = 1
debut_bip = 0

while True:
    maintenant = ticks_ms()

    # Potentiometre -> couleur + bip
    niveau = lire_niveau()
    if niveau != niveau_actuel:
        niveau_actuel = niveau
        couleur(*COULEURS[niveau])
        bip_on()
        debut_bip = maintenant
        print("Niveau :", niveau)

    # Bouton -> bip + LED blanche allumee tant qu'on appuie
    etat = bouton.value()
    led_blanche.value(1 if etat == 0 else 0)
    if etat == 0 and bouton_avant == 1:
        print("Bouton appuye")
        bip_on()
        debut_bip = maintenant
    bouton_avant = etat

    # Eteindre le buzzer sans bloquer
    if ticks_diff(maintenant, debut_bip) > DUREE_BIP:
        bip_off()
