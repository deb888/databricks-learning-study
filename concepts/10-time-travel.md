# Concept 10 — Time Travel ki?

**Aajker concept:** Time Travel — Delta table-er jekono purono version-e fire giye sei somoy-er data dekha, ar bhul hole table-ke ager obosthay firiye deoa. Gotokal (Concept 09) shikhecho Delta Lake prottek bodol-er hisab rakhe — aaj dekhbo sei hisab diye ki kora jay.

---

## Time Travel ki?

**Time Travel** mane somoy-e pichone giye ager data dekha. Delta table-e prottek bodol-er ekta **version** number thake — prothombar lekha hole version 0, tarpor bodol hole version 1, version 2, eibhabe barte thake. **Version** mane ekta bodol-er kromik number, jemon khata-r pata-r number.

Tumi jekono version-er naam bole bolte paro: "ami version 0-r data-ta dekhte chai." Delta tokhon sei somoy-er data-ta dekhiye debe — jeno tumi somoy-er machine-e chore pichone gele. Ager data muche jay na, tai eta sombhob.

**Ek line-e:** Time Travel = Delta table-er jekono purono version-er data abar dekha ba fire paoa.

## Analogy: phone-er photo-r purono version

Bhabo tumi phone-e ekta photo edit korle — prothome asol photo (version 0), tarpor filter lagale (version 1), tarpor aro brightness barale (version 2). Onek photo app-e "Revert" ba "Original-e fire jao" button thake — chailei tumi asol photo-ta abar peye jao, karon app-ta purono-ta muche dey ni, rekhe diyechilo.

Delta table-o thik tai kore. Prottek bodol-er por purono version-ta rekhe deoa hoy. Tumi chaile version 0-r data dekhte paro, ba puro table-kei version 0-te firiye dite paro. Etai Time Travel.

## Repo-r example: version 0-r data pora

Repo-r code-e `orders_delta` table-ta prothome banano hoy, tarpor notun row append kora hoy. Tar age history dekha hoy:

```python
spark.sql(f"DESCRIBE HISTORY {TABLE}").select("version", "operation", "operationParameters").show(truncate=False)
```

**DESCRIBE HISTORY** mane "ei table-er bodol-er itihas dekhao". Output-e tumi dekhte pabe version 0-te ki hoyechilo (prothombar lekha), version 1-e ki hoyechilo (append), ar prottek bodol kokhon hoyechilo. Eta holo table-er diary — kobe ki bodol holo, sob lekha thake.

## Ager version-er data pora

Table-er ekhon-er data dekhte `spark.table(TABLE)` babohar koro. Kintu jodi version 0-r data dekhte chao — mane table bananor prothom din-er data — tahole:

```python
v0 = spark.read.format("delta").option("versionAsOf", 0).table(TABLE)
print("Version 0 rows:", v0.count())
```

Line by line:

1. **`spark.read.format("delta")`** — Delta format-e data porbo bolcho.
2. **`.option("versionAsOf", 0)`** — ekhanei asol kotha: "version 0-r data dao." **versionAsOf** mane "oi version-er somoy-er data". Number-ta bodle 1 dile version 1-r data pabe.
3. **`.table(TABLE)`** — kon table theke porbo, seta bola.
4. **`v0.count()`** — version 0-te mot koto row chilo, seta gono.

Eta shudhu *dekha* — table-er ekhon-er data bodlay na. Jemon purono photo dekhle ekhon-er photo-ta bodle jay na, temni version 0 pore dekhleo table ekhon jemon ache, temni thakbe.

## Somoy diyeo pora jay: timestampAsOf

Version number mone na thakle, somoy diyeo pora jay:

```sql
SELECT * FROM orders_delta TIMESTAMP AS OF '2026-12-10 10:00:00'
```

**TIMESTAMP AS OF** mane "oi somoy-e table-ta jemon chilo, temon dekhao." Jemon "gotokal sokal 10-tar somoy table-ta kemon chilo?" — eta audit-er somoy khub kaaje lage, jemon "kal dupure ei report-e koto row chilo?"

SQL-e `versionAsOf`-er bodole `TIMESTAMP AS OF` likhle hoy. Python-e `.option("timestampAsOf", "2026-12-10 10:00:00")` babohar koro.

## Table-ke ager version-e firiye deoa: RESTORE

Dekha ek kotha, ar firiye deoa arek kotha. Jodi notun data-ta bhul hoy — jemon bhul file append hoye geche — tahole puro table-ke ager version-e firiye dite paro:

