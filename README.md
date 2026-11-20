# Margin Calculator (plugin ZenShop)

Calcola prezzo di pareggio, guadagno netto e IVA da versare a partire dal prezzo di listino, dallo sconto del fornitore e dall'IVA. Compare nella sidebar di ZenShop, nella sezione dei plugin in fondo.

## Installazione (da interfaccia ZenShop)

1. Una sola volta: genera la chiave di firma e dai fiducia alla chiave pubblica.
   ```bash
   cd /percorso/ZenShop
   uv run python manage.py plugins keygen --out ~/.zenshop-keys/plugin_signing_key.pem
   ```
   Aggiungi al `.env` di ZenShop la riga `PLUGIN_PUBLIC_KEY="..."` stampata dal comando. Fuori da `development` serve anche `ALLOW_PLUGIN_UPLOAD=true`.
2. Scarica `margin_calculator.zip` dalla release **Latest build** di GitHub (la crea il workflow, vedi sotto).
3. In ZenShop vai su **Plugin** > **Carica plugin**, scegli lo zip e abilita **Margin Calculator**.

Permesso: `margin_calculator:use` (gli admin lo hanno sempre).

## Build automatica (GitHub Actions)

Il workflow `.github/workflows/build.yml` costruisce e firma lo zip a ogni push su `main`:
- pubblica `margin_calculator.zip` nella release **Latest build** (sempre l'ultimo);
- con un tag `vX.Y.Z` crea anche una release con quella versione;
- salva lo zip anche come artifact del workflow.

Impostazione una tantum: in GitHub, *Settings > Secrets and variables > Actions > New repository secret*, nome `PLUGIN_SIGNING_KEY`, valore = contenuto di `~/.zenshop-keys/plugin_signing_key.pem` (la chiave privata, tutto il testo PEM). Deve corrispondere alla `PLUGIN_PUBLIC_KEY` del server ZenShop.

In locale: `python tools/build_zip.py --key ~/.zenshop-keys/plugin_signing_key.pem` (serve `pip install cryptography`).

## Requisiti del core

Il plugin dichiara la sua pagina con `get_backoffice_pages()`; il core di ZenShop la serve su `/backoffice/plugins/margin_calculator/calculator` con autenticazione e permessi. Il calcolo gira nel browser.

Dalla 1.1.0 dichiara anche `get_backoffice_overlays()`: un bottone flottante in basso a destra su tutte le pagine del backoffice apre la calcolatrice in un pannello stile chat (non compare sulla pagina completa). Serve un core ZenShop con la capability `PluginBackofficeOverlaysProvider`; i core più vecchi ignorano il bottone e il resto del plugin funziona.

## Test

`tests/test_margin_calculator_plugin.py` va copiato in `ZenShop/tests/` ed eseguito con pytest.
