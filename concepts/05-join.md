# Concept 05 — Join

**Aajker concept:** Join — duto DataFrame-ke ekta common column diye jora deoa. Kalke transformation shikhechilam, aajke orders-er sathe customer ar product-er tothyo jure ekta boro table banabo.

---

## Join ki?

**Join** mane holo duto table-ke pasapashi jora deoa, jekhane duto table-ei ekta common column ache.

**Ek line-e:** Join = ek table-er row-er sathe onno table-er miliye-jawa row jure deoa.

## Analogy: school-er register

Bhabo school-e duto register ache:

- Ekta register-e ache: roll number, kon subject-e koto number pelo.
- Arekta register-e ache: roll number, student-er naam, bari kothay.

Roll number duto register-ei ache — etai common column. Roll number miliye duto register jora dile ekshathe pawa jay: naam, bari, ar number.

DataFrame-eo thik tai. Orders table-e shudhu `customer_id` ache, customer-er naam nei. Customers table-e `customer_id`-r pashe naam ache. `customer_id` miliye join korlei order-er pashe naam chole ashe.

## Join-er tin-te jinish

Join korte tin-te jinish lagbe:

1. **Kon table-er sathe** join korbo — jemon `customers`.
2. **Kon column diye milabo** — etake bole **join key** (mane milanor chabi). Jemon `"customer_id"`.
3. **Kon dhoroner join** — `left` na `inner` (niche bujhiyechi).

## Left join ar inner join

### Left join — ba-diker table-er sob row thakbe

```python
orders.join(customers, "customer_id", "left")
```

- **Left** mane ba-dik — ekhane ba-diker table holo `orders`.
- Orders-er **sob** row thakbe, customer miluk ba na miluk.
- Jodi kono order-er customer customers table-e na thake, tahole naam-er jaygay `null` ashe. **Null** mane khali — tothyo nei.
- Repo-r code-e comment-e lekha ache: "keep orders even with no customer match" — mane customer na milleo order-ta rekhe dao.

### Inner join — shudhu miliye-jawa row thakbe

```python
orders.join(products, "product_id", "inner")
```

- **Inner** mane bhetorer mil — shudhu sei row-gulo thakbe jader mil duto table-ei ache.
- Jodi kono order-er `product_id` products table-e na thake, sei order result theke baad jabe.

**Mone rakhar upay:** left = ba-diker sobai thakbe; inner = shudhu jader mil ache tarai thakbe.

## Broadcast ki?

Repo-r code-e ache:

```python
.join(F.broadcast(customers), "customer_id", "left")
```

**Broadcast** mane chhoto table-take sob worker machine-e pathiye deoa, jate join-ta taratari hoy. **Worker** mane jara asol kaaj kore sei machine-gulo.

Customers table chhoto, tai broadcast korle prottek worker-er kache puro customers table chole jay, ar mil khujte edik-odik dourote hoy na. Boro table-e broadcast korte jeo na — chhoto table-er jonnoi eta.

## Puro example — repo-r code

Repo-r example file-e orders-er sathe age customers, tarpor products join kora hoyeche:

```python
enriched = (
    orders
    .join(F.broadcast(customers), "customer_id", "left")
    .join(products, "product_id", "inner")
    .withColumn("amount", F.col("quantity") * F.col("unit_price"))
    .select("order_id", "name", "country", "category", "order_date", "amount", "status")
)
enriched.show(5)
```

Line by line:

1. `orders` — shurur DataFrame, sob order ache. Ete ache `customer_id` ar `product_id`, kintu naam ba category nei.
2. `.join(F.broadcast(customers), "customer_id", "left")` — `customer_id` miliye customer-er naam ar country jog holo. Left join, tai customer na milleo order thakbe.
3. `.join(products, "product_id", "inner")` — `product_id` miliye product-er category jog holo. Inner join, tai product na mille order baad.
4. `.withColumn("amount", ...)` — kalke shikhechi: `quantity × unit_price` diye mot dam-er notun column.
5. `.select(...)` — shudhu dorkari column-gulo rakha holo.
6. `enriched.show(5)` — prothom 5-ta row dekhao. **Enriched** mane somriddho — tothyo jog kore boro kora table.

Result-er bhabna-ta emon: order O1001-er pashe ekhon customer-er naam Asha Patel, country India, product-er category Electronics — sob ek row-e.

## Chhoto example nije bhebe dekho

Orders table-e ekta row: `O1001, C001, P101, 2, 49.99`
Customers table-e ekta row: `C001, Asha Patel, India`

`customer_id` duto-tei `C001` — mil ache. Tai join-er por ekta row hobe:

| order_id | customer_id | name | country |
|---|---|---|---|
| O1001 | C001 | Asha Patel | India |

Etai join-er asol kaaj: chhoto chhoto table jure ekta kaajer table banano.

## Try it yourself

1. Databricks workspace-e **Create → Notebook** koro, naam dao `05-join`, language **Python** rakho.
2. Age duto DataFrame banao:
   ```python
   from pyspark.sql import functions as F
   orders = spark.read.option("header", True).option("inferSchema", True).csv("/Volumes/main/default/landing/orders.csv")
   customers = spark.read.option("header", True).option("inferSchema", True).csv("/Volumes/main/default/landing/customers.csv")
   ```
3. Left join chalao ar result dekho:
   ```python
   orders.join(customers, "customer_id", "left").show(5)
   ```
4. `"left"` bodle `"inner"` kore chalao — result-e kichu bodlay kina dekho. (Ei data-te sob customer-i ache, tai result ek-i ashar kotha.)
5. Bonus: `select` diye shudhu `order_id`, `name`, `country` rekhe dekho.

## Aajker shaar kotha

| Shobdo | Simple mane |
|---|---|
| Join | Common column diye duto table jora deoa |
| Join key | Je column diye milano hoy, jemon `customer_id` |
| Left join | Ba-diker table-er sob row thakbe, mil na hole `null` |
| Inner join | Shudhu miliye-jawa row thakbe |
| Null | Khali — tothyo nei |
| Broadcast | Chhoto table sob worker-e pathiye join taratari kora |
| Enriched | Tothyo jog kore boro kora table |

## Repo example

Puro example code ekhane ache — khule dekho, join-er ongsho-ta line by line pore dekho:

👉 https://github.com/deb888/databricks-learning-study/blob/main/02-pyspark-basics/02_transformations_joins.py

**Porer concept (06):** Aggregation (groupBy, agg) — dol bedhe hisab kora.
