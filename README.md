# The Daily Rift

Mini-giochi giornalieri su Riftbound: Higher or Lower e Zoom In.

## Struttura
- `index.html`: home page
- `higher-lower/`: gioco Higher or Lower (`data.json` = carte e prezzi, `c/` = immagini)
- `zoom/`: gioco Zoom In (`zoom.json` = carte, `img/` = immagini HD)
- `art/`: immagini dei riquadri della home
- `scripts/update_prices.py`: aggiorna i prezzi da TCGCSV
- `.github/workflows/update-prices.yml`: ogni giorno aggiorna i prezzi e ripubblica il sito

## Aggiornare i prezzi a mano
Su GitHub: scheda **Actions** → **Update prices and publish site** → **Run workflow**.

Progetto fan non ufficiale, non approvato né sponsorizzato da Riot Games.
