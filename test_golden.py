"""手寫 golden cases：驗證判題規則（見 GLOSSARY.md 正確/接近/錯誤）。

可獨立執行：python3 test_golden.py
"""

from judge import judge, SIMILARITY_THRESHOLD

CASES = [
    # (作答, 標準答案, 期待判定)
    ("A promise is a promis", "A promise is a promise", "接近"),   # 少一個字母 → 接近
    ("Do you have xny question", "Do you have any question", "接近"),  # 一個字母打錯且剛好 0.95 → 接近
    ("isnt", "isn't", "正確"),                    # 撇號不影響
    ("I would like to buy this.", "I'd like to buy this.", "正確"),  # 縮寫展開等值
    ("I'd like to buy this.", "I would like to buy this.", "正確"),  # 反向也等值
    ("cafe", "café", "正確"),                     # 重音摺疊
    ("HELLO, WORLD!", "hello world", "正確"),     # 大小寫與標點不影響
    ("Hello world", "Hello world", "正確"),       # 完全相同
    ("I am a boy", "She is a girl", "錯誤"),      # 明顯錯誤
    ("", "", "正確"),                              # 空對空
]

failures = 0
for user, standard, expected in CASES:
    verdict, similarity = judge(user, standard, SIMILARITY_THRESHOLD)
    status = "OK " if verdict == expected else "FAIL"
    if verdict != expected:
        failures += 1
    print(f"{status} {user!r:32} vs {standard!r:32} -> {verdict:3} (sim={similarity:.3f}) 期待 {expected}")

# 門檻邊界：相似度剛好等於 0.95 應判「接近」（含等號）
boundary_user = "Do you have xny question"  # 對該句標準答案 LCS 比例 = 0.9500
verdict, sim = judge(boundary_user, "Do you have any question")
print(f"門檻邊界 sim={sim:.4f} -> {verdict}  (期待 接近，門檻含等號)")
if verdict != "接近" or abs(sim - 0.95) > 1e-9:
    failures += 1

print()
if failures:
    print(f"{failures} 個 golden case 失敗")
    raise SystemExit(1)
print(f"全部 {len(CASES)} 個 golden case 通過")
