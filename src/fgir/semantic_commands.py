"""Semantic commands for A/B research-v2 work; heavy imports stay deferred."""

from .semantic_data import apply_semantic_source_checks, freeze_semantics, prepare_semantic_pilot, validate_semantics
from .semantic_evaluation import evaluate_semantics
from .semantic_review import render_semantics


COMMANDS = {"prepare-semantic-pilot", "prepare-semantic-train", "export-semantic-train", "export-generation-parsing", "merge-semantic-reviews", "audit-semantic-review", "apply-semantic-source-checks", "validate-semantics", "render-semantics", "freeze-semantics", "evaluate-semantics", "compare-semantics", "generate-semantics"}


def add_commands(commands):
    for name in sorted(COMMANDS):
        parser = commands.add_parser(name, help={
            "prepare-semantic-pilot": "select source-only val tasks without inventing language labels",
            "prepare-semantic-train": "independently sample source-only train work, never val/test",
            "export-semantic-train": "release verified train records with exclusions and exact byte identity",
            "export-generation-parsing": "save immutable pre-review model parses as predictions, never gold",
            "merge-semantic-reviews": "merge reviewer exports against an exact base, preserving conflicts",
            "audit-semantic-review": "report human review and phenomenon coverage gaps before freezing",
            "apply-semantic-source-checks": "apply source-bound assistant prechecks, never independent gold",
            "validate-semantics": "validate semantic spans, sources and review gates",
            "render-semantics": "create a portable offline image/semantic review board",
            "freeze-semantics": "freeze independently reviewed semantic diagnostics",
            "evaluate-semantics": "score semantic pairs, parsing and paraphrase retrieval separately",
            "compare-semantics": "compare fixed semantic runs with paired source-image bootstrap",
            "generate-semantics": "generate draft semantic candidates from a local language model",
        }[name])
        if name in ("evaluate-semantics", "compare-semantics"):
            parser.add_argument("--protocol", required=True)
            parser.add_argument("--runs" if name == "compare-semantics" else "--run", required=True,
                                **({"nargs": "+"} if name == "compare-semantics" else {}))
            parser.add_argument("--bootstrap-samples", type=int, default=1000)
        else:
            parser.add_argument("--bundle", default="data/prepared/flickr8k-v1")
            if name not in ("prepare-semantic-pilot", "prepare-semantic-train"):
                parser.add_argument("--samples", required=True)
            parser.add_argument("--data-root", **({} if name == "validate-semantics" else {"default": "data"}))
        if name != "validate-semantics":
            parser.add_argument("--output", required=True)
        if name in ("prepare-semantic-pilot", "prepare-semantic-train", "evaluate-semantics", "compare-semantics", "generate-semantics"):
            parser.add_argument("--seed", type=int, default=42)
        if name in ("prepare-semantic-pilot", "prepare-semantic-train"):
            parser.add_argument("--count", type=int, default=30 if name == "prepare-semantic-pilot" else 100)
            parser.add_argument("--code-revision", default="working-tree")
        elif name == "export-semantic-train":
            parser.add_argument("--training-audit")
            parser.add_argument("--check-only", action="store_true", help="report review/coverage gaps without writing a release")
        elif name == "merge-semantic-reviews":
            parser.add_argument("--reviews", nargs="+", required=True)
        elif name == "audit-semantic-review":
            parser.add_argument("--expected-source-count", type=int, default=30)
        elif name == "generate-semantics":
            parser.add_argument("--code-revision", default="working-tree")
            parser.add_argument("--model", default="Qwen/Qwen2.5-0.5B-Instruct")
            parser.add_argument("--prompts", default="configs/semantic/b-generation-prompts-v1.json")
            parser.add_argument("--limit", type=int, help="generate only the first N records")
            parser.add_argument("--no-download", action="store_true", help="refuse to download missing weights")
            parser.add_argument("--threads", type=int, default=4)
        elif name == "validate-semantics":
            parser.add_argument("--purpose", choices=("draft", "train", "eval"), default="draft")
        elif name == "freeze-semantics":
            parser.add_argument("--data-kind", choices=("real", "synthetic"), required=True)
            parser.add_argument("--test-access-notes", required=True)
        elif name == "apply-semantic-source-checks":
            parser.add_argument("--checks", required=True)


def execute(args):
    if args.command == "export-generation-parsing":
        from .semantic_parsing import export_generation_parsing
        return export_generation_parsing(args.samples, args.output)
    if args.command == "merge-semantic-reviews":
        from .semantic_review_intake import merge_semantic_reviews
        return merge_semantic_reviews(args.samples, args.reviews, args.bundle, args.data_root, args.output)
    if args.command == "audit-semantic-review":
        from .semantic_review_intake import audit_semantic_review
        return audit_semantic_review(args.samples, args.bundle, args.data_root, args.output, args.expected_source_count)
    if args.command == "prepare-semantic-train":
        from .semantic_train import prepare_semantic_train
        return prepare_semantic_train(args.bundle, args.data_root, args.output, args.count, args.seed, args.code_revision)
    if args.command == "export-semantic-train":
        from .semantic_train import export_semantic_train
        return export_semantic_train(args.samples, args.bundle, args.data_root, args.output, args.training_audit, args.check_only)
    if args.command == "prepare-semantic-pilot":
        return prepare_semantic_pilot(args.bundle, args.data_root, args.output, args.count, args.seed, args.code_revision)
    if args.command == "validate-semantics":
        return validate_semantics(args.samples, args.bundle, args.purpose, args.data_root)
    if args.command == "apply-semantic-source-checks":
        return apply_semantic_source_checks(args.samples, args.bundle, args.data_root, args.checks, args.output)
    if args.command == "render-semantics":
        return render_semantics(args.samples, args.bundle, args.data_root, args.output)
    if args.command == "freeze-semantics":
        return freeze_semantics(args.samples, args.bundle, args.data_root, args.output, args.data_kind, args.test_access_notes)
    if args.command == "generate-semantics":
        from .semantic_generation import LocalLmBackend, generate_semantics
        backend = LocalLmBackend(model_id=args.model, allow_download=not args.no_download, threads=args.threads)
        return generate_semantics(args.samples, args.bundle, args.data_root, args.output, backend,
                                  args.prompts, args.seed, args.code_revision, args.limit)
    if args.command == "compare-semantics":
        from .semantic_evaluation import compare_semantics
        return compare_semantics(args.protocol, args.runs, args.output, args.bootstrap_samples, args.seed)
    return evaluate_semantics(args.protocol, args.run, args.output, args.bootstrap_samples, args.seed)
