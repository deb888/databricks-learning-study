# Concept 04 — Transformation (filter, withColumn, select)

**Aajker concept:** Transformation — DataFrame-er data-ke sajano-guchano. Kalke DataFrame ki shikhechilam, aajke sei table thekei dorkari row bachai, notun column banano, ar dorkari column rakha shikhbo.

---

## Transformation ki?

**Transformation** mane holo ekta DataFrame theke arekta notun DataFrame banano — data-ta ke sajiye, chhente, ba notun kichu jog kore.

Mone rakho: purono DataFrame bodlay na. Prottek transformation ekta **notun** DataFrame ferot dey.

**Ek line-e:** Transformation = purono table theke sajano notun table banano.

## Analogy: bajarer thole sajano

Bhabo tumi bajar theke ek thole jinish enecho — sobji, mach, fol, sab ekshathe.

- **filter** = thole theke shudhu mach-gulo alada kora. Baki jinish baad.
- **withColumn** = prottek macher gaye ekta damer tag lagano. Notun tothyo jog holo.
- **select** = shesh-e shudhu dorkari jinish-gulo plate-e sajiye neoa.

DataFrame-eo thik tai hoy — shudhu haat diye na, code diye.

## Tin-te main transformation

### 1. filter — dorkari row rakho, baki baad

```python
.filter(F.col("status") == "completed")
```

- `F.col("status")` mane `status` column-ta.
- `== "completed"` mane jekhane status holo completed.
- **filter** mane chhaka — shudhu oi row-gulo thakbe, baki (jemon refunded) baad jabe.

### 2. withColumn — notun column banao

```python
.withColumn("amount", F.col("quantity") * F.col("unit_price"))
```

- `"amount"` holo notun column-er naam.
- `quantity * unit_price` holo hisab-ta — koyta kinlo gun ekta-r dam.
- **withColumn** mane "ei column-ta shoho" — ager sob column thakbe, tar upor notun-ta jog hobe.

Ekta moja: jodi column-er naam age thekei thake, tahole withColumn sei column-takei bodle dey. Notun naam dile notun column jog hoy.

### 3. select — shudhu dorkari column rakho

```python
.select("order_id", "customer_id", "order_date", "amount")
```

- **select** mane bachai kora — shudhu ei char-te column thakbe.
- Baki column (jemon `product_id`, `quantity`, `status`) result-e thakbe na.

## Puro example — tin-te ekshathe

Repo-r example file-e tin-tei ekshathe use hoyeche. Eke bole **chaining** — mane ekta-r por ekta jure deoa, shikoler moto:

```python
from pyspark.sql import functions as F

completed = (
    orders
    .withColumn("amount", F.col("quantity") * F.col("unit_price"))
    .filter(F.col("status") == "completed")
    .select("order_id", "customer_id", "order_date", "amount")
)
completed.show(5)
```

Line by line:

1. `orders` — shurur DataFrame, sob order ache.
2. `.withColumn("amount", ...)` — prottek order-er mot dam hisab kore `amount` column jog holo.
3. `.filter(...)` — shudhu completed order-gulo roilo.
4. `.select(...)` — shudhu char-te column roilo.
5. `completed =` — sajano result-ta `completed` naam-e rakha holo.
6. `completed.show(5)` — prothom 5-ta row dekhao.

Result dekhte emon hobe:

| order_id | customer_id | order_date | amount |
|---|---|---|---|
| O1001 | C001 | 2026-11-01 | 99.98 |
| O1002 | C002 | 2026-11-02 | 129.00 |

Lokkho koro: O1003 (refunded) nei, karon filter baad diyeche. Ar `amount` holo 2 × 49.99 = 99.98.

## Mone rakhar moto kotha: lazy

Kalke shikhechilam DataFrame **lazy** — mane alshe. Transformation-gulo-o lazy: code likhlei kaaj shuru hoy na, Spark shudhu plan-ta mone rakhe. `show()` chalale tobei asol kaaj hoy.

Tai chaining-e order ulta-palta holeo Spark puro plan dekhe bhalo rasta bechhe ney. Tobe porar shubidhar jonno manush sadharonoto withColumn, tarpor filter, tarpor select — ei order-ei lekhe.

## Try it yourself

1. Databricks workspace-e **Create → Notebook** koro, naam dao `04-transformation`, language **Python** rakho.
2. Age Concept 03-er moto `orders` DataFrame-ta banao:
   ```python
   from pyspark.sql import functions as F
   orders = spark.read.option("header", True).option("inferSchema", True).csv("/Volumes/main/default/landing/orders.csv")
   ```
3. Ebar puro chaining code-ta chalao ar `completed.show(5)` diye result dekho.
4. `filter`-er bhetore `"completed"` bodle `"refunded"` kore chalao — ki ki row ashe dekho.
5. `select`-e `"status"` column-ta jog kore dekho — result-e notun column ashe kina.
6. Bonus: `withColumn` diye arekta column banao, jemon `amount_with_tax` = amount × 1.1 (10% tax shoho dam).

## Aajker shaar kotha

| Shobdo | Simple mane |
|---|---|
| Transformation | Purono DataFrame theke sajano notun DataFrame banano |
| `filter` | Shudhu dorkari row rakha, baki baad |
| `withColumn` | Notun column jog kora (ba purono bodlano) |
| `select` | Shudhu dorkari column rakha |
| `F.col("...")` | Oi naam-er column-ta |
| Chaining | Ekta-r por ekta transformation jure deoa |
| Lazy | Plan mone rakhe, `show()` chalale tobei kaaj kore |

## Repo example

Puro example code ekhane ache — khule dekho, line by line pore dekho:

👉 https://github.com/deb888/databricks-learning-study/blob/main/02-pyspark-basics/01_dataframes.py

**Porer concept (05):** Join — duto DataFrame-ke ekshathe jora deoa.
