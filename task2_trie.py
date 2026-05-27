from __future__ import annotations

from typing import Any

from trie import CountingTrie, Trie


class Homework(Trie):
    def __init__(self) -> None:
        super().__init__()
        self._suffix_trie = CountingTrie()
        self._words: set[str] = set()

    def put(self, key: str, value: Any = None) -> None:
        self._validate_key_for_put(key)
        is_new_word = key not in self._words

        super().put(key, value)

        if is_new_word:
            self._words.add(key)
            self._suffix_trie.put(key[::-1])

    def count_words_with_suffix(self, pattern: str) -> int:
        self._validate_pattern(pattern)
        return self._suffix_trie.count_words_with_prefix(pattern[::-1])

    def has_prefix(self, prefix: str) -> bool:
        self._validate_pattern(prefix)
        if prefix == "":
            return bool(self._words)

        current = self.root
        for char in prefix:
            if char not in current.children:
                return False
            current = current.children[char]
        return True

    @staticmethod
    def _validate_pattern(pattern: str) -> None:
        if not isinstance(pattern, str):
            raise TypeError("Шаблон має бути рядком.")

    @staticmethod
    def _validate_key_for_put(key: str) -> None:
        if not isinstance(key, str) or not key:
            raise TypeError("Ключ має бути непорожнім рядком.")


def demo() -> None:
    trie = Homework()
    words = ["apple", "application", "banana", "cat"]
    for index, word in enumerate(words):
        trie.put(word, index)

    print("Завдання 2. Розширення функціоналу Trie")
    print(f"Слова в дереві: {', '.join(words)}")
    print(f"Кількість слів із суфіксом 'e': {trie.count_words_with_suffix('e')}")
    print(f"Кількість слів із суфіксом 'ion': {trie.count_words_with_suffix('ion')}")
    print(f"Кількість слів із суфіксом 'a': {trie.count_words_with_suffix('a')}")
    print(f"Кількість слів із суфіксом 'at': {trie.count_words_with_suffix('at')}")
    print(f"Чи є слова з префіксом 'app': {_yes_no(trie.has_prefix('app'))}")
    print(f"Чи є слова з префіксом 'bat': {_yes_no(trie.has_prefix('bat'))}")
    print(f"Чи є слова з префіксом 'ban': {_yes_no(trie.has_prefix('ban'))}")
    print(f"Чи є слова з префіксом 'ca': {_yes_no(trie.has_prefix('ca'))}")


def _yes_no(value: bool) -> str:
    return "так" if value else "ні"


if __name__ == "__main__":
    demo()
