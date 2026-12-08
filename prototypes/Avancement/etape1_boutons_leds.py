# Etape 1 - 4 boutons -> 4 LED
# Appuyer sur un bouton allume la LED de la meme couleur

from machine import Pin
from pins import Pins

# (bouton, LED) pour chaque couleur
PAIRES = {
    "blanc": (Pin(Pins.D2, Pin.IN, Pin.PULL_UP), Pin(Pins.D10, Pin.OUT, value=0)),
    "jaune": (Pin(Pins.D3, Pin.IN, Pin.PULL_UP), Pin(Pins.D11, Pin.OUT, value=0)),
    "vert":  (Pin(Pins.D4, Pin.IN, Pin.PULL_UP), Pin(Pins.D12, Pin.OUT, value=0)),
    "rouge": (Pin(Pins.D5, Pin.IN, Pin.PULL_UP), Pin(Pins.D13, Pin.OUT, value=0)),
}

while True:
    for couleur, (bouton, led) in PAIRES.items():
        appuye = bouton.value() == 0      # PULL_UP : 0 = appuye
        led.value(1 if appuye else 0)     # LED allumee tant qu'on appuie
