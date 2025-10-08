# Informatica Metadata Toolkit

This repository provides a lightweight toolkit for translating Informatica exports into JSON/graph metadata and, optionally, dbt model stubs via LLM calls.

## Setup

1. Create and activate a Python virtual environment.
2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. (Optional) Configure LLM access by exporting `OPENAI_API_KEY`. When the key is absent, the toolkit emits stub SQL so you can still exercise the pipeline.

## Usage

Convert a PowerCenter export (XMT/XML) into JSON, graph metadata, and LLM-generated model stubs:

```bash
python -m inftodbt.cli complex_informatica.xml --out generated_assets
```

Key options:

- `--flavor imx` – process IMX exports instead of PowerCenter.
- `--skip-llm` – emit only the JSON/graph artefacts (no model generation).
- `--model` – override the OpenAI model identifier when LLM generation is enabled.

The CLI creates the following structure inside the output directory:

- `metadata/` – compact JSON describing sources, transformations, and connectors.
- `graphs/` – simple adjacency lists capturing transformation lineage.
- `models/` – dbt SQL stubs produced by the LLM client (or placeholders when no API key is configured).

You can also consume the library modules directly:

- `powercenter_converter.py` / `imx_converter.py` turn XML exports into JSON IR.
- `powercenter_graph.py` / `imx_graph.py` build graph representations from the IR.
- `powercenter_planner.py` / `imx_planner.py` derive staging/intermediate/mart model plans and invoke the corresponding LLM clients.

## Extending the toolkit

The current LLM clients (`powercenter_llm.py`, `imx_llm.py`) default to stubbed SQL. Plug in your preferred provider by enriching those modules with real prompt/response handling or by replacing them with deterministic generators tailored to your environment.
