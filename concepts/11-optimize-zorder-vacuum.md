# Concept 11 — OPTIMIZE, ZORDER, VACUUM: table-ke fast kora ar purono file poriskar kora

**Aajker concept:** OPTIMIZE, ZORDER ar VACUUM — Delta table-ke jhatpat (fast) kora ar purono, ar dorkar nei emon file muche fela. Gotokal (Concept 10) shikhecho Time Travel-e purono version dekha jay — aaj dekhbo sei purono file-gulo ke muche, ar chhoto chhoto file-gulo ke guchiye, table-ta kibhabe fast kora jay.

---

## Somosya-ta ki? Chhoto chhoto onek file

Bhabo tumi protidin `orders_delta` table-e ektu ektu kore data append korcho — aaj 100-ta row, kal 50-ta row, porshu 200-ta row. Prottek append-e Delta ekta notun **file** banay. Ektu pore table-er moddhe hoye jay 100-ta chhoto chhoto file!

Query chalale Spark-ke prottek-ta file khule dekhte hoy — 100-ta file khola, 1-ta boro file kholar theke onek slow. Eta ke bole **small files problem** — chhoto file-er somosya. Joto beshi chhoto file, toto slow query.

**Ek line-e:** OPTIMIZE = onek chhoto file-ke guchiye boro file banano, jate query fast chole.

## Analogy: almari-r chhoto chhoto packet

Bhabo tomar almari-te chal ache — kintu 50-ta chhoto chhoto packet-e, ekhane-okhane chhorano. Ranna-r somoy chal khujte gele prottek packet khule dekhte hoy — onek somoy lage.

Ekdin tumi sob packet khule chal-gulo ekta boro dabba-te bhore nile. Ekhon chal khujte ek second-o lage na — ekta dabba khullei sob peye jao.

OPTIMIZE thik tai kore. Delta table-er onek chhoto file-ke guchiye koyekta boro file baniye dey. Data bodlay na — sudhu sajano hoy, jate pora fast hoy.

## OPTIMIZE ki kore?

Ekta command-ei kaj hoye jay:

```sql
OPTIMIZE main.default.orders_delta
```

**OPTIMIZE** mane "table-ta guchiye dao". Chalale Delta chhoto chhoto file-gulo ke jora lagiye boro file banabe. Row-gulo eki thakbe, sudhu file-er sonkha kome jabe — jemon 100-ta file theke 5-ta boro file.

Kobe chalabe? Jokhon onek bar append korecho, ba streaming theke data asche, tokhon majhe majhe OPTIMIZE chalano bhalo. Protidin chalate hoy na — jokhon file-er sonkha bere jay, tokhon.

## ZORDER: file-er bhetore data sajano

OPTIMIZE sudhu file guchay. Kintu file-er *bhetor*-er data kibhabe sajano ache, seta-o matter kore. Ekhane ase **ZORDER**.

Bhabo tomar order-er file-gulo-te order_date elomelo bhabe ache — 1 tarikh-er order, tarpor 15 tarikh, tarpor 3 tarikh. Tumi jodi query koro "1 tarikh theke 5 tarikh porjonto order dao", tahole Spark-ke prottek-ta file khule dekhte hobe — karon kon file-e kon tarikh ache, keu jane na.

Kintu jodi file-gulo **order_date onujayi sajano** thake — mane ekta file-e sudhu 1–5 tarikh, arekta file-e 6–10 tarikh — tahole Spark sudhu prothom file-ta khulbei, baki file-gulo chhutei debe na. Eta ke bole **data skipping** — dorkar nei emon file skip kora.

ZORDER diyei ei sajano-ta kora hoy:

```sql
OPTIMIZE main.default.orders_delta ZORDER BY (order_date)
```

**ZORDER BY (order_date)** mane "order_date onujayi data sajiye dao". Ekhon `WHERE order_date = '2026-12-01'` er moto query onek fast cholbe — Spark sudhu sei tarikh-er file-gulo khulbe.

Mone rakho:

- ZORDER sudhu ekta ba duto column-e kora jay — je column diye tumi sobcheye beshi filter koro (WHERE-e babohar koro), sei column-e koro.
- ZORDER-er pore abar notun data append hole, notun file-gulo sajano thakbe na — tai majhe majhe abar OPTIMIZE ZORDER chalate hoy.
- ZORDER na chalaleo OPTIMIZE chalano jay — kintu ZORDER thakle filter-er query aro fast hoy.

## VACUUM: purono file muche fela

Concept 10-e shikhecho, Time Travel-er jonno Delta purono version-er file rekhe dey. Kintu purono file rekhe dile disk (storage) bhore jay — ar purono file-gulo to ar dorkar nei, jodi tumi ar pichone fire jete na chao.

**VACUUM** mane "ar dorkar nei emon purono file muche dao". Jemon ghor jharu diye purono kagoj fele deoa.

