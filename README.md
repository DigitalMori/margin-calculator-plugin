# Margin Calculator (plugin ZenShop)

Calcola prezzo di pareggio, guadagno netto e IVA da versare a partire dal prezzo di listino, dallo sconto del fornitore e dall'IVA. Compare nella sidebar di ZenShop, nella sezione dei plugin in fondo.

## Installazione dal Workshop (consigliata)

In ZenShop vai su **Plugin** > **Workshop**, cerca **Margin Calculator** e installalo, poi abilitalo. Il Workshop ufficiale è già configurato nel core: non serve nessuna chiave.

Permesso: `margin_calculator:use` (gli admin lo hanno sempre).

## Pubblicare una nuova versione sul Workshop

Il Workshop pubblica direttamente da questo repository GitHub (firma formato 4: repository + commit, nessuna chiave autore).

1. Una sola volta: nella dashboard del Workshop collega GitHub e collega questo repository con cartella del plugin `margin_calculator` e id `margin_calculator`.
2. Aggiorna `version` in `margin_calculator/plugin.py` (e il `?v=` degli asset nei template), fai commit e crea il tag con la **stessa** versione:
   ```bash
   git tag v1.2.0
   ```
   ```bash
   git push origin v1.2.0
   ```
3. Nella dashboard del Workshop importa il tag: il Workshop lo fissa al commit, impacchetta la cartella `margin_calculator/` e lo manda in revisione. Dopo l'approvazione i negozi lo vedono come aggiornamento.

Solo la cartella `margin_calculator/` finisce nel pacchetto: `tests/`, `tools/` e `.github/` restano fuori.

## Installazione manuale (zip firmato)

Per negozi che non usano il Workshop (es. installazioni isolate).

1. Una sola volta: genera la chiave di firma e dai fiducia alla chiave pubblica.
   ```bash
   cd /percorso/ZenShop
   uv run python manage.py plugins keygen --out ~/.zenshop-keys/plugin_signing_key.pem
   ```
   Aggiungi al `.env` di ZenShop la riga `PLUGIN_PUBLIC_KEY="..."` stampata dal comando. Fuori da `development` serve anche `ALLOW_PLUGIN_UPLOAD=true`.
2. Scarica `margin_calculator.zip` dalla release **Latest build** di GitHub (la crea il workflow, vedi sotto).
3. In ZenShop vai su **Plugin** > **Carica plugin**, scegli lo zip e abilita **Margin Calculator**.

## Build automatica (GitHub Actions)

Il workflow `.github/workflows/build.yml` costruisce e firma lo zip a ogni push su `main`:
- pubblica `margin_calculator.zip` nella release **Latest build** (sempre l'ultimo);
- con un tag `vX.Y.Z` crea anche una release con quella versione;
- salva lo zip anche come artifact del workflow.

Impostazione una tantum: in GitHub, *Settings > Secrets and variables > Actions > New repository secret*, nome `PLUGIN_SIGNING_KEY`, valore = contenuto di `~/.zenshop-keys/plugin_signing_key.pem` (la chiave privata, tutto il testo PEM). Deve corrispondere alla `PLUGIN_PUBLIC_KEY` del server ZenShop.

In locale: `python tools/build_zip.py --key ~/.zenshop-keys/plugin_signing_key.pem` (serve `pip install cryptography`).

## Requisiti del core

Il plugin dichiara la sua pagina con `get_backoffice_pages()`; il core di ZenShop la serve su `/backoffice/plugins/margin_calculator/calculator` con autenticazione e permessi. Il calcolo gira nel browser.

Dichiara anche `get_backoffice_overlays()`: un bottone flottante in basso a destra su tutte le pagine del backoffice apre la calcolatrice in un pannello stile chat (non compare sulla pagina completa).

Dalla 1.2.0 JavaScript e CSS sono file in `margin_calculator/static/`, serviti dal core su `/plugins/margin_calculator/static/...` (solo con il plugin abilitato). Niente più script inline: i testi tradotti arrivano al JS tramite attributi `data-msg-*`. Serve un core ZenShop con il route degli asset statici dei plugin. Nessuna dipendenza Python aggiuntiva (nessun `requirements.txt`).

## Test

Installa il plugin come `ZenShop/app/plugins/margin_calculator`, copia `tests/test_margin_calculator_plugin.py` in `ZenShop/tests/` ed esegui pytest (con `ENVIRONMENT=development`).
