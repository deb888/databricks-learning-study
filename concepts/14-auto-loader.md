# Concept 14 — Auto Loader — notun file ele nije-i dhore neoa, haate kore file dhokano bondho

**Aajker concept:** **Auto Loader** — mane Databricks-er ekta tool ja folder-er dike takiye thake, ar jekhoni notun file ase, seta nije-i dhore niye Delta table-e dhukiye dey. Tomake ar barbar check korte hoy na "notun file elo naki?" — Auto Loader nije-i dekhbe, nije-i anbe. Gotokal (Concept 13) dekhle Medallion Architecture-e Bronze layer-e kacha data jemon eseche temon rakha hoy — aaj dekhbo sei kacha data Bronze-e ase ki kore, haate kore na, nije theke.

---

## Somosya-ta ki? Haate kore file dhokale ja hoy

Bhabo protidin sokale tomar landing folder-e notun `orders.csv` file ase. Tumi jodi haate kore protidin sei file-ta table-e dhokao, tahole ki hobe?

- Prottek din mone rakhte hobe "aajker file-ta dhukiyechi to?" — bhule gele data miss hoye jabe.
- Ek-i file du-bar dhukiye felle duplicate row hoye jabe — dashboard-e bhul number dekhabe.
- File-ta asar sathe sathe tumi to bose thakbe na — file elo dupur 2-toy, tumi dekhle sondhe 6-tay. Totokkhon dashboard purono data dekhabe.
- File-er format hothat bodle gele (notun column elo, ba date-er format bodlalo) — tomar code bhenge jabe, ar tumi bujhte-o parbe na keno.

**Ek line-e:** Auto Loader = folder-er upor ekta chowkidar — notun file elei seta dhore ney, table-e dhukiye dey, ar mone rakhe kon file process hoyeche, jate kono file miss na hoy ba du-bar na dhoke.

## Analogy: dak-baksho (letterbox)

Bhabo tomar barir dorjay ekta dak-baksho ache:

- Postman jokhon chithi fele jay, tomake ar dorjay dariye thakte hoy na — chithi nije-i baksho-te pore jay.
- Tumi jokhon khusi baksho khule chithi-gulo niye nao — kintu ekta chithi du-bar pao na, karon ekbar nile seta baksho theke sore jay.
- Chithi asar somoy-ta tomar opor nirbhor kore na — sokale elo ki bikele elo, baksho sob somoy ready.

Auto Loader thik ei dak-baksho-r moto. **Landing folder** holo dak-baksho. Notun file (chithi) ele Auto Loader seta dhore ney ar Bronze table-e dhukiye dey. Tumi ar ghori dhore bose thako na.

## Auto Loader kibhabe kaj kore? Tin-te jinis mone rakho

### 1. `cloudFiles` format — folder-er dike takiye thaka

Auto Loader-er asol naam holo `cloudFiles` format. Tumi jokhon `spark.readStream.format("cloudFiles")` lekho, tokhon Spark bujhe jay — "ami ekta folder-ke dekhte thakbo, notun file elei anbo."

```python
spark.readStream \
    .format("cloudFiles") \
    .option("cloudFiles.format", "csv") \
    .load(LANDING_PATH)
```

**`readStream`** mane "data asbe, ami opekkha korbo" — ekbar-er read noy, cholte thaka read. **`cloudFiles.format = "csv"`** mane folder-e je file asbe, segulo CSV hobe. JSON hole `"json"`, Parquet hole `"parquet"` bosate hobe.

### 2. Checkpoint — kon file hoyeche, seta mone rakha

Auto Loader ekta diary rakhe — seta ke bole **checkpoint**. **Checkpoint** mane "ekta chhoto hisab-er khata", jekhane lekha thake kon file already process hoyeche, ar kotha obdhi kaj egiyeche.

```python
.option("checkpointLocation", CHECKPOINT)
```

Checkpoint-er karone:

- **Kono file miss hoy na** — file elo, Auto Loader seta process kore checkpoint-e likhe dilo "ei file-ta hoye geche".
- **Kono file du-bar dhoke na** — job-ta bondho kore abar chalaleo, checkpoint dekhe Auto Loader bujhe jay kon file already hoyeche.
- **Majhkhane job bondho holeo bhoy nei** — abar chalale checkpoint theke suru hobe, shuru theke noy.

### 3. Schema — file-er akriti, ar seta bodle gele ki hobe

File-er vitore ki ki column ache, kon column-er ki type (number, na text, na date) — seta ke bole **schema**. **Schema** mane "file-er akriti" — kon column-e ki thakbe, tar naksha.

Auto Loader prothom file dekhe schema-ta bujhe ney — **schema inference** mane "file dekhe nije-i bujhe neoa kon column ki type-er". Ar sei schema-ta checkpoint-er pashe alada kore save kore rakhe:

```python
.option("cloudFiles.schemaLocation", f"{CHECKPOINT}/schema")
```

Kintu jodi pore notun file-e ekta notun column ese jay? Tokhon Auto Loader ki korbe — code bhenge felbe? Na. Auto Loader-er ekta niyom ache — **schema evolution**. **Schema evolution** mane "schema bodle gele seta mene neoa" — notun column ele seta table-e add hoye jay, purono data nosto hoy na. Eta-i Auto Loader-er sob theke boro subidha — haate kora code-e eta korte gele onek jhamela hoto.

Repo-r example-e `bronze_ingest.py`-te ei line-ta ache:

```python
.option("cloudFiles.inferColumnTypes", "true")
```

