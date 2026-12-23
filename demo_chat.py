"""Offline by default. External parsing requires an explicit provider selection."""
import argparse
from src.conversation.conversation_manager import ConversationManager
from src.utils.config import Settings
from src.utils.logging_utils import configure

WELCOME = """
==========================================
     MOVIELENS AI MOVIE ASSISTANT
==========================================
Welcome! I can help you discover movies.
Try 'I like Shutter Island', 'Action after 2010', 'No horror',
'I have seen the first one' or 'Why did you recommend number 2?'
Type /help for available commands. Type /exit to leave.
"""


def main():
    configure()
    parser = argparse.ArgumentParser()
    parser.add_argument("--user-id",type=int)
    parser.add_argument("--provider",choices=["rule_based","openai","ollama"])
    args = parser.parse_args()
    try:
        settings = Settings.load()
        manager = ConversationManager(provider=args.provider,settings=settings)
        if args.user_id is not None and args.user_id not in manager.engine.pop.seen:
            parser.error("Unknown MovieLens user. Omit --user-id for anonymous mode.")
        sid = manager.start_session(args.user_id)
    except (OSError,ValueError):
        print("Check configuration and the Phase 3 artifacts.")
        return
    print(WELCOME)
    provider = manager.parser.provider
    if not provider.health_check():
        print("Provider unavailable. Offline fallback active.")
        manager.parser.provider = manager.parser.local
    elif provider.name!="rule_based":
        print("Unrecognized messages may be sent to",provider.name)
    try:
        while True:
            text = input("You > ").strip()
            if text.lower()=="/exit":
                break
            answer = manager.chat(sid,text)
            for warning in answer.warnings:
                print(warning)
            print("Assistant >",answer.message)
            for number,option in enumerate(answer.clarification_options,1):
                print(f"{number}. {option}")
            for row in answer.recommendations:
                print(f"{row.rank:2}. {row.title} | {', '.join(row.genres) or 'Genres unknown'}")
                print("    "+row.explanation)
            print("Active filters",answer.active_filters or "none")
    except (EOFError,KeyboardInterrupt):
        pass
    except KeyError:
        print("Session expired. Restart the demo.")
    finally:
        manager.end_session(sid)


if __name__=="__main__":
    main()
