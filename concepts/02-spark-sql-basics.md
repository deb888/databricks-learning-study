# Concept 02 — Spark SQL basics: SELECT, WHERE, GROUP BY

**Aajker concept:** SQL diye data-ke jiggesh kora — SELECT, WHERE, ar GROUP BY. Databricks-e SQL chalano holo sobcheye shohoj rasta data dekhte ar bujhte.

---

## SQL কী?

**SQL** (Structured Query Language) mane holo data-ke jiggesh korar bhasha. Tomar kache ekta boro table ache — jemon dokaner sob order-er list — ar tumi jiggesh korte chao: "mot koto taka sale holo?", "kon status-er order kotota?" SQL diye tumi ei jiggesh-gulo likhe uttor pete paro.

**Ek line-e:** SQL = data-ke proshno korar bhasha. Tumi proshno likhbe, Databricks uttor debe.

## Analogy: dokaner khata

Bhabo tomar ekta dokan ache, ar ekta boro khata-te sob order lekha ache — ke kinlo, koto kinlo, koto taka. Khata-ta khule khule haat diye hisab kora koster. SQL holo sei khata-r upor ekta smart hisab-rakha lok: tumi bolo "ei mashe mot sale koto?", se khata khule koyek second-e uttor debe.

Databricks-e tumi SQL likhte paro **notebook-er `%sql` cell-e**, ba **SQL Editor-e**. Duto jaigai eki jinish.

## SELECT — ki dekhte chao

`SELECT` mane holo "ei column-gulo amake dekhao". Jemon:

```sql
SELECT order_id, quantity, unit_price
FROM orders;
```

Ekhane `orders` holo table-er naam (order-er list), ar `SELECT` bolche kon column dekhte chao.

Shob column dekhte chaile `*` use koro:

```sql
SELECT * FROM orders;
```

**Mone rakho:** `SELECT` mane "dekhao", `FROM` mane "kon table theke".

## WHERE — filter kora, mane bechhe neoa

`WHERE` mane holo "shudhu sei row-gulo dao, jegulo ei shorot (condition) mene chole". Jemon, shudhu **completed** order dekhte chao:

```sql
SELECT * FROM orders
WHERE status = 'completed';
```

Ar jodi boro order dekhte chao — jemon quantity 5-er beshi:

```sql
SELECT * FROM orders
WHERE quantity > 5;
```

**Analogy:** WHERE holo chaluni (sieve) — khata-r sob row-er moddhe theke shudhu jegulo dorkar segulo bechhe neoa.

## GROUP BY — group kore hisab

`GROUP BY` mane holo "ek rokom jinis-gulo ke ek dol-e sajao, tarpor prottek dol-er hisab dao". Jemon, prottek status-er kotota order ache:

```sql
SELECT status, COUNT(*) AS n
FROM orders
GROUP BY status;
```

Ekhane `COUNT(*)` mane holo "kotota row ache gono". Prottek status (completed, pending, cancelled) er jonno alada kore gonona hobe.

Mot revenue (sale-er taka) ber korte chaile `SUM` use koro:

```sql
SELECT status, COUNT(*) AS n, ROUND(SUM(quantity * unit_price), 2) AS revenue
FROM orders
GROUP BY status
ORDER BY revenue DESC;
```

- `SUM(quantity * unit_price)` — prottek order-er taka (quantity × daam) jog kore
- `ROUND(..., 2)` — doshomik-er por 2 ghor rakhe, jemon 1234.56
- `ORDER BY revenue DESC` — boro revenue age, choto pore — sajano
- `AS revenue` — column-er ekta sundor naam deoa (alias — mane, dake naam)

**Analogy:** GROUP BY holo khata-r order-gulo ke alada alada thole-te (bag) sajano — ek thole-te completed, ek thole-te pending — tarpor prottek thole alada kore gona.

## ORDER BY ar LIMIT — sajano ar kom neoa

- `ORDER BY amount DESC` — boro theke choto sajao (DESC mane descending, upor theke niche)
- `ORDER BY amount ASC` — choto theke boro sajao
- `LIMIT 3` — shudhu prothom 3-ta row dao, baki lagbe na

```sql
SELECT order_id, customer_id, quantity * unit_price AS amount
FROM orders
ORDER BY amount DESC
LIMIT 3;
```

Eta holo "sobcheye boro 3-ta order amake dekhao".

## Tiny example — repo-r file theke

Repo-r example file-e prothome CSV file theke ekta table banano hoy:

```sql
CREATE OR REPLACE TEMP VIEW orders AS
SELECT * FROM csv.`/Volumes/main/default/landing/orders.csv`
USING csv OPTIONS (header 'true', inferSchema 'true');
```

- `CREATE OR REPLACE TEMP VIEW orders` — "orders" naame ekta asthayi (temporary) table banao. TEMP mane notebook bondho hole eta chole jabe — kichu save hobe na, tai nishchinte experiment kora jay.
- `header 'true'` — CSV-r prothom line holo column-er naam
- `inferSchema 'true'` — Databricks nijei bujhbe kon column number, kon-ta text

Tarpor ei duto jiggesh:

```sql
-- Mot kotota order, ar mot revenue koto?
SELECT COUNT(*) AS order_count, SUM(quantity * unit_price) AS total_revenue
FROM orders;
```

Ar desh onujayi revenue:

```sql
SELECT c.country, COUNT(*) AS orders, ROUND(SUM(o.quantity * o.unit_price), 2) AS revenue
FROM orders o
JOIN customers c ON o.customer_id = c.customer_id
GROUP BY c.country
ORDER BY revenue DESC;
```

Ekhane `JOIN` mane holo duto table jora (orders ar customers) — customer_id miliye. JOIN niye details-e shikhbo Concept 05-e.

## Try it yourself

1. Databricks workspace-e giye **Create → Notebook** koro, naam dao `02-spark-sql`, language **SQL** rakho. (Notebook-e `%sql` cell-o use korte paro.)
2. Repo-r `data/orders.csv` file-ta workspace-e upload koro — **Catalog → Upload** ba notebook-e file upload.
3. Example file-er prothom `CREATE OR REPLACE TEMP VIEW` line-ta chalao — `orders` table ready.
4. Ei tinto query ek ek kore chalao, ar output dekho:
   ```sql
   SELECT * FROM orders LIMIT 5;
   SELECT COUNT(*) AS order_count FROM orders;
   SELECT status, COUNT(*) AS n FROM orders GROUP BY status;
   ```
5. Nije ekta jiggesh likho: jemon, `quantity > 2` emon order kotota? (`WHERE` use kore dekho.)
6. Bonus: `ORDER BY` ar `LIMIT` diye sobcheye boro 3-ta order ber koro.

## Aajker shaar kotha

| Shobdo | Simple mane |
|---|---|
| SQL | Data-ke jiggesh korar bhasha |
| SELECT | Kon column dekhte chao |
| FROM | Kon table theke |
| WHERE | Shorot diye row bechhe neoa (filter) |
| GROUP BY | Ek rokom row-gulo ke dol-e sajiye hisab |
| COUNT(*) / SUM() | Gona / jog kora (aggregation — mane, onek row-er ekta hisab) |
| ORDER BY / LIMIT | Sajano / shudhu kotota row chai |
| TEMP VIEW | Asthayi table — experiment-er jonno, kichu save hoy na |

## Repo example

Puro example SQL ekhane ache — khule dekho, line by line pore dekho:

👉 https://github.com/deb888/databricks-learning-study/blob/main/01-foundations/02_spark_sql_basics.sql

**Porer concept (03):** DataFrame কী? — Python diye data niye kaaj kora.
