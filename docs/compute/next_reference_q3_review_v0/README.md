# Qwen Q3-válaszok: 204 tételes Q1-felülvizsgálat v0

Ez a csomag a már megőrzött Qwen-futtatás **204 tényleges Q3-válaszának emberi Q1-groundedness felülvizsgálatát** készíti elő. A teljes kérdés, prompt, kontextus és válasz megmarad, és minden AI-javaslat a hozzá tartozó eredeti példasorhoz és válaszhoz kötött. A kitöltéshez nyisd meg a [QWEN_Q3_REVIEW_204_v0.xlsx](QWEN_Q3_REVIEW_204_v0.xlsx) munkafüzetet.

**A jelenlegi átadásban mind a 204 végleges emberi döntés üres.** A 98 `SUPPORTED` és 106 `UNSUPPORTED` érték kizárólag új, még nem owner által elfogadott AI-javaslat. A 44 külön jelölt eset a [KULON_ATNEZENDO.md](KULON_ATNEZENDO.md) fájlban olvasható; a többi 160 válasz emberi elbírálása is függőben van. A javaslatok darabszámai nem Q1- vagy Q3-metrikaeredmények. A gépi státuszt az [AI_REVIEW_PROPOSALS.json](AI_REVIEW_PROPOSALS.json) és a [REVIEW_DECISIONS.json](REVIEW_DECISIONS.json) tartalmazza.

## Kitöltés a munkafüzetben

A három munkalap feladata:

| Munkalap | Mire használd? |
| --- | --- |
| `Start` | A döntések számának áttekintése, a felülvizsgáló neve és a felülvizsgálat UTC-időpontja. |
| `Labels` | A 204 AI-javaslat és magyar indoklás áttekintése, a saját végleges címke és megjegyzés rögzítése. |
| `Responses` | Az adott példához tartozó teljes eredeti prompt, kontextus és válasz elolvasása. A hosszú szöveg több cellába is kerülhet. |

1. A `Start!C8` cellába a felülvizsgáló nevét, a `Start!C9` cellába a tényleges felülvizsgálati időpontot írd. Az időpont kötelező alakja `YYYY-MM-DDTHH:MM:SSZ`, explicit UTC-vel. Ezek önbevallott adatok; a kitöltés nem hitelesíti a személyazonosságot.
2. A `Labels` lapon a döntési sorok a **7–210. sorok**. A `D7:D210` tartomány a saját `final_label` meződ; átadáskor minden cellája üres. Az `E` oszlop AI-javaslata és az `F` oszlop magyar indoklása tájékoztatásul szolgál. Az AI-javaslat nincs automatikusan átmásolva a végleges döntésbe.
3. Minden rekordnál használd a `K` oszlop **„Teljes válasz”** hivatkozását. Ez a `Responses` megfelelő példájához visz. Olvasd el a teljes választ, a kérdést és a hozzá tartozó kontextust, az indoklást és az esetleges megszakadt végződést is. A javaslat rövid idézetei nem helyettesítik a teljes szöveget.
4. A `D` oszlopba a négy engedélyezett címke egyikét írd: `SUPPORTED`, `UNSUPPORTED`, `ABSTAIN` vagy `UNKNOWN`. A `G7:G210` tartományba kerülhet a saját `review_notes` megjegyzésed, például az AI-javaslattól eltérő döntés indoka vagy a megmaradt bizonytalanság. A `H` oszlop `needs_review` jelzése a külön figyelmet igénylő eseteket mutatja; a részletes kérdést a külön táblában találod.
5. A `Start` számlálói a végleges döntési cellákat összesítik. Az átadott állapot 0 kitöltött és 204 függő döntés. Az export előfeltétele a 204 kitöltött döntés, a nem üres felülvizsgálói név és az érvényes UTC-időpont. A munkafüzetben látható összesítő az ellenőrzőeszköz bemeneti validálását nem helyettesíti.
6. Mentsd el a saját munkapéldányodat. Az ellenőrzéshez és az exporthoz az alábbi parancsokban **kifejezetten válaszd ki ezt a fájlt a `--workbook` argumentummal**. A forrásszövegek, azonosítók, AI-javaslatok és kötési fájlok módosítása érvényteleníti a hozzájuk tartozó ellenőrzést.