```sql
VACUUM main.default.orders_delta
```

Chalale Delta sei file-gulo muche debe, jegulo ar kono version-e dorkar nei — mane jegulo 7 din-er purono. **7 din** holo default **retention** — **retention** mane "koto din purono file rekhe deoa hobe". 7 din-er kom purono file VACUUM muche na, jate Time Travel-er jonno 7 din porjonto pichone jaoa jay.

Mone rakho, khub dorkari kotha:

- VACUUM chalale 7 din-er purono version-er data ar fire paoa jabe na — Time Travel-er rasta bondho hoye jay. Tai VACUUM chalano-r age bhalo kore bhebe nao.
- Notun table-e (jekhane history 7 din-er kom) VACUUM chalale kichui muchbe na — eta normal, kono somosya na. Repo-r example-eo ei kotha-ta lekha ache.
- VACUUM sudhu file muche — ekhon-er data-te kono bodol hoy na.

## Tin-te command, ek sathe dekho

| Command | Ki kore | Everyday mane |
|---|---|---|
| `OPTIMIZE table` | Chhoto file guchiye boro file banay | Chhoto packet guchiye boro dabba |
| `OPTIMIZE table ZORDER BY (col)` | File guchay + column onujayi sajay | Dabba sajiye rakha, jate khujte subidha |
| `VACUUM table` | Purono, dorkar nei emon file muche | Ghor jharu diye purono kagoj fela |

## Chhoto example nije bhebe dekho

Bhabo `orders_delta` table-e 10 bar append korecho — prottek bar 100-ta kore row. Ekhon table-e ache 10-ta file, mot 1000 row.

Tumi query chalale: `SELECT * FROM orders_delta WHERE order_date = '2026-12-01'`. Spark-ke 10-ta file-i khulte hobe, karon kon file-e kon tarikh ache jana nei.

Ekhon tumi chalale:

```sql
OPTIMIZE default.orders_delta ZORDER BY (order_date)
```

Ekhon file hoye gelo 2-ta boro file, ar data order_date onujayi sajano. Abar oi query chalale Spark sudhu 1-ta file khulbe — karon 2026-12-01-er data sudhu oi file-ei ache. Query onek fast!

Tarpor tumi chalale:

```sql
VACUUM default.orders_delta
```

7 din-er purono, ar dorkar nei emon file muche gelo — storage khali holo. Kintu mone rakho, ekhon 7 din-er ager version-e ar fire jete parbe na.

## Try it yourself

Concept 09/10-er notebook-ta (baa notun notebook `11-optimize-vacuum`, SQL) kholo, ar `orders_delta` table-ta jodi na thake to age Concept 09-er step 2 chaliye banao. Tarpor:

1. Ekhon table-e koto-ta file ache dekho — file-er sonkha janar upay:
   ```sql
   DESCRIBE DETAIL default.orders_delta
   ```
   Output-e `numFiles` dekhte pabe — ekhon koto-ta file ache, seta mone rakho.
2. Abar koyekbar chhoto chhoto append koro (Concept 09-er step 4), jate file-er sonkha bare:
   ```sql
   -- prottek bar chalale ekta kore notun file toiri hobe
   INSERT INTO default.orders_delta SELECT * FROM default.orders_delta LIMIT 10
   ```
3. OPTIMIZE chalao, tarpor abar `DESCRIBE DETAIL` diye `numFiles` dekho — kome geche to?
   ```sql
   OPTIMIZE default.orders_delta ZORDER BY (order_date)
   ```
4. VACUUM chalao — notun table hole kichu muchbe na, setai normal:
   ```sql
   VACUUM default.orders_delta
   ```
5. History dekhe confirm koro — OPTIMIZE ar VACUUM dujoner-i entry ache kina:
   ```sql
   DESCRIBE HISTORY default.orders_delta
   ```

## Aajker shaar kotha

| Shobdo | Simple mane |
|---|---|
| OPTIMIZE | Onek chhoto file guchiye boro file banano, query fast korar jonno |
| Small files problem | Onek chhoto file thakle query slow hoye jaoa |
| ZORDER | Ekta column onujayi data sajano, jate filter-er query fast chole |
| Data skipping | Dorkar nei emon file na khulei baad deoa |
| VACUUM | Ar dorkar nei emon purono file muche fela |
| Retention | Koto din purono file rekhe deoa hobe (default 7 din) |
| DESCRIBE DETAIL | Table-er file-er sonkha, size er moto tothyo dekha |

## Repo example

Puro example SQL ekhane ache — OPTIMIZE ZORDER, VACUUM, ar (porer concept-er jonno) MERGE INTO:

👉 https://github.com/deb888/databricks-learning-study/blob/main/03-delta-lake/02_optimize_merge.sql

**Porer concept (12):** MERGE INTO / Upsert — purono row update kora ar notun row dhokano, ek sathe.
