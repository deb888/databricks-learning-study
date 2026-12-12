# Concept 09 — Delta Lake ki?

**Aajker concept:** Delta Lake — Databricks-er table jekhane data shudhu joma hoy na, purono version-o theke jay. Bhul kore kichu muche geleo, ba kharap data dhuke geleo, ager obosthay fire jaoa jay.

---

## Delta Lake ki?

**Delta Lake** holo Databricks-er data rakhar ekta bishesh upay — table-er upore ekta extra suraksha layer. **Table** mane sajano data-er khata, jekhane row ar column thake. **Layer** mane ekta stor — jemon khata-r upore ekta transparent cover lagano.

Sadharon file-e (jemon CSV) data likhle, purono data bodle gele ar ager-ta paoa jay na. Delta Lake-e protibar bodol hole, se bodol-ta alada kore lekha thake — ar purono bodol-gulo-o theke jay. Tai tumi jekono somoy ager obosthay fire jete paro.

**Ek line-e:** Delta Lake = table + history — prottek bodol-er hisab thake, tai bhul holeo fire jaoa jay.

## Analogy: khata-r prottek pata-r photocopy

Bhabo ekta khata-te tumi hisab likhcho. Sadharon khata-te bhul hole tumi pata-ta muche notun kore likhle — ager lekha ar nei.

Delta Lake-er khata-ta onno rokom: prottekbar kichu bodlale, purono pata-ta fele na diye alada kore rekhe deoa hoy, ar notun pata-te notun lekha hoy. Khata-r prothom pata-e lekha thake kon pata-ta ekhon "cholti" — mane ekhon kon-ta dekhte hobe.

Tai jodi konodin mone hoy "are, ager hisab-tai thik chilo", tahole tumi purono pata-ta khule dekhte paro, ar chaile sei pata-takei abar "cholti" kore dite paro. Etai **time travel** — mane somoy-e pichone giye ager data dekha. Time travel niye porer concept-e (10) aro bhalo kore shikhbo.

## Repo-r example: orders.csv theke Delta table

Repo-r code-e `orders.csv` file theke pore ekta Delta table banano hoyeche:

```python
orders = spark.read.option("header", True).option("inferSchema", True).csv(f"{BASE_PATH}/orders.csv")

orders.write.format("delta").mode("overwrite").saveAsTable(TABLE)
print("Wrote", spark.table(TABLE).count(), "rows to", TABLE)
```

Line by line:

1. **`spark.read...csv(...)`** — CSV file-ta pore DataFrame banao. Eta Concept 03-e shikhecho.
2. **`.format("delta")`** — ekhanei asol kotha: "ei data Delta format-e likho." Format mane data kibhabe joma hobe. CSV format-e likhle shudhu data thake; Delta format-e likhle data-r sathe bodol-er hisab-o thake.
3. **`.mode("overwrite")`** — table-ta age theke thakle puropuri muche notun kore lekho. **Overwrite** mane "upor diye notun kore lekha". Shikhar somoy eta bhalo, karon prottekbar notun kore shuru kora jay.
4. **`.saveAsTable(TABLE)`** — DataFrame-ta table hisebe jomao, jate pore `spark.table(TABLE)` diye abar khola jay. `TABLE` holo table-er naam — ekhane `"main.default.orders_delta"`. **Catalog** ar **schema** niye pore (Concept 23, Unity Catalog) shikhbo; ekhon shudhu jano, naam-er tinte ongsho mane jayga-ta kothay.
5. **`spark.table(TABLE).count()`** — table-e mot koto row ache, seta gono.

## Delta table-e notun row jog kora (append)

Purono table-e notun row jog korte chaile `append` mode babohar koro — mane "ager-ta rekhe, tar sathe notun-ta jog koro":

```python
new_rows = spark.read.option("header", True).option("inferSchema", True).csv(f"{BASE_PATH}/orders_new.csv")
new_rows.write.format("delta").mode("append").saveAsTable(TABLE)
print("After append:", spark.table(TABLE).count(), "rows")
```

**Append** mane sheshe jog kora — jemon khata-r sheshe notun pata jog kora. CSV-te eta kora jeto, kintu Delta-te bishesh subidha: append korar poro ager version-ta roye gelo. Tai jodi notun row-gulo bhul hoy, tumi ager version-e fire jete parbe.

