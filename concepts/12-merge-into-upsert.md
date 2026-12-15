# Concept 12 — MERGE INTO / Upsert: purono row update kora ar notun row dhokano, ek sathe

**Aajker concept:** MERGE INTO — mane **upsert**. **Upsert** mane "update + insert, ek sathe". Purono row thakle take update kora, ar notun row hole take dhukiye deoa — ekta command-ei du-to kaj hoye jay. Gotokal (Concept 11) shikhecho table-ke guchiye fast korte — aaj dekhbo protidin notun data ele table-ta kibhabe thik-thak update rakha jay.

---

## Somosya-ta ki? Protidin notun data ase

Bhabo tomar `orders_delta` table-e order-er data ache. Protidin notun ekta file ase — `orders_new.csv` — jekhane duto dhoroner row thake:

1. **Purono order, kintu bodle geche** — jemon order 101-er status age chilo "placed", ekhon hoye geche "shipped". Eta ke update korte hobe.
2. **Ekdom notun order** — jemon order 205, ja age table-e chilo-i na. Eta ke insert korte hobe.

Na bujhe jodi tumi sudhu `INSERT` koro, tahole purono order 101 table-e du-bar hoye jabe — ekbar "placed", ekbar "shipped". Ar jodi sudhu `UPDATE` koro, tahole notun order 205 table-e asbei na.

**Ek line-e:** MERGE INTO = notun data-r sathe purono table miliye dekha, mile gele update, na mille insert.

## Analogy: dokan-er khata update kora

Bhabo tomar ekta dokan ache, ar ekta khata-te prottek customer-er naam ar baki (due) taka lekha ache.

Protidin sokale ekta chirkut ase — "Rahul 500 taka dilo, ar notun customer Priya 200 taka-r jinish nilo".

Tumi khata khule dekho:

- **Rahul-er naam khata-te ache** — tai tar baki-r ghor-ta update kore dao (500 taka komiye dao). Notun kore Rahul-er naam ar ekbar lekho na — tahole khata-te Rahul du-bar hoye jabe.
- **Priya-r naam khata-te nei** — tai khata-te ekta notun line likhe dao.

MERGE INTO thik ei kaj-ta-i kore — notun chirkut (source) ar purono khata (target) miliye dekhe, thik jaygay update ar insert kore dey.

## MERGE INTO ki kore?

Repo-r example-e (niche link) puro SQL-ta ache. Main ongsho-ta dekho:

```sql
MERGE INTO main.default.orders_delta AS target
USING (SELECT * FROM csv.`/Volumes/main/default/landing/orders_new.csv`
       USING csv OPTIONS (header 'true', inferSchema 'true')) AS source
ON target.order_id = source.order_id
WHEN MATCHED THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;
```

Ekhane ki ki hochhe, ek ek kore:

- **MERGE INTO ... AS target** — je table-ta update korte chao, seta holo **target** (lokkho). Ekhane `orders_delta`.
- **USING ... AS source** — notun data kotha theke asche, seta holo **source**. Ekhane ekta CSV file, `orders_new.csv`. **Source** mane "data-r utso".
- **ON target.order_id = source.order_id** — kibhabe milabe? `order_id` diye milano hobe — jemon khata-te naam diye milano. Eta ke bole **match condition** — **match** mane "mile jaoa".
- **WHEN MATCHED THEN UPDATE SET \*** — jodi order_id mile jay (mane row-ta age thekei ache), tahole notun data diye purono row-ta update kore dao. `SET *` mane "sob column notun value diye bodle dao".
- **WHEN NOT MATCHED THEN INSERT \*** — jodi order_id na mile (mane ekdom notun order), tahole puro row-ta table-e dhukiye dao. `INSERT *` mane "sob column soho notun row banao".

Mone rakho:

- MERGE INTO sudhu **Delta table**-ei chole — sadharon CSV ba Parquet table-e chole na. Tai age Concept 09-er moto Delta table banate hoy.
- `ON`-er condition-ta thik hote hobe — `order_id` er moto unique (ekmatro) column diye milate hoy. Na hole bhul row update hoye jabe.
- MERGE INTO ekta **atomic** kaj — **atomic** mane "hoy puro-ta hobe, na hoy kichui hobe na". Majhkhane theme gele table adha-update hoye thakbe na.

## UPDATE ar INSERT alada kore korle ki somosya?

Tumi chaile duto command-e kaj-ta korte paro:

