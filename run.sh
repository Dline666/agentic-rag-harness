#!/bin/bash
cd "$(dirname "$0")"
uv run python -m agentic_rag_harness.main "$@"