Repo-r code-e er porei `RESTORE` diye ager version-e fire jaoa dekhano hoyeche — seta porer concept-e (10) bhalo kore dekhbo:

```python
spark.sql(f"RESTORE TABLE {TABLE} TO VERSION AS OF 0")
```

**RESTORE** mane "ager obosthay firiye dao". Version 0 mane table-er prothom obostha — jokhon prothombar lekha hoyechilo.

## Delta Lake keno dorkar? Tin-te boro karon

| Karon | Simple mane |
|---|---|
| **ACID** | Bodol hoy puropuri, na hoy ekebarei hoy na — majhpothe atke thaka data hoy na. Jemon taka pathale hoy purota jabe, na hoy ekebarei jabe na — adhek taka hariye jabe na. |
| **History / Time travel** | Prottek bodol-er hisab thake, tai ager jekono version dekha jay ar fire jaoa jay. |
| **Schema enforcement** | Table-e bhul dhoron-er data dhukte pare na — jemon amount-er jaygay lekha dhukle Delta mana kore debe. **Schema** mane column-gulo ki dhoron-er hobe, setar niyom. |

## Chhoto example nije bhebe dekho

Bhabo `orders_delta` table-e prothome 100-ta order ache (version 0). Tarpor tumi 20-ta notun order append korle — ekhon mot 120-ta row (version 1).

| Version | Ki holo | Mot row |
|---|---|---|
| 0 | Prothombar lekha holo | 100 |
| 1 | 20-ta notun row append holo | 120 |

Version 0 kintu muche jayni — se ekhono ache. Jodi notun 20-ta row bhul hoy, `RESTORE ... TO VERSION AS OF 0` chalalei table abar 100 row-te fire jabe. CSV-te eta sombhob chilo na.

## Try it yourself

1. Databricks workspace-e **Create → Notebook** koro, naam dao `09-delta-lake`, language **Python** rakho.
2. Orders CSV theke Delta table banao (table-er naam bodle nijer naam-e dao, jemon `default.orders_delta_deb`):
   ```python
   orders = spark.read.option("header", True).option("inferSchema", True).csv("/Volumes/main/default/landing/orders.csv")
   orders.write.format("delta").mode("overwrite").saveAsTable("default.orders_delta_deb")
   print("Wrote", spark.table("default.orders_delta_deb").count(), "rows")
   ```
   Community Edition-e `/Volumes/...` bodle `/FileStore/learning/orders.csv` babohar koro.
3. Table-er history dekho — prottek bodol-er hisab:
   ```python
   spark.sql("DESCRIBE HISTORY default.orders_delta_deb").select("version", "operation").show(truncate=False)
   ```
   **DESCRIBE HISTORY** mane "ei table-er bodol-er itihas dekhao". Version 0 dekhte pabe.
4. Abar eki CSV theke `append` mode-e row jog koro, ar row count barlo kina dekho:
   ```python
   orders.write.format("delta").mode("append").saveAsTable("default.orders_delta_deb")
   print("After append:", spark.table("default.orders_delta_deb").count(), "rows")
   ```
5. History abar dekho — ekhon version 1-o dekhte pabe. Bhabo to, version 0 ar version 1-er moddhe parthokko ki?

## Aajker shaar kotha

| Shobdo | Simple mane |
|---|---|
| Delta Lake | Table-er upore suraksha layer — bodol-er hisab thake |
| format("delta") | Data Delta format-e lekha — hisab shoho joma |
| overwrite | Purono table muche notun kore lekha |
| append | Ager data rekhe sheshe notun row jog kora |
| saveAsTable | DataFrame-ke table hisebe jomano |
| DESCRIBE HISTORY | Table-er bodol-er itihas dekha |
| Time travel | Ager version-er data dekha ba fire jaoa |
| RESTORE | Table-ke ager version-e firiye deoa |
| ACID | Bodol puropuri hobe, na hoy ekebarei hobe na |
| Schema | Column-gulo ki dhoron-er hobe, setar niyom |

## Repo example

Puro example code ekhane ache — Delta table banano, history dekha, append ar restore:

👉 https://github.com/deb888/databricks-learning-study/blob/main/03-delta-lake/01_delta_tables.py

**Porer concept (10):** Time Travel — ager version-er data kibhabe porbe, ar RESTORE kibhabe kaaj kore.
