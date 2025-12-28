"""
Basit HC-128 Test Örneği
Bu dosyayı çalıştırarak HC-128'in nasıl kullanıldığını görebilirsiniz.
"""

from hc128 import HC128


def main():
    print("=" * 60)
    print("HC-128 Basit Test")
    print("=" * 60)
    
    # Örnek anahtar ve IV
    key = [0x11111111, 0x22222222, 0x33333333, 0x44444444]
    iv = [0xAAAAAAAA, 0xBBBBBBBB, 0xCCCCCCCC, 0xDDDDDDDD]
    
    print(f"\nAnahtar (Key): {[hex(k) for k in key]}")
    print(f"IV: {[hex(v) for v in iv]}")
    
    # HC-128'i başlat
    hc128 = HC128(key, iv)
    
    # İlk 10 keystream kelimesini üret
    print("\nİlk 10 keystream kelimesi (32-bit):")
    print("-" * 60)
    for i in range(10):
        word = hc128.generate_keystream_word()
        print(f"s_{i:2d} = 0x{word:08X}")
    
    # Bytes formatında keystream üret
    print("\n" + "=" * 60)
    print("32 byte keystream üretimi:")
    print("-" * 60)
    
    # Yeni bir instance oluştur (baştan başlamak için)
    hc128_bytes = HC128(key, iv)
    keystream_bytes = hc128_bytes.generate_keystream(32)
    
    # Hex formatında yazdır
    hex_string = " ".join([f"{b:02X}" for b in keystream_bytes])
    print(hex_string)
    
    # 4 byte'lık gruplar halinde
    print("\n4 byte'lık gruplar halinde:")
    for i in range(0, 32, 4):
        group = keystream_bytes[i:i+4]
        hex_group = " ".join([f"{b:02X}" for b in group])
        print(f"  Bytes {i:2d}-{i+3:2d}: {hex_group}")
    
    # Deterministiklik testi
    print("\n" + "=" * 60)
    print("Deterministiklik Testi:")
    print("-" * 60)
    
    hc128_1 = HC128(key, iv)
    hc128_2 = HC128(key, iv)
    
    word1 = hc128_1.generate_keystream_word()
    word2 = hc128_2.generate_keystream_word()
    
    print(f"Instance 1, s_0: 0x{word1:08X}")
    print(f"Instance 2, s_0: 0x{word2:08X}")
    
    if word1 == word2:
        print("✓ BAŞARILI: Aynı anahtar/IV ile aynı keystream üretildi!")
    else:
        print("✗ HATA: Farklı keystream üretildi!")
    
    print("\n" + "=" * 60)
    print("Test tamamlandı!")
    print("=" * 60)


if __name__ == "__main__":
    main()

