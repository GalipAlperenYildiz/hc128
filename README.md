# HC-128 Stream Cipher Implementation

HC-128 algoritmasının Python implementasyonu. Bu kod, 128-bit anahtar ve 128-bit IV kullanarak keystream üretir.

## Kullanım

### Temel Kullanım

```python
from hc128 import HC128

# Anahtar ve IV tanımla (4 adet 32-bit kelime)
key = [0x11111111, 0x22222222, 0x33333333, 0x44444444]
iv = [0xAAAAAAAA, 0xBBBBBBBB, 0xCCCCCCCC, 0xDDDDDDDD]

# HC-128'i başlat
hc128 = HC128(key, iv)

# Tek bir 32-bit keystream kelimesi üret
keystream_word = hc128.generate_keystream_word()
print(f"Keystream word: 0x{keystream_word:08X}")

# İstediğin kadar byte keystream üret
keystream_bytes = hc128.generate_keystream(32)  # 32 byte
print(f"Keystream bytes: {[hex(b) for b in keystream_bytes]}")
```

### Bytes Formatında Anahtar/IV

```python
# Anahtar ve IV'yi bytes olarak da verebilirsiniz
key_bytes = bytes([0x11, 0x22, 0x33, 0x44, 0x55, 0x66, 0x77, 0x88,
                   0x99, 0xAA, 0xBB, 0xCC, 0xDD, 0xEE, 0xFF, 0x00])
iv_bytes = bytes([0xAA, 0xBB, 0xCC, 0xDD, 0xEE, 0xFF, 0x00, 0x11,
                  0x22, 0x33, 0x44, 0x55, 0x66, 0x77, 0x88, 0x99])

hc128 = HC128(key_bytes, iv_bytes)
```

## Test Etme

### 1. Otomatik Testleri Çalıştırma

Kapsamlı test suite'ini çalıştırmak için:

```bash
python3 test_hc128.py
```

Bu komut şu testleri çalıştırır:
- Temel keystream üretimi
- Deterministiklik kontrolü
- P→Q tablo geçişi
- Bytes formatı
- Uzun keystream üretimi
- Farklı anahtar/IV kombinasyonları
- Tutarlılık kontrolü

### 2. Basit Test Örneği

Kendi testinizi yazmak için:

```python
from hc128 import HC128

# Test 1: Basit keystream üretimi
key = [0x00000000, 0x00000000, 0x00000000, 0x00000000]
iv = [0x00000000, 0x00000000, 0x00000000, 0x00000000]

hc128 = HC128(key, iv)
print("İlk 10 keystream kelimesi:")
for i in range(10):
    word = hc128.generate_keystream_word()
    print(f"s_{i} = 0x{word:08X}")

# Test 2: Deterministiklik
hc128_1 = HC128(key, iv)
hc128_2 = HC128(key, iv)

word1 = hc128_1.generate_keystream_word()
word2 = hc128_2.generate_keystream_word()

if word1 == word2:
    print("✓ Deterministik: Aynı çıktı")
else:
    print("✗ Hata: Farklı çıktılar")
```

### 3. Örnek Çalıştırma

Ana dosyayı doğrudan çalıştırarak örnek kullanımı görebilirsiniz:

```bash
python3 hc128.py
```

## Test Senaryoları

### Senaryo 1: Belirli bir anahtar/IV ile test

```python
from hc128 import HC128

key = [0x11111111, 0x22222222, 0x33333333, 0x44444444]
iv = [0xAAAAAAAA, 0xBBBBBBBB, 0xCCCCCCCC, 0xDDDDDDDD]

hc128 = HC128(key, iv)

# İlk 5 kelimeyi yazdır
for i in range(5):
    word = hc128.generate_keystream_word()
    print(f"s_{i} = 0x{word:08X}")
```

### Senaryo 2: Bytes formatında keystream

```python
from hc128 import HC128

key = [0x12345678, 0x9ABCDEF0, 0xFEDCBA98, 0x76543210]
iv = [0xABCDEF01, 0x23456789, 0x89ABCDEF, 0x01234567]

hc128 = HC128(key, iv)

# 64 byte keystream üret
keystream = hc128.generate_keystream(64)
print("Keystream (hex):", " ".join([f"{b:02X}" for b in keystream]))
```

### Senaryo 3: P→Q geçişini test et

```python
from hc128 import HC128

key = [0x11111111, 0x22222222, 0x33333333, 0x44444444]
iv = [0xAAAAAAAA, 0xBBBBBBBB, 0xCCCCCCCC, 0xDDDDDDDD]

hc128 = HC128(key, iv)

# 512. adım civarını test et (P→Q geçişi)
for i in range(515):
    word = hc128.generate_keystream_word()
    if i >= 510:
        table = "P" if i < 512 else "Q"
        print(f"Step {i:3d} ({table}): 0x{word:08X}")
```

## Dosya Yapısı

```
hc-128/
├── hc128.py          # Ana HC-128 implementasyonu
├── test_hc128.py     # Kapsamlı test suite
└── README.md         # Bu dosya
```

## Notlar

- Her anahtar/IV çifti için en fazla 2^64 bit keystream üretilebilir
- Keystream üretimi deterministiktir (aynı key/IV → aynı keystream)
- İlk 512 adım P tablosu, sonraki 512 adım Q tablosu kullanılır
- Tüm işlemler mod 2^32 üzerinde yapılır

