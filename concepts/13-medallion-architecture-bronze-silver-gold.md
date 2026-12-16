# Concept 13 — Medallion Architecture: Bronze, Silver, Gold — data-ke tin-te dhap-e sajano, kacha theke ready porjonto

**Aajker concept:** **Medallion Architecture** — mane data-ke tin-te layer-e sajano: **Bronze**, **Silver**, ar **Gold**. Kacha data jemon eseche temon rakha, tarpor porishkar kora, tarpor business-er kajer moto ready kora. Gotokal (Concept 12) shikhecho ekta table kibhabe update rakha jay — aaj dekhbo puro pipeline-ta kibhabe sajano hoy, jate data kono din hariye na jay ar dashboard-e sob somoy thik number ase.

---

## Somosya-ta ki? Ekta table-e sob kichu korle gondogol hoy

Bhabo tomar kache protidin order-er CSV file ase. Tumi jodi ekta-i table-e sob kaj koro — file dhokano, bhul row fela, total hisab kora — tahole ki hobe?

- File-e ekta bhul row thakle tumi seta fele dile — kintu pore jodi keu jigges kore "asol file-e ki chilo?", tomar kache ar kono proman thakbe na.
- Dashboard-er jonno total hisab korte giye tumi jodi asol row bodle dao, tahole pore ar thik kore hisab kora jabe na.
- Keu jodi bhul kore table-ta overwrite kore dey, sob data sesh.

**Ek line-e:** Medallion Architecture = data-ke tin-te alada dhap-e rakha — kacha (Bronze), porishkar (Silver), ar ready (Gold) — jate prottek dhap-er kaj alada thake ar kono dhap-er bhul onno dhap-ke nosto na kore.

## Analogy: ranna-ghor-er tin-te dhap

Bhabo tumi biryani ranna korcho:

- **Bronze — bazar theke ana kacha jinish.** Chal, mangsho, mosla — jemon kine enecho, temon-i rakha. Dhowa hoy ni, kata hoy ni. Kacha jinish kokhono fele debe na — karon pore jodi ranna kharap hoy, tumi dekhte parbe asol jinish-ta kemon chilo.
- **Silver — dhoya, kata, ready kora.** Chal dhoya holo, mangsho kata holo, kharap tukro fele deoa holo. Ekhon jinish-gulo ranna-r jonno toiri — kintu ekhono ranna hoy ni.
- **Gold — ranna kora khabar, poribeshon-er jonno ready.** Biryani toiri, plate-e sajano. Eta-i khawar table-e jay — keu ranna-ghor-e giye kacha mangsho khay na.

Data-r khetreo thik tai: **Bronze** holo kacha data, **Silver** holo porishkar data, **Gold** holo dashboard ar report-er jonno ready hisab.

## Tin-te layer, ek ek kore

### Bronze — kacha data, jemon eseche temon

Bronze holo prothom dhap. File jemon eseche — CSV hok, JSON hok — kono bodol na kore Delta table-e dhukiye rakha hoy.

- **Kokhono edit kora hoy na.** Bronze holo tomar **audit trail** — **audit trail** mane "asol proman", jekhane dekha jay data prothome kemon chilo.
- Repo-r example-e `bronze_ingest.py` **Auto Loader** diye kaj-ta kore — **Auto Loader** mane Databricks-er ekta tool ja landing folder-e notun file ele nije-i dhore ney ar table-e dhukiye dey. (Concept 14-e Auto Loader niye bistarito dekhbo.)
- Notun file ele sudhu seta-i process hoy — purono file ar ekbar dhoka hoy na.

```python
spark.readStream \
    .format("cloudFiles") \          # Auto Loader
    .option("cloudFiles.format", "csv") \
    .load(LANDING_PATH) \
    .writeStream \
    .format("delta") \
    .trigger(availableNow=True) \    # ja ache sob process kore theme jabe
    .toTable("main.default.bronze_orders")
```

**trigger(availableNow=True)** mane "ekhon ja file ache, sob process kore theme jao" — chaliye rekhe deoa noy, ekbar-er batch-er moto.

### Silver — porishkar, bishwas-jogyo data

Silver holo dwitiyo dhap. Bronze theke data niye porishkar kora hoy:

- **Bhul row bad deoa** — jemon quantity negative, ba status ajob kichu.
- **Type thik kora** — jemon `order_date`-ke asol date-e bodlano.
- **Duplicate sorano** — ek-i `order_id` du-bar thakle latest-ta rakha. (Concept 07-er window function diye eta kora hoy — `row_number` diye prottek order-er latest row-ta rakha.)
- **Hisab kora column** — jemon `amount = quantity × unit_price`.

Repo-r example-e `silver_clean.py` ei kaj-ta kore, ar `transforms.py`-te chhoto chhoto pure-Python function ache — jemon status-ta thik kora (`normalize_status`) ar amount hisab kora (`compute_amount`).

**Ek line-e:** Silver holo sei layer ja analyst-ra bishwas kore — karon ekhane data porishkar, ekta business key-er jonno ekta-i row.

### Gold — business-er hisab, dashboard-er jonno ready

Gold holo sesh dhap. Silver theke chhoto chhoto hisab banano hoy, ja dashboard sorasori pore:

- Desh onujayi revenue — kon desh theke koto taka elo.
- Din onujayi revenue — protidin koto order, koto taka.

