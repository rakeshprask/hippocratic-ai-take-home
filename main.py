import argparse

from _client import is_offline, set_offline
from metrics import format_for_judge
from orchestrator import revise_from_feedback, run_pipeline


def main() -> None:
    parser = argparse.ArgumentParser(description="Bedtime story generator")
    parser.add_argument("--debug", action="store_true")
    parser.add_argument(
        "--length", choices=["short", "medium", "long"], default="medium"
    )
    parser.add_argument(
        "--offline",
        action="store_true",
        help="Force the deterministic no-network stub (default if no API key).",
    )
    args = parser.parse_args()
    if args.offline:
        set_offline(True)
    if is_offline():
        print("[offline mode: deterministic stub, no live model]\n")

    request = input("What should tonight's story be about? ")
    result = run_pipeline(request, length_hint=args.length)
    print("\n" + result.story)

    while result.spec and result.tier != "CONCERNING":
        try:
            feedback = input("\nWant a change? Describe it, or press Enter to finish: ").strip()
        except EOFError:
            break
        if not feedback:
            break
        result = revise_from_feedback(result.story, result.spec, feedback)
        print("\n" + result.story)
        if result.tier == "CONCERNING":
            break

    if args.debug:
        print()
        if result.metrics:
            print(format_for_judge(result.metrics))
        print(f"Tier: {result.tier} | automatic revisions: {result.revision_count}")


if __name__ == "__main__":
    main()