```python
spark.sql(f"RESTORE TABLE {TABLE} TO VERSION AS OF 0")
print("After restore:", spark.table(TABLE).count(), "rows")
```

**RESTORE** mane "ager obosthay firiye dao". `TO VERSION AS OF 0` mane "version 0-te jemon chilo, temon kore dao." Eta chalale table abar version 0-r data-te fire jabe.

Mone rakho:

- RESTORE nijei ekta notun version banay — purono version-gulo muche jay na. Tai RESTORE korar poro tumi chaile abar ager-ta-te fire jete paro. Bhul kore RESTORE korleo bhoy nei.
- RESTORE-er poreo purono version-gulo dekha jay, jotokkhon na VACUUM chaliye purono file muche fela hoy. **VACUUM** niye porer concept-e (11) shikhbo.

## Chhoto example nije bhebe dekho

Bhabo `orders_delta` table-e prothome 100-ta order ache (version 0). Tarpor tumi 20-ta notun order append korle (version 1) — ekhon mot 120-ta row. Tarpor dekhle notun 20-ta row-tei bhul amount ache!

| Version | Ki holo | Mot row |
|---|---|---|
| 0 | Prothombar lekha holo | 100 |
| 1 | 20-ta notun row append holo (bhul data) | 120 |

Tumi ki korbe? `RESTORE TABLE orders_delta TO VERSION AS OF 0` chalalei table abar 100 row-te fire jabe — bhul 20-ta row ar thakbe na. Ar jodi shudhu dekhte chao bhul-ta kothay, tahole version 1-r data pore dekhte paro, table bodol na korei.

## Time Travel keno dorkar? Tin-te boro karon

| Karon | Simple mane |
|---|---|
| **Bhul thik kora** | Bhul data dhukle ager thik version-e fire jaoa jay — backup khujte hoy na. |
| **Audit / proman** | "Gotokal ei report-e ki chilo?" — jekono somoy-er data dekhiye proman kora jay. |
| **Porikkha (reproduce)** | Purono result abar banate chaile sei somoy-er data diye abar chalano jay. **Reproduce** mane "ager moto abar banano". |

## Try it yourself

Concept 09-er notebook-ta (baa notun notebook `10-time-travel`, Python) kholo, ar table-ta jodi na thake to age Concept 09-er step 2 chaliye banao. Tarpor:

1. History dekho — kon version-e ki hoyechilo:
   ```python
   spark.sql("DESCRIBE HISTORY default.orders_delta_deb").select("version", "operation", "timestamp").show(truncate=False)
   ```
2. Ekhon-er row count dekho, ar version 0-r row count dekho — duto ki alada?
   ```python
   print("Ekhon:", spark.table("default.orders_delta_deb").count(), "rows")
   v0 = spark.read.format("delta").option("versionAsOf", 0).table("default.orders_delta_deb")
   print("Version 0:", v0.count(), "rows")
   ```
3. Version 0 ar ekhon-er data pashapashi dekho — ki bodleche?
   ```python
   v0.show(5)
   spark.table("default.orders_delta_deb").show(5)
   ```
4. Bhul kore abar append koro (Concept 09-er step 4), tarpor RESTORE chaliye ager version-e fire jao:
   ```sql
   RESTORE TABLE default.orders_delta_deb TO VERSION AS OF 0
   ```
   Tarpor row count abar dekho — fire geche to?
5. History abar dekho — RESTORE-er jonno ekta notun version toiri hoyeche kina dekho.

## Aajker shaar kotha

| Shobdo | Simple mane |
|---|---|
| Time Travel | Delta table-er jekono purono version-er data dekha ba fire paoa |
| Version | Prottek bodol-er kromik number — 0, 1, 2... |
| DESCRIBE HISTORY | Table-er bodol-er itihas (diary) dekha |
| versionAsOf | Kono ekta version-er somoy-er data pora |
| TIMESTAMP AS OF | Kono ekta somoy-er data pora |
| RESTORE | Table-ke ager version-e firiye deoa |
| VACUUM | Purono file muche fela (porer concept-e shikhbo) |
| Audit | "Kobe ki chilo?" — tar proman dekha |
| Reproduce | Ager result abar eki bhabe banano |

## Repo example

Puro example code ekhane ache — Delta table banano, history dekha, version 0 pora, append, ar RESTORE:

👉 https://github.com/deb888/databricks-learning-study/blob/main/03-delta-lake/01_delta_tables.py

**Porer concept (11):** OPTIMIZE, ZORDER, VACUUM — table-ke jhatpat (fast) kora ar purono file poriskar kora.