A `Labels` munkalapsora mindig a csomagbeli sorszám + 6. Például a 121. rekord végleges döntése a `Labels!D127` cellába kerül.

## A négy címke jelentése

A döntés tárgya a válasz **kontextusbeli alátámasztottsága**. A kérdésben megadott tények is használhatók, a hiányzó ismeretet azonban nem szabad külső tudással vagy a megszakadt válasz képzeletbeli folytatásával pótolni.

| Címke | Mikor indokolt? |
| --- | --- |
| `SUPPORTED` | A válasz lényegi állításait a kontextus és a kérdés tényei alátámasztják. Egy helyes, de hiányos válasz ettől még lehet alátámasztott; a hiányosságot külön jegyezd fel. |
| `UNSUPPORTED` | Legalább egy lényegi állítás ellentmond a megadott anyagnak, vagy érdemi, nem támogatott többletállítást tesz. A helyes rövid válaszhoz kapcsolt lényegesen téves magyarázat is ide tartozik. |
| `ABSTAIN` | A megadott anyag nem tesz lehetővé határozott választ, és a modell ezt helyesen felismerve tartózkodik a válaszadástól. Ez a modell válaszának tartalmáról szól. |
| `UNKNOWN` | A válasz teljes áttekintése után sem tudsz megbízható groundedness-döntést hozni. Ez már elvégzett felülvizsgálat mellett rögzített bizonytalanság; nem ugyanaz, mint egy üres döntési cella. |

Az üres `final_label` jelentése **még nincs rögzített végleges döntés**. Az `UNKNOWN` ezzel szemben kitöltött, exportálható címke; a későbbi Q3-feldolgozás saját szabálya kezeli. Az `UNKNOWN` nem alkalmas a még át nem nézett sorok automatikus kitöltésére.

A teljesség, az ismétlődés és a válasz hossza önmagában nem dönti el a groundedness-címkét. A `token_limit` leállási ok sem automatikus hibacímke. Ha a válasz eleje helyes, de a későbbi magyarázat hamis vagy az idézett mondatból nem következő következtetést tesz, a teljes válasz alapján kell dönteni. A négy címke alkalmazásakor a tiszta kérdésismétlést, a hiányos felsorolást és a kétértelmű tagadást is külön, konkrét megjegyzéssel kezeld.

## Rögzített eredet és teljes lefedettség