Repo-r example-e `gold_aggregate.py` duto gold table banay: `gold_revenue_by_country` ar `gold_revenue_daily`. Gold table chhoto ar fast hoy — karon dashboard-ke koti koti row gunte hoy na, hisab age thekei kora thake.

Gold table jekono somoy Silver theke abar banano jay — tai Gold-e bhul hole kono bhoy nei, abar baniye nao.

## Chhoto example nije bhebe dekho

Bhabo landing folder-e ekta file elo, `orders.csv`:

| order_id | customer_id | quantity | unit_price | status | order_date |
|---|---|---|---|---|---|
| 101 | 1 | 2 | 500 | PLACED | 2026-12-16 |
| 102 | 2 | -1 | 300 | placed | 2026-12-16 |
| 101 | 1 | 2 | 500 | placed | 2026-12-16 |

Tin-te dhap-er pore ki hobe?

- **Bronze (`bronze_orders`):** tin-te row-i thakbe, jemon eseche — 101 du-bar, 102-er quantity -1 soho. Kichu bodlano hobe na.
- **Silver (`silver_orders`):** 102 bad jabe (quantity negative — bhul row), 101-er duplicate sorbe (latest-ta thakbe), status `PLACED` theke `placed` hobe, ar `amount = 2 × 500 = 1000` hisab hobe. Seshe ekta-i row: 101, amount 1000.
- **Gold (`gold_revenue_daily`):** ekta-i row: 2026-12-16, orders 1, revenue 1000. Dashboard-e ei number-tai dekhabe.

Dekho — Bronze-e sob ache (proman), Silver-e porishkar data ache (bishwas), Gold-e ready hisab ache (dashboard). Prottek dhap-er kaj alada.

## Tin-te layer-er niyom, mone rakhar moto

| Layer | Ki rakha hoy | Kokhono ki kora hoy na? |
|---|---|---|
| Bronze | Kacha data, jemon eseche | Edit ba delete kora hoy na — eta audit trail |
| Silver | Porishkar, dedupe kora data | Dashboard sorasori Silver pore na — Gold-er kaj seta |
| Gold | Business hisab, aggregate | Gold theke asol data khonja hoy na — dorkar hole Silver-e jao |

Ar ekta kotha — data sudhu ek dike jay: **Bronze → Silver → Gold**. Gold theke kokhono Bronze-e ferot jaoa hoy na. Repo-r `run_pipeline.py` ei tin-te dhap ek-er por ek chaliye dey — age bronze, tarpor silver, tarpor gold.

## Try it yourself

Notun notebook `13-medallion` kholo, ar `CATALOG`, `SCHEMA`, `LANDING_PATH` tomar workspace onujayi bosao:

1. Age repo-r `04-etl-medallion/` folder-er file-gulo dekhe nao — `bronze_ingest.py`, `silver_clean.py`, `gold_aggregate.py`, `run_pipeline.py`. Prottek file-er upore ki lekha ache, pore dekho.
2. Landing folder-e (`/Volumes/main/default/landing/`) ekta chhoto `orders.csv` rakho — 3-4-ta row, tar moddhe ekta bhul row (jemon negative quantity) ar ekta duplicate `order_id` rekho.
3. `bronze_ingest.py` chalao, tarpor count dekho:
   ```sql
   SELECT COUNT(*) AS bronze_rows FROM default.bronze_orders;
   ```
   Tomar CSV-r sob row thakbe — bhul row soho.
4. `silver_clean.py` chalao, tarpor count ar data dekho:
   ```sql
   SELECT * FROM default.silver_orders ORDER BY order_id;
   ```
   Bhul row geche kina, duplicate soreche kina, `amount` hisab hoyeche kina — dekhe nao.
5. `gold_aggregate.py` chalao, tarpor dashboard-er moto hisab dekho:
   ```sql
   SELECT * FROM default.gold_revenue_daily ORDER BY order_date;
   ```
6. Shortcut chaile `run_pipeline.py` chalao — tin-te dhap ek sathe cholbe.

## Aajker shaar kotha

| Shobdo | Simple mane |
|---|---|
| Medallion Architecture | Data-ke Bronze, Silver, Gold — tin-te dhap-e sajano |
| Bronze | Kacha data, jemon eseche — kokhono edit kora hoy na |
| Silver | Porishkar, dedupe kora data — analyst-ra ei layer-ke bishwas kore |
| Gold | Business hisab (aggregate), dashboard-er jonno ready |
| Audit trail | Asol proman — data prothome kemon chilo, seta dekhar jayga |
| Auto Loader | Notun file ele nije-i dhore niye table-e dhokano (Concept 14-e bistarito) |
| ETL | Extract, Transform, Load — data ana, bodlano, ar table-e rakha |
| Aggregate | Onek row miliye ekta hisab — jemon total revenue, average |

## Repo example

Puro pipeline-ta ekhane ache — Bronze, Silver, Gold, tin-te notebook, ar `run_pipeline.py` diye ek sathe chalano:

👉 https://github.com/deb888/databricks-learning-study/blob/main/04-etl-medallion/README.md

**Porer concept (14):** Auto Loader — notun file ele nije-i dhore niye Bronze-e dhokano, ar checkpoint diye ki kore mone rakhe kon file process hoyeche.
