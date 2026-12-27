"""共用判題邏輯：normalize → LCS 比例 → verdict（正確 / 接近 / 錯誤）。

此模組由所有介面共用（CLI practice.py、GUI practice-gui.py、網頁 index.html
的 judge.js 為對應的 JavaScript 版本），確保三邊判題完全一致。

判定語意（見 GLOSSARY.md）：
- 正確：正規化後作答與標準答案完全相同
- 接近：不完全相同，但相似度達門檻（預設 0.95，含等號）；算答對，不進錯題
- 錯誤：相似度未達門檻；進錯題
"""

from __future__ import annotations

import re
import unicodedata
from typing import Tuple

SIMILARITY_THRESHOLD = 0.95

# 縮寫展開表：鍵值皆小寫，全部展開（不只第一個出現）
ABBREVIATIONS: dict[str, str] = {
    "it's": "it is",
    "can't": "cannot",
    "won't": "will not",
    "i'm": "i am",
    "you're": "you are",
    "they're": "they are",
    "we're": "we are",
    "don't": "do not",
    "didn't": "did not",
    "doesn't": "does not",
    "i'll": "i will",
    "what's": "what is",
    "i'd": "i would",
    "how's": "how is",
}

_PUNCT = re.compile(r"[^\w\s]")   # 撇號、標點等非字母數字非空白字符
_WS = re.compile(r"\s+")


def normalize(text: str) -> str:
    """把作答或標準答案轉成可比較的標準形式。

    步驟：
    1. 全部小寫
    2. 全部縮寫展開（鍵值皆小寫）
    3. 重音摺疊（NFD，去除 combining marks，例如 é → e）
    4. 丟掉撇號與標點
    5. 壓縮並移除所有空白
    """
    text = text.lower()
    for abbr, full in ABBREVIATIONS.items():
        text = text.replace(abbr, full)
    text = unicodedata.normalize("NFD", text)
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    text = _PUNCT.sub("", text)
    return _WS.sub("", text).strip()


def lcs_ratio(a: str, b: str) -> float:
    """兩字串的 LCS 比例 = 2 * |LCS| / (|a| + |b|)，範圍 0.0 ~ 1.0。

    與 difflib.SequenceMatcher.ratio() 在本專題庫的句子上判定結果完全一致，
    且實作較簡單、無遞迴最長匹配的貪婪落差。
    """
    if not a and not b:
        return 1.0
    if not a or not b:
        return 0.0
    la, lb = len(a), len(b)
    prev = [0] * (lb + 1)
    for i in range(1, la + 1):
        cur = [0] * (lb + 1)
        ca = a[i - 1]
        for j in range(1, lb + 1):
            if ca == b[j - 1]:
                cur[j] = prev[j - 1] + 1
            else:
                cur[j] = prev[j] if prev[j] >= cur[j - 1] else cur[j - 1]
        prev = cur
    return 2.0 * prev[lb] / (la + lb)


def judge(user_answer: str, standard_answer: str,
          threshold: float = SIMILARITY_THRESHOLD) -> Tuple[str, float]:
    """對一個作答產生判定。

    回傳 (判定, 相似度)；判定只能是 正確、接近、錯誤 三者之一。
    """
    u, s = normalize(user_answer), normalize(standard_answer)
    similarity = lcs_ratio(u, s)
    if u == s:
        return "正確", similarity
    if similarity >= threshold:
        return "接近", similarity
    return "錯誤", similarity