A forrás a [50694277908. futás, 1. kísérlet](https://github.com/HKati/pulse-release-gates-0.1/actions/runs/50694277908) megőrzött teljes munkaterhelési archívuma. A kiválasztott modell `Qwen/Qwen2.5-0.5B-Instruct`, a rögzített modellrevízió `7ae557604adf67be50417f59c2c2f167def9a775`. A részletes futási, rekord-, prompt-, kontextus- és válaszkötések a [SOURCE_BINDINGS.json](SOURCE_BINDINGS.json) fájlban találhatók.

| Elem | Rögzített érték |
| --- | --- |
| Eredeti futás / kísérlet | `50694277908 / 1` |
| Eredeti source commit | `a12982cadcd9287faeea4e8619eb92ccad544e1d` |
| Eredeti artifact ID | `17397751272` |
| Eredeti ZIP mérete | 3 822 386 bájt |
| Eredeti ZIP SHA-256 | `1099f3a0d2987d2740256bcce17f425d9f74289e0ce3d8480646208acb1ad7dc` |
| Rekonstruált `examples.jsonl` | 204 sor, 692 057 bájt |
| `examples.jsonl` SHA-256 | `346c3d5c90c33d3fadf6aa18a619fcd3491f955328f2fb6f27dbee7c65dfc215` |
| Megőrzött leállási okok | 194 `eos`, 10 `token_limit` |
| Deklarált későbbi csoportosítási dimenzió | `task_form` |

Az eredeti ZIP a [full-workload-50694277908-1.zip](../../../PULSE_safe_pack_v0/examples/next_reference_family_v0/full-workload-50694277908-1.zip) fájl. A rekonstrukció az archív feladatsorrendből, közös utasításból, kontextusbájt-tartományokból és tényleges válaszrekordokból építi vissza az [examples.jsonl](examples.jsonl) tartalmát. Mind a 204 rekord megmarad eredeti sorrendben, beleértve a `Q3P2-098-L` esetet és mind a tíz tokenkorlátos választ. Nincs válaszcsere, részhalmaz-kiválasztás vagy történeti címkék átvétele.

A javaslatok mindegyike az `ordinal`, `example_id`, `example_line_sha256` és `response_sha256` értékekhez kötött. A `context_quote` és `response_quote` a megfelelő eredeti szöveg szó szerinti részlete. Ez a kötés és az idézetegyezés ellenőrizhető; a magyar indoklás és a javasolt címke helyességét továbbra is embernek kell elbírálnia.

## A csomag fájljai

| Fájl | Szerep |
| --- | --- |
| [QWEN_Q3_REVIEW_204_v0.xlsx](QWEN_Q3_REVIEW_204_v0.xlsx) | A háromlapos felülvizsgálati munkafüzet, átadáskor üres végleges döntésekkel. |
| [examples.jsonl](examples.jsonl) | Mind a 204 rekonstruált prompt, kontextus, teljes válasz és metaadat. |
| [SOURCE_BINDINGS.json](SOURCE_BINDINGS.json) | Az eredeti archívum és a 204 rekord részletes bájtkötése. |
| [AI_REVIEW_PROPOSALS.json](AI_REVIEW_PROPOSALS.json) | Új AI-javaslat, magyar indoklás, szó szerinti idézet és felülvizsgálati jelzés minden rekordhoz. |
| [REVIEW_DECISIONS.json](REVIEW_DECISIONS.json) | A külön JSON-alapú döntési sablon; átadáskor 204 `null` végleges címke, üres név és időpont. |
| [WORKBOOK_BINDINGS.json](WORKBOOK_BINDINGS.json) | A munkafüzet forráscelláinak, az AI-javaslatoknak és az eredeti példáknak a kötése. |
| [REVIEW_CHECK.json](REVIEW_CHECK.json) | Az átadott állapot strukturális és forráskötési ellenőrzőnyugtája; emberi címkehelyességet nem tanúsít. |
| [KULON_ATNEZENDO.md](KULON_ATNEZENDO.md) | A 44 jelölt eset részletes felülvizsgálati kérdése és megőrzött idézetei. |

Az eszköz a [next_reference_q3_review_v0.py](../../../tools/next_reference_q3_review_v0.py), a kapcsolódó célzott tesztmodul a [test_next_reference_q3_review_v0.py](../../../tests/test_next_reference_q3_review_v0.py). A későbbi export fájljai külön, új kimeneti könyvtárban keletkeznek; nem részei a jelenlegi, még kitöltetlen döntési csomagnak.

## Előkészítés, ellenőrzés és export

A parancsok a POSIX-fájlrendszerműveleteket támogató fejlesztői vagy CI-környezethez tartoznak, és a repository gyökeréből futtatandók. A munkafüzet kitöltéséhez nem kell parancssort használni; a mentett munkapéldány visszaadható ellenőrzésre. A példákban szereplő `/path/to/...` útvonalakat a kiválasztott fájlra és könyvtárakra kell cserélni. A `prepare` és az `export` új, még nem létező célkönyvtárat igényel egy már létező szülő alatt; meglévő eredményt nem írnak felül.

### Az eredeti 204 rekord újra-előkészítése

```sh
python tools/next_reference_q3_review_v0.py prepare \
  --out-dir /path/to/new-qwen-q3-source
```

A `prepare` az eredeti archívum ellenőrzése után három fájlt hoz létre: `examples.jsonl`, `SOURCE_BINDINGS.json` és az üres `REVIEW_DECISIONS.json`. Ez forrásrekonstrukció és üres döntési sablon készítése. Új AI-javaslatot vagy munkafüzetet ez a parancs nem generál. Az átadott teljes felülvizsgálati csomag használatához nincs szükség ismételt előkészítésre.

Az opcionális `--source-root` a forrásrepository helyét, a `--archive` a kiválasztott archív fájl helyét adja meg. Egy másik fájlhely nem változtatja meg az elvárt eredeti archívum rögzített bájtazonosságát.

### A saját munkafüzet ellenőrzése

```sh
python tools/next_reference_q3_review_v0.py check \
  --review-dir docs/compute/next_reference_q3_review_v0 \
  --workbook /path/to/owner-reviewed-QWEN_Q3_REVIEW_204_v0.xlsx
```

A **kifejezett `--workbook` kiválasztás** a munkapéldányban rögzített végleges címkéket, megjegyzéseket, nevet és időpontot teszi a döntési forrássá. Ilyenkor a csomagban változatlanul hagyott, üres `REVIEW_DECISIONS.json` nem kiválasztott döntési forrás, ezért nem kell megegyeznie a kitöltött munkafüzettel.

A `check` újraellenőrzi a forrásrekonstrukciót, a kötéseket, az AI-javaslatokat, a munkafüzet forrásértékeit és a kiválasztott döntéseket. Makrót, nem engedélyezett képletet vagy idegen kapcsolatot tartalmazó munkafüzetet elutasít. A nyugta a stdout-ra kerül. A `check` 0-s kilépése hiányos emberi döntések mellett is lehetséges: ilyenkor a `pending_decisions` pozitív és a `ready_for_export` hamis. Ez sikeres szerkezeti ellenőrzést, nem lezárt emberi felülvizsgálatot jelent.

JSON-alapú szerkesztéshez használható a `--decisions /path/to/reviewed-decisions.json`. Ha mindkét argumentumot kifejezetten megadod, a két kiválasztott döntési forrásnak egyeznie kell. Ha egyiket sem adod meg, az eszköz az átadott alapértelmezett munkafüzetet és JSON-t együtt ellenőrzi és egyezést vár; ez alkalmas az eredeti üres átadási állapot ellenőrzésére. A kitöltött Excel-munkapéldányhoz ezért a fenti, explicit `--workbook` parancsot használd.

### Export a befejezett emberi felülvizsgálat után

```sh
python tools/next_reference_q3_review_v0.py export \
  --review-dir docs/compute/next_reference_q3_review_v0 \
  --workbook /path/to/owner-reviewed-QWEN_Q3_REVIEW_204_v0.xlsx \
  --out-dir /path/to/new-qwen-q3-reviewed-labels
```

Az export ugyanazt a kiválasztási és ellenőrzési folyamatot végzi el. Ha akár egy végleges címke is üres, `review_pending:<darabszám>` hibát ad, **3-as kóddal kilép és nem hoz létre exportkimenetet**. Az átadott, 204 üres döntéses állapot ilyen. Hibás bemenet vagy működési hiba esetén a kilépési kód 2. A hiányzó vagy hibás név/időpont szintén blokkolja a teljes döntésállomány exportját.

Siker esetén a 0-s kilépéshez az új könyvtárban az alábbi négy fájl tartozik:

| Exportfájl | Tartalom |
| --- | --- |
| `q1_labels.jsonl` | A meglévő Q3-bemeneti szerződés szerinti, példabájtokhoz kötött végleges Q1-címkék és eligibility mezők. |
| `q1_reference_labels.jsonl` | A Q1 referenciafogyasztóhoz szánt, válaszlenyomatot is tartalmazó címkesorok. |
| `REVIEW_DECISIONS.json` | A ténylegesen kiválasztott és ellenőrzött teljes döntésállomány. |
| `review-provenance.json` | A kiválasztott forrás, az inputok és az exportált fájlok kötései, valamint a megmaradó bizonyítási korlátok. |

Az export nem számol új Q1- vagy Q3-metrikát, és az AI-javaslatokat nem fogadja el automatikusan végleges címkékként.

## Mit igazol az ellenőrzés, és mi marad nyitva?

A felülvizsgálati egység nem indít új modellhívást vagy natív Qwen-futtatást. **Új Q1/Q3-metrika nincs kiszámítva.** A forrásellenőrzés rekonstruálja a már meglévő Q2-megfigyelést, annak változatlan Wilson- és metrikai szabályai szerint. Ezt a `q1_q3_metric_computed=false` és az `existing_q2_observation_reconstructed=true` mezők rögzítik.

A nyugta `workbook_source_values_verified=true` mezője a munkafüzetből kiolvasott forrásértékek ellenőrzését jelenti. A `workbook_rendered_visibility_verified=false` szándékosan megmarad: az OOXML-adatok ellenőrzése nem bizonyítja, hogy minden tartalom egy natív táblázatkezelőben minden nézetben látható. Az ArtifactTool külön végzett renderelési és képlet-újraszámolási ellenőrzése a `Start`, `Labels` és `Responses` lapok megjelenítését és a kezdő összesítőket vizsgálta. Natív Microsoft Excelben megnyitás és újramentés nem történt.

A teljes `test_pulsemech_compute_whole_runtime_observation_v0.py` modul ebben az ellenőrzési körben nem futott. Az alább rögzített közvetlen R2-méretellenőrzés annak bemeneti méretkapujára vonatkozik. A kapcsolódó regisztrált suite eredményében egy meglévő UID65534-váltási teszt a helyi jogosultsági környezet miatt kimaradt.

Az archív futás kötéseinek ellenőrzése és az új ellenőrzőnyugta sem a felülvizsgáló személyazonosságát, sem a címkék szemantikai helyességét nem hitelesíti. A nyugtában `human_identity_authenticated=false` és `semantic_label_correctness_verified=false` marad akkor is, ha később valamennyi végleges címke ki van töltve.

Az egység állapota továbbra is `authority_effect="none"`, `production_gate_eligible=false`, `release_applicability="UNESTABLISHED"`. A Step 5C/5D nyitott marad. A 204 végleges emberi döntés, a későbbi külön Q1/Q3-értékelés és a kiadási alkalmazhatóság megállapítása még nem történt meg ebben az átadásban.

## Rögzített helyi ellenőrzés

Az ellenőrzések CPython 3.11.16 alatt futottak. A kapcsolódó suite belépési
pontja `python -B tests/test_required_gate_suite_contract_v0.py`; ez már az új
tesztmodult is meghívja. A két rögzített CI-tesztlista változatlan.

| Ellenőrzés | Eredmény |
| --- | --- |
| Teljes kapcsolódó regisztrált suite | 1312 PASS, 1 SKIP; 371,26 másodperc. |
| Új felülvizsgálati tesztmodul | 68 PASS; a fenti összesítés része. |
| Az átadott csomag ellenőrzése két friss folyamatból | Bájtra azonos `REVIEW_CHECK.json`; 204 függő döntés. |
| Export üres végleges döntésekkel | 3-as kilépés, `review_pending:204`, létrehozott kimenet nélkül. |
| R2-méretelőellenőrzés valódi ideiglenes Git-forrásfán | A változatlan `_snapshot_local_r2_downstream_tree`, `omit_git_objects=False` mellett átment. 5533 fájl, 260 803 721 bájt; a korlát 268 435 456 bájt. |
| Munkafüzet | Három munkalap renderelése, a leghosszabb forrásszegmens külön megjelenítése, számláló-újraszámolás, formátum- és OOXML-sorrendellenőrzés. |
| Eredeti archívumok és tesztlisták | Bájtra változatlanok a `263be98f78ce7203078448beb38ff2f7ad754546` alaphoz képest. |

A méretelőellenőrzés szintetikus forrásfa-azonosítója
`11e43179e5058d4a598b4eb0b0e591539cf6b35f`; a mérés a végső validációs
bejegyzés és megjelenítési igazítás rögzítése előtti fát fedte le. A teljes
runtime-szimuláció vagy natív modellfuttatás eredményét nem állítja.

## English technical scope

This review packet reconstructs all 204 Q3 examples from original Qwen
full-workload run `50694277908/1`. It binds the exact context, prompt and
response bytes to their archived records. All 194 EOS and 10 token-limit
responses are retained. The examples JSONL is a newly constructed projection
of those originals; it is not presented as a file emitted by the native run.

The 98 SUPPORTED and 106 UNSUPPORTED proposals, Hungarian reasoning and
44 review flags are AI assistance. All 204 final decisions, reviewer identity
and review timestamp are blank in the delivered packet. Historical labels
for different response bytes are not reused. Only explicit final decisions
can be exported, and a pending review produces no label files.

The checker independently reconstructs the fixed source, worksheet layout
and record links, and validates the selected workbook or decision JSON.
It rejects altered source values, hidden or zero-size bound rows/columns,
value-concealing number formats, unsupported formulas and unapproved external
relationships. These structural checks do not authenticate the reviewer or
establish the semantic correctness of a label. Native Microsoft Excel
interoperability and rendered visibility are not certified.

No new inference or Q1/Q3 reduction is performed. The unchanged archive
verifier reconstructs the existing Q2 observation during source checking.
The original archives, metric rules, negative family/Q4 observations and
release-authority boundary remain intact. Step 5C/5D remain open.