Eta mane "column-er type nije-i guess koro" — jemon `quantity`-ke number hisabe, `order_date`-ke date hisabe chinte pao.

## Puro code-ta ekbar dekhe nao

Repo-r `04-etl-medallion/bronze_ingest.py` — ei file-tai Concept 13-er Bronze layer-er kaj kore:

```python
(
    spark.readStream
    .format("cloudFiles")                                   # Auto Loader
    .option("cloudFiles.format", "csv")                     # file CSV hobe
    .option("cloudFiles.inferColumnTypes", "true")          # type nije bujhe nebe
    .option("header", "true")                               # prothom line column-er naam
    .option("cloudFiles.schemaLocation", f"{CHECKPOINT}/schema")
    .load(LANDING_PATH)                                     # landing folder
    .writeStream
    .format("delta")                                        # Bronze table Delta
    .option("checkpointLocation", CHECKPOINT)               # diary — kon file hoyeche
    .trigger(availableNow=True)                             # ja ache sob kore theme jao
    .toTable(f"{CATALOG}.{SCHEMA}.bronze_orders")           # Bronze table
)
```

**`trigger(availableNow=True)`** mane "ekhon folder-e ja file ache, sob process kore theme jao" — chaliye rekhe deoa noy. Concept 13-eo eta dekhecho. Jodi tumi chao Auto Loader sob somoy cholte thakuk — notun file elei sathe sathe process koruk — tahole `.trigger(availableNow=True)`-er bodle trigger-ta na dilei hobe, ba `.trigger(processingTime="5 minutes")` dile prottek 5 minute por por check korbe.

## Chhoto example nije bhebe dekho

Bhabo landing folder-e (`/Volumes/main/default/landing/`) ekhon duto file ache:

- `orders_2026-12-16.csv` — 100-ta row
- `orders_2026-12-17.csv` — 120-ta row

Tumi `bronze_ingest.py` chalale ki hobe?

1. Auto Loader folder-e giye dekhbe duto file ache — du-toi process korbe. `bronze_orders` table-e **220-ta row** jabe.
2. Checkpoint-e likhe rakhbe — "ei duto file hoye geche".
3. Ekhon tumi notun ekta file felle — `orders_2026-12-18.csv`, 90-ta row.
4. `bronze_ingest.py` abar chalale Auto Loader checkpoint dekhe bujhe jabe purono duto file already hoyeche — sudhu notun file-ta process korbe. Table-e ekhon **310-ta row** hobe. Du-bar dhoka hobe na, miss-o hobe na.

Ar jodi `orders_2026-12-18.csv`-e hothat ekta notun column ese jay — jemon `discount`? Schema evolution-er karone `bronze_orders` table-e `discount` column-ta nije-i add hoye jabe. Purono row-gulo-te `discount` khali (null) thakbe, notun row-gulo-te value thakbe. Code bhangbe na.

## Try it yourself

Notun notebook `14-auto-loader` kholo, ar `CATALOG`, `SCHEMA`, `LANDING_PATH` tomar workspace onujayi bosao:

1. Age repo-r `04-etl-medallion/bronze_ingest.py` file-ta puro pore nao — upore ki lekha ache, prottek option ki kore.
2. Landing folder-e (`/Volumes/main/default/landing/`) ekta chhoto `orders_day1.csv` rakho — 3-4-ta row.
3. `bronze_ingest.py` chalao, tarpor count dekho:
   ```sql
   SELECT COUNT(*) AS bronze_rows FROM default.bronze_orders;
   ```
   Tomar CSV-r sob row thakbe.
4. Ebar landing folder-e ar ekta file rakho — `orders_day2.csv`, 2-3-ta row. **Purono file-ta sorabe na.**
5. `bronze_ingest.py` abar chalao, ar count dekho:
   ```sql
   SELECT COUNT(*) AS bronze_rows FROM default.bronze_orders;
   ```
   Count sudhu notun file-er row diye barbe — purono row du-bar asbe na. Eta-i checkpoint-er kaj.
6. Ebar `orders_day3.csv`-e ekta notun column add koro — jemon `discount` — ar abar chalao. Table-e `discount` column-ta add hoyeche kina dekho:
   ```sql
   DESCRIBE default.bronze_orders;
   ```
   Eta-i schema evolution.

## Aajker shaar kotha

| Shobdo | Simple mane |
|---|---|
| Auto Loader (cloudFiles) | Folder-er dike takiye thaka tool — notun file ele nije-i dhore ney |
| Landing folder | Jekhane notun file ase — Auto Loader-er dak-baksho |
| Checkpoint | Hisab-er khata — kon file process hoyeche, seta mone rakha |
| Schema | File-er akriti — kon column-e ki type-er data thakbe |
| Schema inference | File dekhe nije-i bujhe neoa kon column ki type-er |
| Schema evolution | Notun column ele seta mene neoa — code na bhenge table-e add kora |
| readStream / writeStream | Data asbe ar jabe — ekbar-er noy, cholte thaka kaj |
| trigger(availableNow=True) | Ekhon ja file ache sob process kore theme jao |
| Delta table | Bronze layer-er table — kacha data jemon eseche temon rakha |

## Repo example

Bronze ingest-er puro code — Auto Loader, checkpoint, schema location, sob ek jaigay:

👉 https://github.com/deb888/databricks-learning-study/blob/main/04-etl-medallion/bronze_ingest.py

**Porer concept (15):** Bronze → Silver → Gold ETL pipeline — `run_pipeline.py` diye tin-te dhap ek sathe chalano, ar ki kore ekta pipeline-er bhul onno dhap-ke atke dey na.
