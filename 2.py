from collections import Counter

def normalize(text):
    #Оставляем только строчные латинские a–z
    return ''.join(c for c in text.lower() if 'a' <= c <= 'z')

ENGLISH_FREQ = {
    'a': 8.167, 'b': 1.492, 'c': 2.782, 'd': 4.253, 'e': 12.702,
    'f': 2.228, 'g': 2.015, 'h': 6.094, 'i': 6.966, 'j': 0.153,
    'k': 0.772, 'l': 4.025, 'm': 2.406, 'n': 6.749, 'o': 7.507,
    'p': 1.929, 'q': 0.095, 'r': 5.987, 's': 6.327, 't': 9.056,
    'u': 2.758, 'v': 0.978, 'w': 2.360, 'x': 0.150, 'y': 1.974,
    'z': 0.074
}

def freq_analysis_simple_substitution(ciphertext):
    #Частотный анализ простой подстановки
    text = normalize(ciphertext)
    cnt = Counter(text)
    cipher_order = [c for c, _ in cnt.most_common()]
    english_order = sorted(ENGLISH_FREQ, key=lambda c: -ENGLISH_FREQ[c])
    mapping = {c: (english_order[i] if i < 26 else '?')
               for i, c in enumerate(cipher_order)}
    return ''.join(mapping.get(c, c) for c in text), mapping

def index_of_coincidence(text):
    n = len(text)
    if n < 2:
        return 0.0
    cnt = Counter(text)
    return sum(v * (v - 1) for v in cnt.values()) / (n * (n - 1))

def estimate_vigenere_key_length(text, max_len=30):
    text = normalize(text)
    best_len, best_ic = 1, -1.0
    for L in range(1, max_len + 1):
        ics = [index_of_coincidence(text[i::L]) for i in range(L)
               if len(text[i::L]) > 1]
        avg_ic = sum(ics) / len(ics) if ics else 0
        if avg_ic > best_ic:
            best_ic, best_len = avg_ic, L
    return best_len, best_ic

def mutual_index_of_coincidence(s1, s2):
    if not s1 or not s2:
        return 0.0
    c1, c2 = Counter(s1), Counter(s2)
    return sum(c1[ch] * c2.get(ch, 0) for ch in c1) / (len(s1) * len(s2))

def vigenere_decrypt(text, key):
    k = normalize(key)
    return ''.join(
        chr((ord(ch) - ord('a') - (ord(k[i % len(k)]) - ord('a'))) % 26 + ord('a'))
        for i, ch in enumerate(normalize(text)))

def vigenere_cryptanalysis(ciphertext, max_key_len=20):
    #Длина ключа (индекс совпадений) + сдвиги (взаимный индекс) + перебор ключей
    text = normalize(ciphertext)
    key_len, _ = estimate_vigenere_key_length(text, max_key_len)
    english_ref = ''.join(sorted(ENGLISH_FREQ, key=lambda c: -ENGLISH_FREQ[c]))
    shifts = []
    for i in range(key_len):
        sub = text[i::key_len]
        best_shift, best_score = 0, -1
        for s in range(26):
            shifted = ''.join(chr((ord(c) - ord('a') - s) % 26 + ord('a')) for c in sub)
            score = mutual_index_of_coincidence(
                shifted, english_ref * (len(shifted) // 26 + 1))
            if score > best_score:
                best_score, best_shift = score, s
        shifts.append(best_shift)
    key = ''.join(chr(ord('a') + s) for s in shifts)
    return vigenere_decrypt(text, key), key

# Примеры

if __name__ == "__main__":
    # Простая подстановка 
    # Пример: шифротекст, полученный подстановкой (a->m, b->n и тд)
    # Ввод: любая строка из латинских букв
    cipher_sub = ("iqpwtgvjqkcqeqfgpfkqetgvjqkcqfqgvjqkctgvjqkcqfqgvjqkc")
    plain, mapping = freq_analysis_simple_substitution(cipher_sub)
    print("Простая подстановка:")
    print("Шифротекст:", normalize(cipher_sub)[:60])
    print("Восстановлено:", plain[:60])
    print("Отображение (первые 10):", dict(list(mapping.items())[:10]))

    # Виженер
    # Пример: шифротекст, полученный шифром Виженера с ключом "key"
    # Ввод: строка, зашифрованная Виженером
    cipher_vig = ("rijvsuyvjqkcrjvsuyvjqkcrjvsuyvjqkcrjvsuyvjqkcrjvsuyvjqkc")
    plain_v, key_v = vigenere_cryptanalysis(cipher_vig, max_key_len=10)
    print("\nВиженер:")
    print("Шифротекст:", normalize(cipher_vig)[:60])
    print("Найденный ключ:", key_v)
    print("Восстановлено:", plain_v[:60])