# Concept 01 — Databricks কী? Workspace আর Cluster

**Aajker concept:** Databricks কী, Workspace কী, আর Cluster কী — ekdom shuru theke, simple kore.

---

## Databricks কী?

Databricks holo ekta **cloud platform** — mane, internet-er upor chola ekta boro computer lab — jekhane tumi boro boro data niye kaaj korte paro.

Simple kore bolle: tomar laptop-e jodi 10 lakh row-er ekta CSV file kholo, laptop slow hoye jabe, ba hang korbe. Databricks-e sei eki kaaj koyek second-e hoye jay, karon pichone onek computer ekshathe kaaj kore.

**Ek line-e:** Databricks = boro data niye kaaj korar jonno ready-made cloud kitchen, jekhane tumi shudhu ranna (code) korbe, baki sob setup ora kore debe.

## Workspace কী?

**Workspace** mane holo tomar **kaajer jaiga** — ekta online folder/office jekhane tomar sob kichu thake:

- **Notebook** — code lekhar khata (Jupyter notebook-er moto)
- **File** — tomar data file, jemon CSV
- **Job** — pore shikhbo, ekta scheduled kaaj

**Analogy:** Workspace holo tomar **office room**. Room-er moddhe tomar desk (notebook), file cabinet (data), ar whiteboard — sob kichu ek jaigai. Ek ek user-er alada workspace thake, jemon office-e ek ek joner alada desk thake.

Databricks-e dhukle prothome tumi tomar workspace dekhte pabe. Okhane notun notebook baniye code likhte paro.

## Cluster কী?

**Cluster** mane holo **ekta dol computer** jara ekshathe tomar code chalai.

Tomar notebook-e code likhle, seta nije theke cholbe na — ekta cluster lagbe seta chalate. Cluster holo engine, notebook holo steering wheel.

- **Single Node cluster** — ekta choto computer. Shikhte shikhte, choto kaajer jonno etai enough. (Community Edition-e etai pabe.)
- **Multi Node cluster** — onek computer ekshathe. Boro data, boro kaaj — tokhon eta lage.

**Analogy:** Cluster holo **rannar gas-er oven**. Notebook-e recipe (code) likhle, kintu oven na jalale ranna hobe na. Choto ranna hole ekta choto burner enough, boro bhoj hole boro oven lagbe.

**Ekta kotha mone rakho:** Cluster chalu thakle taka khoroch hoy (paid workspace-e). Kaaj shesh hole cluster **terminate** (bondho) kore dao — jemon gas bondho kore dao ranna shesh hole. Community Edition free, kintu okhaneo cluster auto bondho hoye jay kichukhon por.

## Spark কী? (ek line-e)

Databricks-er vitore je engine data process kore, tar naam **Apache Spark**. Spark holo sei oven-er vitore agun — boro data-ke choto choto tukro kore onek computer-e vag kore dei, tai kaaj taratari hoy. Tomar ekhon Spark-er vitore ki ache jante hobe na — shudhu naam-ta chine rakho.

## Tiny example — prothom check

Ei repo-r example file-e (niche link ache) prothom kaaj-ta holo environment check kora: Spark-er version dekha, ar ke login koreche seta dekha. Code-ta erokom:

```python
print("Spark version:", spark.version)
print("User:", spark.sql("SELECT current_user()").collect()[0][0])
```

Ekhane `spark` holo ekta ready-made object — Databricks nijei baniye dei, tomake kichu korte hoy na. `spark.version` diye Spark-er version jana jay, ar `spark.sql(...)` diye SQL query chalano jay.

Tarpor example-e sample data file `orders.csv` pore dekha hoy:

```python
orders = spark.read.option("header", True).option("inferSchema", True).csv(f"{BASE_PATH}/orders.csv")
orders.show(5)
print("Rows:", orders.count())
```

`orders.show(5)` mane prothom 5-ta row dekhabe, `orders.count()` mane mot kotota row ache bolbe. Ei duto line diyei tumi bujhte parbe data thik moto load hoyeche kina.

## Try it yourself

1. **Databricks Community Edition**-e free account kholo (databricks.com — Community Edition), ar login koro.
2. Workspace-e giye **Create → Notebook** koro, naam dao `01-first-check`, language **Python** rakho.
3. Notebook-er vitore cluster attach koro (opore cluster dropdown theke) — na thakle **Create Cluster** koro, Single Node.
4. Ei duto line chalao:
   ```python
   print("Spark version:", spark.version)
   print("Hello Databricks!")
   ```
5. Output-e Spark version dekhte pele — tumi prothom Databricks code chaliye felecho. 🎉
6. Bonus: repo-r `data/orders.csv` file-ta workspace-e upload kore example file-er code-ta chalao, dekhbe 5-ta order row dekhabe.

## Aajker shaar kotha

| Shobdo | Simple mane |
|---|---|
| Databricks | Boro data niye kaaj korar cloud platform |
| Workspace | Tomar kaajer room — notebook, file, job sob ekhane |
| Cluster | Je computer-gulo tomar code chalai — engine |
| Spark | Vitore-r engine je data-ke vag kore taratari process kore |
| Notebook | Code lekhar khata |

## Repo example

Puro example code ekhane ache — khule dekho, line by line pore dekho:

👉 https://github.com/deb888/databricks-learning-study/blob/main/01-foundations/01_workspace_basics.py

**Porer concept (02):** Spark SQL basics — SELECT, WHERE, GROUP BY diye data-ke jiggesh kora.
