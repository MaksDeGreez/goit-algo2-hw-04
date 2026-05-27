from __future__ import annotations

from typing import Any


class TrieNode:
    def __init__(self) -> None:
        self.children: dict[str, TrieNode] = {}
        self.value: Any = None


class Trie:
    def __init__(self) -> None:
        self.root = TrieNode()
        self.size = 0

    def put(self, key: str, value: Any = None) -> None:
        if not isinstance(key, str) or not key:
            raise TypeError(
                f"Некоректний аргумент для put: key = {key} має бути непорожнім рядком"
            )

        current = self.root
        for char in key:
            if char not in current.children:
                current.children[char] = TrieNode()
            current = current.children[char]
        if current.value is None:
            self.size += 1
        current.value = value

    def get(self, key: str) -> Any:
        if not isinstance(key, str) or not key:
            raise TypeError(
                f"Некоректний аргумент для get: key = {key} має бути непорожнім рядком"
            )

        current = self.root
        for char in key:
            if char not in current.children:
                return None
            current = current.children[char]
        return current.value

    def delete(self, key: str) -> bool:
        if not isinstance(key, str) or not key:
            raise TypeError(
                f"Некоректний аргумент для delete: key = {key} має бути непорожнім рядком"
            )

        def _delete(node: TrieNode, key: str, depth: int) -> bool:
            if depth == len(key):
                if node.value is not None:
                    node.value = None
                    self.size -= 1
                    return len(node.children) == 0
                return False

            char = key[depth]
            if char in node.children:
                should_delete = _delete(node.children[char], key, depth + 1)
                if should_delete:
                    del node.children[char]
                    return len(node.children) == 0 and node.value is None
            return False

        return _delete(self.root, key, 0)

    def is_empty(self) -> bool:
        return self.size == 0

    def longest_prefix_of(self, s: str) -> str:
        if not isinstance(s, str) or not s:
            raise TypeError(
                f"Некоректний аргумент для longest_prefix_of: s = {s} має бути непорожнім рядком"
            )

        current = self.root
        longest_prefix = ""
        current_prefix = ""
        for char in s:
            if char in current.children:
                current = current.children[char]
                current_prefix += char
                if current.value is not None:
                    longest_prefix = current_prefix
            else:
                break
        return longest_prefix

    def keys_with_prefix(self, prefix: str) -> list[str]:
        if not isinstance(prefix, str):
            raise TypeError(
                f"Некоректний аргумент для keys_with_prefix: prefix = {prefix} має бути рядком"
            )

        current = self.root
        for char in prefix:
            if char not in current.children:
                return []
            current = current.children[char]

        result: list[str] = []
        self._collect(current, list(prefix), result)
        return result

    def _collect(self, node: TrieNode, path: list[str], result: list[str]) -> None:
        if node.value is not None:
            result.append("".join(path))
        for char, next_node in node.children.items():
            path.append(char)
            self._collect(next_node, path, result)
            path.pop()

    def keys(self) -> list[str]:
        result: list[str] = []
        self._collect(self.root, [], result)
        return result


class CountingTrieNode:
    def __init__(self) -> None:
        self.children: dict[str, CountingTrieNode] = {}
        self.subtree_word_count = 0


class CountingTrie:
    def __init__(self) -> None:
        self.root = CountingTrieNode()

    def put(self, key: str) -> None:
        current = self.root
        current.subtree_word_count += 1

        for char in key:
            if char not in current.children:
                current.children[char] = CountingTrieNode()
            current = current.children[char]
            current.subtree_word_count += 1

    def count_words_with_prefix(self, prefix: str) -> int:
        current = self.root
        for char in prefix:
            if char not in current.children:
                return 0
            current = current.children[char]
        return current.subtree_word_count
