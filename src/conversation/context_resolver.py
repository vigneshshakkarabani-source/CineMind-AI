"""Resolve references against a frozen display, before any scoring."""
import re
from .schemas import MovieReference

NUMBERS = "one two three four five six seven eight nine ten".split()
ORDINALS = "first second third fourth fifth sixth seventh eighth ninth tenth".split()


class ContextResolver:
    def references(self,text):
        text = text.lower()
        group = re.search(r"\bfirst (\d+|two|three|four|five)\b",text)
        if group:
            word = group[1]
            n = int(word) if word.isdigit() else NUMBERS.index(word)+1
            if not 1<=n<=20:
                raise ValueError("Invalid group size")
            return [MovieReference(position=i+1) for i in range(n)]
        pattern = r"\b(?:number\s*|#)("+ "|".join(NUMBERS)+r"|\d+)\b|\b("+"|".join(ORDINALS)+r"|last)\b"
        refs = []
        for number,order in re.findall(pattern,text):
            if number:
                pos = int(number) if number.isdigit() else NUMBERS.index(number)+1
            else:
                pos = "last" if order=="last" else ORDINALS.index(order)+1
            refs.append(MovieReference(position=pos))
        if not refs and re.search(r"\b(it|this|that|previous suggestion|next film|next movie)\b",text):
            refs.append(MovieReference(position="ambiguous"))
        return refs

    def resolve(self,reference,ids):
        if not ids:
            raise ValueError("Ask for recommendations first.")
        pos = reference.position
        if pos=="ambiguous":
            if len(ids)>1:
                raise ValueError("Which displayed movie do you mean?")
            pos = 1
        if pos=="last":
            return ids[-1]
        if pos>len(ids):
            raise ValueError("Choose a number from the displayed list.")
        return ids[pos-1]
