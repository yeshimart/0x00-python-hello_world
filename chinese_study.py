#!/usr/bin/env python3
"""Simple Chinese vocabulary study helper."""

from random import shuffle

VOCAB = [
    {"hanzi": "你好", "pinyin": "nǐ hǎo", "english": "hello"},
    {"hanzi": "谢谢", "pinyin": "xiè xie", "english": "thank you"},
    {"hanzi": "再见", "pinyin": "zài jiàn", "english": "goodbye"},
    {"hanzi": "请", "pinyin": "qǐng", "english": "please"},
    {"hanzi": "对不起", "pinyin": "duì bu qǐ", "english": "sorry"},
    {"hanzi": "是", "pinyin": "shì", "english": "to be / yes"},
    {"hanzi": "不是", "pinyin": "bú shì", "english": "not / is not"},
]


def run_quiz() -> None:
    """Run a short English-to-Chinese quiz."""
    cards = VOCAB.copy()
    shuffle(cards)

    print("Chinese Study Quiz")
    print("Type the Hanzi or pinyin. Type 'q' to quit.\n")

    score = 0
    for i, card in enumerate(cards, start=1):
        answer = input(f"{i}. '{card['english']}' in Chinese: ").strip().lower()
        if answer == "q":
            break

        acceptable = {card["hanzi"].lower(), card["pinyin"].lower()}
        if answer in acceptable:
            score += 1
            print("✅ Correct!\n")
        else:
            print(f"❌ Not quite. {card['english']} = {card['hanzi']} ({card['pinyin']})\n")

    print(f"Final score: {score}/{len(cards)}")


if __name__ == "__main__":
    run_quiz()
