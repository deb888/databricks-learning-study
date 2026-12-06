# Concept 03 — DataFrame কী?

**Aajker concept:** DataFrame — Python diye table-er moto data dhore rakha ar niye kaaj kora. Kalke SQL diye data-ke jiggesh korechilam, aajke sei eki data Python-e dhore dekhbo.

---

## DataFrame ki?

**DataFrame** mane holo row ar column diye sajano ekta table, jeta Python code-e ekta variable-e dhore rakha jay.

- **Row** mane ekta line — jemon ekta order.
- **Column** mane ekta bishoy — jemon `quantity`, `unit_price`, `status`.
- **Variable** mane naam deoa ekta jaiga, jekhane jinish-ta rakha hoy — jemon `orders`.

**Ek line-e:** DataFrame = Python-er bhetore rakha ekta table.

## Analogy: Excel sheet, kintu boro data-r jonno

Bhabo ekta Excel sheet: upore column-er naam, niche niche row. DataFrame dekhte thik serokom-i.

Parthokko holo, Excel ekta computer-e chole, tai khub boro data hole slow hoye jay. DataFrame **Spark**-e chole — Spark mane holo boro data-ke onek computer-e bhag kore ekshathe kaaj korar system. Tai DataFrame lakh lakh, emonki koti koti row-o samlate pare.

Ar ekta boro parthokko: Excel-e tumi haat diye cell bodlao. DataFrame-e tumi code likhe bolo ki korte hobe, Spark seta kore dey.

## DataFrame banano: file theke pora

Repo-r example file-e prothome CSV file theke DataFrame banano hoyeche:

```python
BASE_PATH = "/Volumes/main/default/landing"

orders = spark.read.option("header", True).option("inferSchema", True).csv(f"{BASE_PATH}/orders.csv")
```

Line-ta bhenge dekhi:

- `spark` — Databricks notebook-e age thekei ready thaka Spark connection. Tomake banate hobe na.
- `spark.read` — "ami ekta file porte chai" bolar shuru.
- `.option("header", True)` — CSV-r prothom line holo column-er naam.
- `.option("inferSchema", True)` — Databricks nijei bujhe nebe kon column number, kon-ta text, kon-ta date. **Schema** mane holo column-gulor naam ar type-er list.
- `.csv(...)` — kon file-ta porte hobe, tar thikana (path).
- `orders =` — pora data-ta `orders` naam-er DataFrame-e rakha holo.

Ekibhabe customers ar products-o pora hoyeche:

```python
customers = spark.read.option("header", True).option("inferSchema", True).csv(f"{BASE_PATH}/customers.csv")
products = spark.read.json(f"{BASE_PATH}/products.json")
```

Lokkho koro: products holo JSON file — JSON mane holo `{ "naam": "value" }` akare sajano data. Tai `.csv(...)`-er bodole `.json(...)` use hoyeche. Baki shob eki.

## DataFrame dekhte kemon?

`orders` DataFrame-ta dekhte emon hobe — prottek row ekta order:

| order_id | customer_id | product_id | quantity | unit_price | order_date | status |
|---|---|---|---|---|---|---|
| O1001 | C001 | P101 | 2 | 49.99 | 2026-11-01 | completed |
| O1002 | C002 | P102 | 1 | 129.00 | 2026-11-02 | completed |
| O1003 | C001 | P103 | 3 | 19.99 | 2026-11-03 | refunded |

Notebook-e DataFrame dekhte chaile `show()` use koro:

```python
orders.show(5)
```

`show(5)` mane "prothom 5-ta row amake dekhao". Example file-eo `completed.show(5)` diye result dekha hoyeche.

Column-gulor naam ar type dekhte chaile:

```python
orders.printSchema()
```

Eta schema-ta dekhabe — kon column ki type-er (number, text, date).

## Ekta guruttopurno kotha: DataFrame lazy

**Lazy** mane holo "alshe" — DataFrame-ke kichu korte bolle se sathe sathe kaaj shuru kore na. Se shudhu plan-ta mone rakhe. Asol kaaj shuru hoy tokhon-i, jokhon tumi result dekhte chao — jemon `show()` chalale.

**Analogy:** Ranna-ghore tumi age puro recipe-ta sajiye rakho, tarpor ekbare ranna shuru koro. Spark-o temni puro plan dekhe sobcheye bhalo rasta bechhe ney, tai kaaj-ta fast hoy.

Aajke shudhu mone rakho: code likhlei data bodle jay na, `show()`-er moto kichu chalale tobei result ashe.

## Tiny example — puro chhoto ekta flow

```python
# 1. File theke DataFrame banao
orders = spark.read.option("header", True).option("inferSchema", True).csv(f"{BASE_PATH}/orders.csv")

# 2. Column ar type dekho
orders.printSchema()

# 3. Prothom 5-ta row dekho
orders.show(5)
```

Ei tinto step-i holo prottek PySpark kaaj-er shuru: **poro, dekho, tarpor kaaj koro.**

Example file-e erpor ei `orders` DataFrame-er upor-i notun column banano, filter kora, ar hisab (aggregation — mane onek row-er ekta hisab) kora hoyeche. Segulo niye details-e shikhbo Concept 04 ar 06-e.

## Try it yourself

1. Databricks workspace-e giye **Create → Notebook** koro, naam dao `03-dataframe`, language **Python** rakho.
2. Repo-r `data/orders.csv` file-ta workspace-e upload koro, ar file-er path-ta note koro.
3. Notebook-e ei code-ta chalao (path-ta tomar upload-er path diye bodle nao):
   ```python
   orders = spark.read.option("header", True).option("inferSchema", True).csv("/Volumes/main/default/landing/orders.csv")
   orders.printSchema()
   orders.show(5)
   ```
4. Dekho: `quantity` column-ta ki number hishebe esheche, na text hishebe? `inferSchema` thik bujheche kina check koro.
5. Ebar `header` option-ta `False` kore chaliye dekho — column-er naam-gulo ki hoye jay?
6. Bonus: `data/products.json` file-ta `.json(...)` diye pore `show()` koro.

## Aajker shaar kotha

| Shobdo | Simple mane |
|---|---|
| DataFrame | Python-e rakha row-column-er table |
| Row / Column | Ekta line (ekta order) / ekta bishoy (jemon quantity) |
| Spark | Boro data onek computer-e bhag kore kaaj korar system |
| Schema | Column-gulor naam ar type-er list |
| `spark.read` | File pore DataFrame bananor shuru |
| `header` / `inferSchema` | Prothom line column-er naam / type nijei bujhe neoa |
| `show(5)` | Prothom 5-ta row dekhao |
| `printSchema()` | Column ar type-er list dekhao |
| Lazy | Plan mone rakhe, result chaile tobei kaaj kore |

## Repo example

Puro example code ekhane ache — khule dekho, line by line pore dekho:

👉 https://github.com/deb888/databricks-learning-study/blob/main/02-pyspark-basics/01_dataframes.py

**Porer concept (04):** Transformation — DataFrame-e filter, withColumn ar select diye data sajano.
