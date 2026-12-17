---
name: excalidraw-diagram
description: Create or edit editable Excalidraw scenes and PNG previews for architectures, workflows or retrieval concepts.
---

# Excalidraw Diagram

Choose the question the diagram answers. Trace actual calls in the relevant modules. Separate ingestion from query execution and distinguish optional branches with explicit labels. Keep trust boundaries visible. Use the [editable scene](../../../docs/architecture/assets/overview/retrieval.excalidraw) as a local example.

Use native shapes, independent text and arrows in a version 2 Excalidraw JSON document. Assign unique stable IDs. Keep connected labels and nodes together when moving them. Use consistent gaps, align edges and route connectors outside text. Label the meaning of color. Preserve unrelated elements and file references during edits.

Store a matching .excalidraw source and .png preview under assets/<page-name>/ beside the owning document. Use a local Excalidraw editor to export the scene at readable resolution with a solid background. Inspect the result at document width for clipping, crossings, direction and contrast. Link the preview with descriptive alt text and the editable file separately. If export is unavailable, state what remains unverified. Keep private diagrams offline.
