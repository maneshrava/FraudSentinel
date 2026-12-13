"""Command-line entry point for Phase 16 training."""

from .training import train_candidate_artifact


if __name__ == "__main__":
    metadata = train_candidate_artifact()
    print(
        "Artifact and metadata created:",
        metadata["artifact_version"],
        metadata["threshold"]["status"],
    )
