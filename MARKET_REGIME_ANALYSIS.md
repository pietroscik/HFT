# Analisi dei Regimi di Mercato

Questo documento descrive il processo di clustering utilizzato per identificare diversi "regimi di mercato" per le criptovalute analizzate (BTCUSDT e ETHUSDT). L'identificazione dei regimi di mercato è un passo cruciale per il funzionamento del nostro bot di trading, in quanto permette all'iper-agente di selezionare la strategia di trading più appropriata (cioè il sub-agente specializzato) in base alle condizioni attuali del mercato.

## Cosa sono i Regimi di Mercato?

I regimi di mercato sono periodi di tempo in cui il mercato mostra caratteristiche di prezzo e volatilità simili. Ad esempio, un mercato può essere in un regime di "tendenza al rialzo", "tendenza al ribasso" o "ranging" (movimento laterale). Il nostro approccio non definisce a priori questi regimi, ma li scopre automaticamente dai dati utilizzando un algoritmo di machine learning non supervisionato.

## Algoritmo di Clustering: K-Means

Utilizziamo l'algoritmo **K-Means** per raggruppare i dati storici in un numero predefinito di cluster, dove ogni cluster rappresenta un diverso regime di mercato. Il processo è implementato nello script `src/market_regime_clustering.py`.

L'algoritmo K-Means funziona nel seguente modo:

1.  **Inizializzazione:** Vengono scelti casualmente *k* punti dati come "centroidi" iniziali (nel nostro caso, *k* è impostato a 3).
2.  **Assegnazione:** Ogni punto dati viene assegnato al cluster del centroide più vicino.
3.  **Aggiornamento:** I centroidi vengono ricalcolati come la media di tutti i punti dati assegnati a quel cluster.
4.  **Iterazione:** I passaggi 2 e 3 vengono ripetuti fino a quando i centroidi non si stabilizzano.

## Caratteristiche Utilizzate per il Clustering

Per il clustering, utilizziamo le seguenti due caratteristiche tecniche (features), calcolate nello script `src/feature_engineering.py`:

*   **RSI (Relative Strength Index):** Un indicatore di momentum che misura la velocità e il cambiamento dei movimenti di prezzo. Valori alti di RSI (solitamente > 70) indicano che l'asset è "ipercomprato", mentre valori bassi (solitamente < 30) indicano che è "ipervenduto".
*   **SMA_20 (Simple Moving Average a 20 periodi):** La media mobile semplice calcolata sugli ultimi 20 periodi di prezzo. Viene utilizzata per smussare le fluttuazioni di prezzo e identificare la tendenza di fondo.

La combinazione di RSI e SMA_20 ci permette di catturare sia il momentum a breve termine che la tendenza a medio termine del mercato.

## Visualizzazione dei Regimi di Mercato

I grafici sottostanti mostrano i risultati del clustering K-Means per BTCUSDT e ETHUSDT. Ogni punto nel grafico rappresenta un singolo punto dati (un intervallo di 1 minuto), e il suo colore indica il regime di mercato a cui è stato assegnato. I centroidi rossi a forma di 'X' rappresentano il centro di ogni regime di mercato.

### BTCUSDT

![Market Regimes for BTCUSDT](plots/market_regimes_BTCUSDT.png)

### ETHUSDT

![Market Regimes for ETHUSDT](plots/market_regimes_ETHUSDT.png)

## Interpretazione dei Grafici

Dall'analisi dei grafici, possiamo ipotizzare il significato di ogni regime:

*   **Regime 0 (Blu):** Potrebbe rappresentare un mercato in **ipervenduto** o in una fase di **accumulazione**, caratterizzato da un RSI basso.
*   **Regime 1 (Verde):** Potrebbe rappresentare un mercato in **tendenza rialzista** o **stabile**, con RSI e SMA_20 in una fascia intermedia.
*   **Regime 2 (Giallo):** Potrebbe rappresentare un mercato in **ipercomprato** o in una fase di **distribuzione**, con un RSI elevato.

Queste sono solo ipotesi. La vera forza di questo approccio è che il sistema non ha bisogno di "capire" il significato di ogni regime. L'iper-agente impara a scegliere il sub-agente migliore per ogni regime, basandosi puramente sulla performance storica.

Questo approccio basato sui dati permette al bot di adattarsi dinamicamente alle mutevoli condizioni del mercato, migliorando potenzialmente la sua efficacia e il rendimento atteso.
