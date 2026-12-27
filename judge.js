// 共用判題邏輯：normalize → LCS 比例 → verdict（正確 / 接近 / 錯誤）
// 與 Python judge.py 行為一致，供 index.html 的內聯腳本呼叫（全域函式）

const SIMILARITY_THRESHOLD = 0.95;

// 縮寫展開表：鍵值皆小寫，全部展開（不只第一個出現）
const ABBREVIATIONS = {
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
    "how's": "how is"
};

function normalize(text) {
    // 把作答或標準答案轉成可比較的標準形式：
    // 1. 全部小寫
    // 2. 全部縮寫展開
    // 3. 重音摺疊（NFD，去除 combining marks，例如 é → e）
    // 4. 丟掉撇號與標點
    // 5. 壓縮並移除所有空白
    let t = String(text).toLowerCase();
    for (const [abbr, full] of Object.entries(ABBREVIATIONS)) {
        while (t.includes(abbr)) {
            t = t.replace(abbr, full);
        }
    }
    t = t.normalize("NFD").replace(/[\u0300-\u036f]/g, "");
    t = t.replace(/[^\w\s]/g, "");
    return t.replace(/\s+/g, "").trim();
}

function lcsRatio(a, b) {
    // 兩字串的 LCS 比例 = 2 * |LCS| / (|a| + |b|)，範圍 0.0 ~ 1.0
    if (a === "" && b === "") return 1.0;
    if (a === "" || b === "") return 0.0;
    const la = a.length;
    const lb = b.length;
    let prev = new Array(lb + 1).fill(0);
    for (let i = 1; i <= la; i++) {
        const cur = new Array(lb + 1).fill(0);
        const ca = a[i - 1];
        for (let j = 1; j <= lb; j++) {
            if (ca === b[j - 1]) {
                cur[j] = prev[j - 1] + 1;
            } else {
                cur[j] = prev[j] > cur[j - 1] ? prev[j] : cur[j - 1];
            }
        }
        prev = cur;
    }
    return (2 * prev[lb]) / (la + lb);
}

function judge(userAnswer, standardAnswer, threshold = SIMILARITY_THRESHOLD) {
    // 對一個作答產生判定；回傳 { verdict, similarity }
    // 判定只能是 正確、接近、錯誤 三者之一
    const u = normalize(userAnswer);
    const s = normalize(standardAnswer);
    const similarity = lcsRatio(u, s);
    if (u === s) return { verdict: "正確", similarity };
    if (similarity >= threshold) return { verdict: "接近", similarity };
    return { verdict: "錯誤", similarity };
}
