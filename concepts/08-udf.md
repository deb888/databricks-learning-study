# Concept 08 — UDF (User Defined Function)

**Aajker concept:** UDF — nijer banano Python function DataFrame-er prottek row-te chalano. Spark-er ready-made function diye jokhon kaaj hoy na, tokhon nijer niyom nije baniye neoa jay.

---

## UDF ki?

**UDF**-er puro naam **User Defined Function** — mane "user-er nijer banano function". **Function** mane ekta chhoto niyom: kichu input dao, se hisab kore output dey.

Databricks / PySpark-e onek ready-made function ache, jemon `F.col()`, `F.sum()`, `F.upper()`. Eguloke bole **built-in function** — mane age thekei banano ache, tumi shudhu babohar koro.

Kintu majhe majhe emon niyom lage jeta built-in diye shohoje hoy na. Tokhon tumi nijer Python function likhe setake DataFrame-er column-e chalao — etai UDF.

**Ek line-e:** UDF = nijer Python niyom, DataFrame-er prottek row-te chalano.

## Analogy: dokaner nijer hisab-er khata

Bhabo ekta dokane dam onujayi jinish sajano hoy: 50 takar niche hole "chhoto", 50 theke 150-er niche hole "majhari", 150 ba tar beshi hole "boro".

Ei niyom-ta dokaner malik-er nijer banano — kono ready-made boi-e ei niyom lekha nei. Tai malik ekjon kormochari-ke niyom-ta shikhiye dilen: "prottek jinish-er dam dekho, ar pashe likhe dao chhoto / majhari / boro."

UDF thik etai kore: tumi niyom-ta Python-e likhe dao, Spark prottek row-te sei niyom chaliye notun column baniye dey.

## Repo-r example: amount_band

Repo-r code-e order-er `amount` (mot dam) dekhe band banano hoyeche — `small`, `medium`, ba `large`:

```python
def amount_band(amount):
    if amount is None:
        return "unknown"
    if amount < 50:
        return "small"
    if amount < 150:
        return "medium"
    return "large"

band_udf = F.udf(amount_band, StringType())
ranked.withColumn("band", band_udf(F.col("amount"))).select("order_id", "amount", "band").show(5)
```

Line by line:

1. **`def amount_band(amount):`** — eta ekta sadharon Python function. Input holo ekta order-er amount, output holo ekta lekha (string).
2. **`if amount is None: return "unknown"`** — amount jodi khali thake, tahole `"unknown"` dao. **None** mane Python-e khali / kichu nei. Ei check-ta khub joruri, nahole khali man niye `amount < 50` tulona korte giye error ashte pare.
3. **`if amount < 50: return "small"`** — 50-er niche hole small.
4. **`if amount < 150: return "medium"`** — ekhane pouchano mane amount 50 ba tar beshi, kintu 150-er niche, tai medium.
5. **`return "large"`** — baki sob, mane 150 ba tar beshi, large.
6. **`band_udf = F.udf(amount_band, StringType())`** — ei line-e Python function-take Spark-er UDF banano holo. **StringType()** diye Spark-ke bola holo: "ei function lekha (string) ferot debe." Spark-ke age theke jante hoy output ki dhoroner hobe, nahole se notun column-er type bujhte parbe na. **Type** mane man-er dhoron — number, lekha, date, ityadi.
7. **`band_udf(F.col("amount"))`** — prottek row-r amount niye function-ta chalao.
8. **`.withColumn("band", ...)`** — result-ta `band` naam-e notun column hisebe bosao. Eta Concept 04-e shikhecho.

## Chhoto example nije bhebe dekho

| amount | band | Keno? |
|---|---|---|
| 30 | small | 50-er niche |
| 99.98 | medium | 50 ba beshi, kintu 150-er niche |
| 129.00 | medium | 150-er niche |
| 200 | large | 150 ba beshi |
| khali (None) | unknown | amount-i nei |

Prottek row-te eki niyom choleche, shudhu amount-ta alada alada chilo.

## Sabdhan: age built-in, UDF shesh upay

Repo-r code-er comment-ei lekha ache: *"prefer built-in functions; use a UDF only for logic SQL can't express"* — mane age built-in function babohar koro, UDF shudhu tokhoni jokhon niyom-ta SQL / built-in diye bola jay na.

Keno?

- **Built-in function Spark nije chene.** Tai Spark bujhte pare ki hisab hocche, ar hisab-ta taratari korar buddhi ber korte pare. Etake bole **optimization** — mane eki kaaj kom somoy-e korar bebostha.
- **UDF Spark-er kache ekta bondho baksho.** Spark jane na bhetore ki hocche, tai se optimization korte pare na. Boro data-te UDF sadharonoto built-in-er cheye dhire chole.

Amader `amount_band` niyom-ta ashole built-in diyeo hoy, `F.when()` diye. **when** mane "jokhon ei shorto sotti, tokhon ei man dao":

```python
ranked.withColumn(
    "band",
    F.when(F.col("amount").isNull(), "unknown")
     .when(F.col("amount") < 50, "small")
     .when(F.col("amount") < 150, "medium")
     .otherwise("large"),
)
```

**isNull()** mane man-ta khali kina dekha, ar **otherwise** mane "na hole baki khetre eta dao".

Tai asol kaaje ei `when` version-tai bhalo. UDF tokhon-i babohar korbe jokhon niyom-ta eto jotil je built-in diye bola jacche na — jemon kono bishesh lekha porishkar kora, ba jotil hisab jeta Python-e shohoj kintu SQL-e kothin.

**Mone rakhar niyom:** age built-in khujo, na pele UDF.

## Try it yourself

1. Databricks workspace-e **Create → Notebook** koro, naam dao `08-udf`, language **Python** rakho.
2. Orders DataFrame banao ar amount column jog koro:
   ```python
   from pyspark.sql import functions as F
   from pyspark.sql.types import StringType
   orders = spark.read.option("header", True).option("inferSchema", True).csv("/Volumes/main/default/landing/orders.csv")
   orders = orders.withColumn("amount", F.col("quantity") * F.col("unit_price"))
   ```
3. Nijer function likhe UDF banao:
   ```python
   def amount_band(amount):
       if amount is None:
           return "unknown"
       if amount < 50:
           return "small"
       if amount < 150:
           return "medium"
       return "large"

   band_udf = F.udf(amount_band, StringType())
   orders.withColumn("band", band_udf(F.col("amount"))).select("order_id", "amount", "band").show(10)
   ```
4. Prottek row-te amount ar band miliye dekho — 50-er niche small, 150-er niche medium, baki large kina.
5. Bonus: eki kaaj `F.when()` diye kore dekho (uporer code-ta), ar duita result mile kina miliye nao. Bhabo to, konta likhte shohoj laglo?

## Aajker shaar kotha

| Shobdo | Simple mane |
|---|---|
| UDF | User Defined Function — nijer banano function |
| Built-in function | Spark-er ready-made function, jemon `F.sum()` |
| StringType() | Output lekha (string) hobe, Spark-ke seta bola |
| None | Python-e khali / kichu nei |
| Optimization | Eki kaaj kom somoy-e korar buddhi |
| F.when() | Shorto onujayi man deoa — built-in upay |
| otherwise | "Na hole" — baki khetre ei man dao |

## Repo example

Puro example code ekhane ache — "UDF" ongsho-ta khule line by line pore dekho:

👉 https://github.com/deb888/databricks-learning-study/blob/main/02-pyspark-basics/02_transformations_joins.py

**Porer concept (09):** Delta Lake ki? — Databricks-er table jekhane purono version-o theke jay.
