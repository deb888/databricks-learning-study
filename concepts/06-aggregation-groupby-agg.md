# Concept 06 — Aggregation (groupBy, agg)

**Aajker concept:** Aggregation — onek row-ke dol bedhe, prottek doler jonno ekta hisab ber kora. Kalke join diye table jora diyechilam, aajke sei table theke mot bikri, gor dam, protidin-er bikri — ei dhoroner hisab ber korbo.

---

## Aggregation ki?

**Aggregation** mane holo onek row-ke ekshathe niye ekta sarsongkhep hisab ber kora — jemon mot jogfol, gor, ba koyta row ache.

**Ek line-e:** Aggregation = onek row theke ekta hisab.

## Analogy: bajarer hisab-khata

Bhabo tumi ekta dokan chalao. Khata-te prottek bikri alada alada line-e lekha ache — ke kinlo, koto taka.

Din sheshe tumi jante chao:

- Aaj mot koto takar bikri holo?
- Mot koyta bikri holo?
- Gor-e ekjon customer koto takar kinlo?

Ei proshno-gulor uttor pete khata-r sob line ekshathe jog korte hoy. Etai aggregation.

Ar jodi jante chao "protidin alada alada mot bikri koto", tahole age din onujayi line-gulo dol bedhe nao, tarpor prottek doler jogfol ber koro. Etai **groupBy**.

## Duto main jinish: groupBy ar agg

1. **`groupBy`** — row-gulo-ke dol-e bhag kora. Jemon `groupBy("order_date")` mane ek-i diner order-gulo ek dol-e.
2. **`agg`** — prottek doler (ba puro table-er) upor hisab chalano. **Agg** holo aggregation-er chhoto naam.

Hisab-gulo holo:

| Hisab | Mane |
|---|---|
| `F.count("*")` | Koyta row ache, gona |
| `F.sum("amount")` | Sob amount jog kora |
| `F.avg("amount")` | Gor ber kora |
| `F.round(..., 2)` | Doshomik-er por 2 ghor porjonto rakha, jemon taka-poysar hisabe lage |
| `.alias("total_revenue")` | Result column-tar ekta naam deoa. **Alias** mane dak-naam |

## Prothom example — puro table-er hisab (groupBy chhara)

Repo-r code-e age puro orders table-er ekta hisab ber kora hoyeche:

```python
orders.withColumn("amount", F.col("quantity") * F.col("unit_price")).agg(
    F.count("*").alias("orders"),
    F.round(F.sum("amount"), 2).alias("total_revenue"),
    F.round(F.avg("amount"), 2).alias("avg_order_value"),
).show()
```

Line by line:

1. `.withColumn("amount", ...)` — age theke jana jinish: `quantity × unit_price` diye prottek order-er mot dam-er column banano holo.
2. `.agg(...)` — ekhane `groupBy` nei, tai puro table-tai ekta dol. Result hobe matro **ekta row**.
3. `F.count("*")` — mot koyta order ache. Amader data-te 10-ta order, tai result 10.
4. `F.sum("amount")` — sob order-er amount jog kore mot bikri. Ei data-te 826.81.
5. `F.avg("amount")` — gor order-er dam. Ei data-te 82.68.
6. `.show()` — result dekhao.

Ekta kheyal korar jinish: ei code-e `status` diye filter kora hoyni, tai refunded ar cancelled order-o hisabe dhukeche. Bastob kaaje sadharonoto age `.filter(F.col("status") == "completed")` diye shudhu complete order niye hisab kora hoy. Code porar somoy ei chhoto jinish-gulo kheyal rakha khub dorkar.

## Ditiyo example — groupBy diye protidin-er hisab

```python
orders.withColumn("amount", F.col("quantity") * F.col("unit_price")).groupBy("order_date").agg(
    F.round(F.sum("amount"), 2).alias("daily_revenue")
).orderBy("order_date").show()
```

Line by line:

1. `.groupBy("order_date")` — order-gulo-ke din onujayi dol-e bhag koro.
2. `.agg(F.round(F.sum("amount"), 2).alias("daily_revenue"))` — prottek diner doler amount jog kore `daily_revenue` naam dao.
3. `.orderBy("order_date")` — result-ta diner krom onujayi sajao. **OrderBy** mane sajano.

Amader chhoto data-te prottek dine matro ekta kore order ache, tai prottek diner `daily_revenue` sei diner ekta order-er amount-i hobe. Boro data-te ek dine hajar hajar order thakbe, tokhon groupBy-r asol moja bojha jabe — hajar row mile ek dine ekta row.

**Mone rakhar upay:** groupBy = dol bedhe nao; agg = prottek doler hisab koro. Result-e prottek doler jonno ekta kore row ashe.

## Chhoto example nije bhebe dekho

Orders table-e `status` column-e ache: 8-ta `completed`, 1-ta `refunded`, 1-ta `cancelled`.

Jodi chalao:

```python
orders.groupBy("status").agg(F.count("*").alias("koyta"))
```

Result hobe 3-ta row — prottek status-er jonno ekta kore:

| status | koyta |
|---|---|
| completed | 8 |
| refunded | 1 |
| cancelled | 1 |

10-ta row theke 3-ta row — karon 3-ta dol chilo. Etai groupBy + agg-er asol kaaj.

## Try it yourself

1. Databricks workspace-e **Create → Notebook** koro, naam dao `06-aggregation`, language **Python** rakho.
2. Age orders DataFrame banao:
   ```python
   from pyspark.sql import functions as F
   orders = spark.read.option("header", True).option("inferSchema", True).csv("/Volumes/main/default/landing/orders.csv")
   ```
3. Puro table-er hisab chalao:
   ```python
   orders.withColumn("amount", F.col("quantity") * F.col("unit_price")).agg(
       F.count("*").alias("orders"),
       F.round(F.sum("amount"), 2).alias("total_revenue"),
       F.round(F.avg("amount"), 2).alias("avg_order_value"),
   ).show()
   ```
4. Ebar `groupBy("status")` diye uporer chhoto example-ta chaliye dekho 3-ta row ashe kina.
5. Bonus: age `.filter(F.col("status") == "completed")` lagiye tarpor mot bikri ber koro — ager 826.81 theke kom ashar kotha, karon refunded ar cancelled baad jabe.

## Aajker shaar kotha

| Shobdo | Simple mane |
|---|---|
| Aggregation | Onek row theke ekta sarsongkhep hisab |
| groupBy | Row-gulo-ke dol-e bhag kora |
| agg | Prottek doler (ba puro table-er) hisab chalano |
| count | Koyta row ache gona |
| sum | Jogfol |
| avg | Gor |
| alias | Result column-er dak-naam |
| orderBy | Result sajano |

## Repo example

Puro example code ekhane ache — "Aggregations" ongsho-ta khule line by line pore dekho:

👉 https://github.com/deb888/databricks-learning-study/blob/main/02-pyspark-basics/01_dataframes.py

**Porer concept (07):** Window Function (row_number, rank, lag) — doler bhetore thekei prottek row-er pashe hisab rakha.