```sql
UPDATE orders_delta SET status = 'shipped' WHERE order_id = 101;
INSERT INTO orders_delta VALUES (205, ...);
```

Kintu notun file-e jodi 1000-ta row thake, tahole konta update hobe ar konta insert hobe — seta age theke jante parbe na. Prottek row-er jonno alada kore check korte hobe. MERGE INTO sei check-ta nije-i kore dey — ekta command, sob row-er jonno.

Aro ekta boro karon — MERGE INTO **ekbar-e** chole, tai majhkhane onno keu table bodle dileo gondogol hoy na. Duto alada command chalale, majhkhane keu data bodle dite pare.

## Chhoto example nije bhebe dekho

Bhabo `orders_delta` table-e ekhon ache:

| order_id | status |
|---|---|
| 101 | placed |
| 102 | placed |

Notun file `orders_new.csv`-e ache:

| order_id | status |
|---|---|
| 101 | shipped |
| 103 | placed |

MERGE chalale ki hobe?

- **101 mile geche** (target-e ache) — tai update hobe: status `placed` theke `shipped` hoye jabe.
- **103 mile ni** (target-e nei) — tai insert hobe: table-e notun row asbe.

MERGE-er pore table:

| order_id | status |
|---|---|
| 101 | shipped |
| 102 | placed |
| 103 | placed |

Row-er sonkha 2 theke 3 holo — 101 du-bar hoy ni, ar 103 baad-o pore ni. Etai upsert-er asol kaj.

## Try it yourself

Notun notebook `12-merge-upsert` (SQL) kholo, ar `orders_delta` table-ta jodi na thake to age Concept 09-er step 2 chaliye banao. Tarpor:

1. Age table-e ki ache dekhe nao — koto-ta row, ar kon kon `order_id` ache:
   ```sql
   SELECT order_id, status FROM default.orders_delta ORDER BY order_id;
   ```
2. Ekta chhoto notun CSV banao — ekta purono `order_id` (status bodle) ar ekta notun `order_id` diye. Volume ba landing folder-e rakho, jemon `/Volumes/main/default/landing/orders_new.csv`. (Volume mane Databricks-er file rakhar jayga — Concept 01-e dekhecho.)
3. Repo-r example-er MERGE command-ta chalao — tomar file-er path ar table-er naam miliye:
   ```sql
   MERGE INTO main.default.orders_delta AS target
   USING (SELECT * FROM csv.`/Volumes/main/default/landing/orders_new.csv`
          USING csv OPTIONS (header 'true', inferSchema 'true')) AS source
   ON target.order_id = source.order_id
   WHEN MATCHED THEN UPDATE SET *
   WHEN NOT MATCHED THEN INSERT *;
   ```
4. Result check koro — row-er sonkha barlo kina, ar purono order-er status bodleche kina:
   ```sql
   SELECT COUNT(*) AS rows_after_merge FROM default.orders_delta;
   DESCRIBE HISTORY default.orders_delta;
   ```
   `DESCRIBE HISTORY` mane table-er itihas dekha — MERGE-er ekta entry thakbe, jekhane lekha thakbe koto-ta row update holo ar koto-ta insert holo. (Concept 10-e Time Travel-e history dekha shikhecho.)
5. Abar step 1-er query chaliye dekho — purono order-er status bodleche to? Notun order eseche to?

## Aajker shaar kotha

| Shobdo | Simple mane |
|---|---|
| Upsert | Update + insert, ek sathe |
| MERGE INTO | Notun data-r sathe purono table miliye update ar insert korar command |
| Target | Je table-ta update korte chao |
| Source | Notun data kotha theke asche (file ba table) |
| Match condition | Kibhabe milabe — `ON` diye lekha, jemon `order_id` |
| WHEN MATCHED | Row mile gele ki korbe — sadharonoto UPDATE |
| WHEN NOT MATCHED | Row na mille ki korbe — sadharonoto INSERT |
| Atomic | Hoy puro-ta hobe, na hoy kichui hobe na |

## Repo example

Puro example SQL ekhane ache — OPTIMIZE, VACUUM, ar MERGE INTO, ek-i file-e:

👉 https://github.com/deb888/databricks-learning-study/blob/main/03-delta-lake/02_optimize_merge.sql

**Porer concept (13):** Medallion Architecture (Bronze / Silver / Gold) — data-ke tin-te dhap-e sajano, kacha theke ready porjonto.
