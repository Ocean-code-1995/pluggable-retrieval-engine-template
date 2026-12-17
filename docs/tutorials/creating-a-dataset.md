# Create a reference dataset

Choose a unique lowercase name such as `field_notes`. The resolver checks `examples/datasets/` first and then `data/datasets/`. Only commit synthetic examples. The repository ignores the top-level data and storage directories. Keep private raw files, processed data, evaluation notes and benchmark reports there. Git ignore rules do not prevent transmission to external providers. Use a local embedding profile for private inputs.

## Prepare the folder

```sh
mkdir -p data/datasets/field_notes/{documents,evaluation,expected}
cp examples/datasets/northstar/manifest.json data/datasets/field_notes/
```

Edit the [manifest](../../examples/datasets/northstar/manifest.json) to set the directory name, organization, revision, languages and filename map. Mark private source material with `"synthetic": false`. Use lowercase DOCX filenames containing letters, digits, underscores or hyphens. The processor converts underscores to hyphens in document IDs. Avoid collisions. Keep the conventional processed and evaluation paths. The [manifest model](../../examples/datasets/schema.py) validates these fields independently of the ingestion contracts.

Place your documents under documents/. Use Word’s Title, Heading 1, Heading 2, Normal and List Bullet styles. Start with Heading 1 and avoid skipping levels. Use simple tables with a header row. The reference extractor reads the document body in order. It does not interpret text boxes, tracked edits, embedded images or complex merged tables.

For a reproducible synthetic fixture, add matching source/*.txt outlines. Each first line becomes the title. Start page headings with `# `, subsections with `## `, list entries with `- ` and two-column table rows with `|left|right`. Use one paragraph per line. Only run `make dataset-generate DATASET=field_notes` to replace synthetic documents from these outlines.

## Process and judge

Run `make dataset-process DATASET=field_notes`. Review the generated files. The chunk ID uses document name, normalized leaf heading and ordinal within that heading. These IDs are deterministic for the same input. Changes to order or headings can reassign IDs. Increment the version, review judgments and rebuild in a fresh index after structural edits. A simple upsert leaves omitted IDs in place.

Write evaluation/queries.json following the [reference questions](../../examples/datasets/northstar/evaluation/queries.json). Give each question a unique query_id, query, language, category and expected_answer. Optional string filters apply before ranking. Set the expected answer to null when no passage supports the question. In evaluation/relevance.json map each query_id to an array of relevant chunk IDs, using an empty list for unsupported questions. Check each label against the Word source independently of any model ranking.

```sh
make dataset-validate DATASET=field_notes
make dataset-demo DATASET=field_notes
make benchmark DATASET=field_notes
```

Use a representative, unfiltered question as the first entry for the demo. To save a reviewed example, run `.venv/bin/python -m examples.datasets.demo field_notes configurations/local.yaml --save`. This overwrites the two expected response files. Never commit private passages, logs or credentials.
