
from src.agents.graph import run_agent


def main():
    print("=" * 60)
    print("AI RESEARCH & REPORT AGENT")
    print("=" * 60)

    query = input("\nEnter your research topic: ").strip()

    if not query:
        print("Please enter a research topic.")
        return

    print("\nAgent is working...\n")

    try:
        result = run_agent(query)

        print("\n" + "=" * 60)
        print("RESEARCH ANSWER")
        print("=" * 60)

        print(result["answer"])

        print("\n" + "=" * 60)
        print("REFERENCES")
        print("=" * 60)

        for index, source in enumerate(
            result["sources"],
            start=1
        ):
            print(f"\n[{index}] {source['title']}")
            print(source["url"])

    except Exception as error:
        print(f"\nAgent Error: {error}")


if __name__ == "__main__":
    main()
