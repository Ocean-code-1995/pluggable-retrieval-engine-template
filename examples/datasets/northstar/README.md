# Northstar Industries

Northstar is a fictional organization. All policies, product specifications, names and questions here are synthetic. The collection contains 15 pages, five documents, 81 prepared chunks and 40 judged queries.

**Start with the [employee handbook](documents/employee_handbook.docx).** On its first page, find Annual Leave. Compare that paragraph with the third record in [chunks.json](processed/chunks.json), then read the [ranked REST hit](expected/retrieval_results.json) and [agent evidence](expected/agent_evidence.json). All three identify `employee-handbook-annual-leave-001`.

| Source | Language | Chunks | Example to inspect |
|---|---|---:|---|
| [Employee handbook](documents/employee_handbook.docx) | English | 18 | Course approval splits into two parts |
| [Travel policy](documents/travel_policy.docx) | English | 16 | Breakfast, lunch and dinner deductions retain column names |
| [IT security guide](documents/it_security_policy.docx) | English | 16 | VPN access and a checklist |
| [Product catalog](documents/product_catalog.docx) | German | 15 | Atlas Mini and Atlas Pro have different storage capacities |
| [Remote work policy](documents/remote_work_policy.docx) | English | 16 | Home equipment and international work share terms with other policies |

Run from the repository root with Python 3.12, uv and Make.

```sh
make setup
make dataset-validate
make dataset-demo
make dataset-demo QUERY="Wie viele Messwerte speichert der Atlas Mini?"
make benchmark DATASET=northstar
```

The [manifest](manifest.json) maps Word files to languages and records the processing policy. [Documents](processed/documents.json) are readable extraction records. Ingest [prepared JSONL](processed/chunks.jsonl) to preserve this exact segmentation. The content of each line matches the corresponding array record.

The [questions](evaluation/queries.json) and [relevance judgments](evaluation/relevance.json) share query IDs. There are 37 answerable questions and three intentionally unsupported ones. The first question supplies the default demonstration. Each answerable question has one judged passage. Expected answers help humans review relevance. The benchmark scores passage IDs only.

[Trace a passage through retrieval](../../../docs/tutorials/from-word-to-retrieval.md) or [create another dataset](../../../docs/tutorials/creating-a-dataset.md).
