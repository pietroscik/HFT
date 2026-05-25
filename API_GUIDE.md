# Guida alle API di Binance

Questa guida ti spiegherà come ottenere e utilizzare le chiavi API di Binance per questo progetto.

## 1. Ottenere le chiavi API da Binance

1.  **Accedi al tuo account Binance:** Vai su [https://www.binance.com/](https://www.binance.com/) e accedi.

2.  **Vai alla gestione delle API:**
    *   Passa il mouse sull'icona del tuo profilo nell'angolo in alto a destra.
    *   Nel menu a discesa, fai clic su **"Gestione API"**.

3.  **Crea una nuova chiave API:**
    *   Assegna un'etichetta alla tua chiave API (ad es. "HFT Project") e fai clic su **"Crea API"**.
    *   Completa i controlli di sicurezza (codice 2FA, email, ecc.).

4.  **Salva le tue chiavi:**
    *   Binance ti mostrerà la tua **`API Key`** e la tua **`Secret Key`**.
    *   **Importante:** La `Secret Key` viene mostrata solo una volta. Assicurati di salvarla in un posto sicuro. Se la perdi, dovrai creare una nuova chiave API.

5.  **Configura le restrizioni dell'API:**
    *   Per questo progetto, è necessario abilitare solo la lettura. Assicurati che l'opzione **"Abilita lettura"** sia selezionata.
    *   **Non abilitare "Abilita trading spot e a margine" o "Abilita prelievi"** a meno che tu non intenda estendere il progetto per il trading dal vivo. Per il momento, è più sicuro lasciare queste opzioni disabilitate.

## 2. Utilizzare le chiavi API nel progetto

Ci sono due modi per configurare le chiavi API nel progetto. Il primo metodo (variabili d'ambiente) è il più sicuro e consigliato.

### Metodo 1: Variabili d'ambiente (Consigliato)

Le variabili d'ambiente sono un modo per memorizzare le chiavi API al di fuori del codice, in modo da non rischiare di condividerle accidentalmente.

**Windows:**

1.  Apri il menu Start e cerca "variabili d'ambiente".
2.  Fai clic su "Modifica le variabili d'ambiente per l'account".
3.  Nella sezione "Variabili utente", fai clic su "Nuova...".
4.  Per la `API Key`:
    *   **Nome variabile:** `BINANCE_API_KEY`
    *   **Valore variabile:** `La_tua_API_Key` (incolla qui la tua API Key)
5.  Fai di nuovo clic su "Nuova..." per la `Secret Key`:
    *   **Nome variabile:** `BINANCE_API_SECRET`
    *   **Valore variabile:** `La_tua_Secret_Key` (incolla qui la tua Secret Key)
6.  Fai clic su "OK" per salvare. Potrebbe essere necessario riavviare il terminale o il computer affinché le modifiche abbiano effetto.

**macOS/Linux:**

1.  Apri il file di configurazione della tua shell (ad es. `~/.zshrc`, `~/.bashrc` o `~/.bash_profile`).
2.  Aggiungi le seguenti righe alla fine del file:
    ```bash
    export BINANCE_API_KEY="La_tua_API_Key"
    export BINANCE_API_SECRET="La_tua_Secret_Key"
    ```
3.  Salva il file e ricarica la configurazione della shell con il comando `source ~/.zshrc` (o il file che hai modificato).

### Metodo 2: Modifica diretta del file (Meno sicuro)

Puoi anche inserire le chiavi direttamente nel file `src/data_fetcher.py`. Tuttavia, questo non è consigliato perché potresti accidentalmente condividere le tue chiavi se condividi il codice.

1.  Apri il file `src/data_fetcher.py`.
2.  Trova le seguenti righe:
    ```python
    API_KEY = os.environ.get("BINANCE_API_KEY", "YOUR_API_KEY")
    API_SECRET = os.environ.get("BINANCE_API_SECRET", "YOUR_API_SECRET")
    ```
3.  Sostituisci `"YOUR_API_KEY"` e `"YOUR_API_SECRET"` con le tue chiavi:
    ```python
    API_KEY = "La_tua_API_Key"
    API_SECRET = "La_tua_Secret_Key"
    ```

Una volta configurate le chiavi, lo script `data_fetcher.py` sarà in grado di connettersi al tuo account Binance e scaricare i dati.
