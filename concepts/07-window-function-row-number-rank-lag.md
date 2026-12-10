# Concept 07 — Window Function (row_number, rank, lag)

**Aajker concept:** Window Function — doler bhetore thekei prottek row-er pashe ekta hisab bosano. Kalke aggregation-e onek row mile ekta row hoye gechilo, aajke row-gulo thakbe, shudhu pashe notun hisab jog hobe.

---

## Window Function ki?

**Window** mane janala. **Window Function** mane holo: prottek row-er jonno tar ashepasher kichu row-er dike takiye ekta hisab ber kora — jemon "ei customer-er order-gulor moddhe eta koto number boro?", ba "ager order-er dam koto chilo?"

**Ek line-e:** Window Function = row na hariye, doler bhetore hisab.

## Analogy: class-er rank list

Bhabo ekta class-e 30 jon student ache. Teacher prottek student-er pashe likhe dilen se class-e koto number — 1st, 2nd, 3rd.

Kheyal koro: student-ra keu baad jayni. 30 jon-i ache, shudhu protteker pashe ekta notun tothyo jog hoyeche — tar rank.

Etai window function-er kaaj. Ar **groupBy**-r sathe parthokko ekhanei:

| | groupBy + agg | Window Function |
|---|---|---|
| Row ki hoy? | Onek row mile dol-proti ekta row hoy | Sob row-i theke jay |
| Result | Doler sarsongkhep | Prottek row-er pashe notun column |

## Window banano: partitionBy ar orderBy

Window function chalate age bolte hoy kon row-gulo niye hisab hobe. Ei niyom-take bole **window definition** — mane hisab-er janala-ta koto boro hobe ar kivabe sajano thakbe.

Repo-r code-e duto window banano hoyeche:

```python
w_customer = Window.partitionBy("customer_id").orderBy(F.col("amount").desc())
w_running = Window.partitionBy("customer_id").orderBy("order_date").rowsBetween(Window.unboundedPreceding, Window.currentRow)
```

Line by line:

1. **`Window.partitionBy("customer_id")`** — row-gulo-ke customer onujayi dol-e bhag koro. **Partition** mane bhag kora. Eta groupBy-r motoi dol banay, kintu row-gulo-ke ekta row-te chapiye dey na.
2. **`.orderBy(F.col("amount").desc())`** — prottek doler bhetore amount boro theke chhoto sajao. **desc** mane descending, boro theke chhoto.
3. **`w_running`** — ekhane doler bhetore order_date onujayi sajano, ar `.rowsBetween(Window.unboundedPreceding, Window.currentRow)` mane: hisab-er janala hobe doler ekdom prothom row theke bortoman row porjonto. **unboundedPreceding** mane "shuru theke", **currentRow** mane "ei row porjonto".

## Repo-r example: rank ar running total

```python
ranked = enriched.withColumn("rank_in_customer", F.row_number().over(w_customer)) \
                 .withColumn("running_total", F.sum("amount").over(w_running))
ranked.orderBy("customer_id", "order_date").show(10)
```

1. **`F.row_number().over(w_customer)`** — prottek customer-er dol-e amount onujayi 1, 2, 3 kore number dao. **row_number** mane sarir number. `.over(...)` diye bola hoy kon window-r upor hisab-ta cholbe.
2. **`F.sum("amount").over(w_running)`** — prothom row theke ei row porjonto amount jog korte thako. Etake bole **running total** — mane cholti jogfol, jemon bank khata-te prottek lenden-er por balance bare.
3. Result-e prottek order-er pashe duto notun column: `rank_in_customer` ar `running_total`.

**Ekta chhoto kheyal:** repo-r code-e `enriched` bananor somoy `.select(...)`-e `customer_id` rakha hoyni, kintu window-te `partitionBy("customer_id")` lagche. Tai code-ta chalate gele select-e `"customer_id"` jog kore nite hobe, nahole error asbe. Code porar somoy ei chhoto jinish-gulo dhora-i asol dokkhota.

## Chhoto example nije bhebe dekho

Customer C001-er 3-ta order ache:

| order_id | order_date | amount |
|---|---|---|
| O1001 | 2026-11-01 | 99.98 |
| O1003 | 2026-11-03 | 59.97 |
| O1009 | 2026-11-09 | 129.00 |

`row_number` amount boro theke chhoto sajiye number debe: O1009 pabe 1, O1001 pabe 2, O1003 pabe 3.

`running_total` date onujayi jog kore jabe: O1001-e 99.98, O1003-e 99.98 + 59.97 = 159.95, O1009-e 159.95 + 129.00 = 288.95.

3-ta row chilo, 3-ta row-i roilo — shudhu pashe hisab jog holo.

## row_number, rank ar lag — parthokko ki?

| Function | Kaaj |
|---|---|
| `row_number()` | Prottek row-ke alada number 1, 2, 3... Dui row-er amount soman holeo number alada hobe |
| `rank()` | Soman amount hole soman rank. Jemon dujon 1st hole porer jon 3rd — 2 number-ta baad jay |
| `lag("amount")` | Ager row-er amount ene deoa. Prothom row-er age keu nei, tai sekhane `null` (khali) ashe |

**lag** diye jemon ber kora jay "ager order-er theke ebar koto beshi kinlo" — `amount - lag("amount")`. C001-er khetre O1003-er lag hobe 99.98, O1009-er lag hobe 59.97.

## Try it yourself

1. Databricks workspace-e **Create → Notebook** koro, naam dao `07-window-function`, language **Python** rakho.
2. Orders DataFrame banao ar amount column jog koro:
   ```python
   from pyspark.sql import functions as F
   from pyspark.sql.window import Window
   orders = spark.read.option("header", True).option("inferSchema", True).csv("/Volumes/main/default/landing/orders.csv")
   orders = orders.withColumn("amount", F.col("quantity") * F.col("unit_price"))
   ```
3. Window baniye rank ar running total ber koro:
   ```python
   w_customer = Window.partitionBy("customer_id").orderBy(F.col("amount").desc())
   w_running = Window.partitionBy("customer_id").orderBy("order_date").rowsBetween(Window.unboundedPreceding, Window.currentRow)
   ranked = orders.withColumn("rank_in_customer", F.row_number().over(w_customer)) \
                  .withColumn("running_total", F.sum("amount").over(w_running))
   ranked.orderBy("customer_id", "order_date").show(10)
   ```
4. C001-er 3-ta row miliye dekho uporer hisab-er sathe mile kina.
5. Bonus: `F.lag("amount").over(Window.partitionBy("customer_id").orderBy("order_date"))` diye `prev_amount` column banao, ar dekho prottek customer-er prothom row-te `null` ashe kina.

## Aajker shaar kotha

| Shobdo | Simple mane |
|---|---|
| Window Function | Row na hariye doler bhetore hisab |
| partitionBy | Row-gulo-ke dol-e bhag kora (row theke jay) |
| orderBy | Doler bhetore sajano |
| over | Kon window-r upor hisab cholbe, seta bola |
| row_number | Prottek row-ke alada 1, 2, 3 number |
| rank | Soman hole soman rank, porer number baad jay |
| lag | Ager row-er man ene deoa |
| running total | Cholti jogfol — prothom theke ei row porjonto jog |

## Repo example

Puro example code ekhane ache — "Window functions" ongsho-ta khule line by line pore dekho:

👉 https://github.com/deb888/databricks-learning-study/blob/main/02-pyspark-basics/02_transformations_joins.py

**Porer concept (08):** UDF — nijer banano Python function DataFrame-er column-e chalano.
