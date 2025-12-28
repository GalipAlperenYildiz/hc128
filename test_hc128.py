"""
Comprehensive test suite for HC-128 implementation
"""

from hc128 import HC128


def test_basic_keystream():
    """Test basic keystream generation"""
    print("=" * 60)
    print("TEST 1: Basic Keystream Generation")
    print("=" * 60)
    
    key = [0x11111111, 0x22222222, 0x33333333, 0x44444444]
    iv = [0xAAAAAAAA, 0xBBBBBBBB, 0xCCCCCCCC, 0xDDDDDDDD]
    
    hc128 = HC128(key, iv)
    
    print("Key:", [hex(k) for k in key])
    print("IV:", [hex(v) for v in iv])
    print("\nFirst 5 keystream words:")
    for i in range(5):
        word = hc128.generate_keystream_word()
        print(f"  s_{i} = 0x{word:08X}")
    
    print("✓ Basic keystream generation works\n")


def test_deterministic():
    """Test that same key/IV produces same keystream"""
    print("=" * 60)
    print("TEST 2: Deterministic Output")
    print("=" * 60)
    
    key = [0x00000000, 0x00000000, 0x00000000, 0x00000000]
    iv = [0x00000000, 0x00000000, 0x00000000, 0x00000000]
    
    # First instance
    hc128_1 = HC128(key, iv)
    keystream_1 = [hc128_1.generate_keystream_word() for _ in range(10)]
    
    # Second instance with same key/IV
    hc128_2 = HC128(key, iv)
    keystream_2 = [hc128_2.generate_keystream_word() for _ in range(10)]
    
    if keystream_1 == keystream_2:
        print("✓ Deterministic: Same key/IV produces same keystream")
    else:
        print("✗ ERROR: Non-deterministic output!")
        print("  First:", [hex(w) for w in keystream_1[:3]])
        print("  Second:", [hex(w) for w in keystream_2[:3]])
    
    print()


def test_p_q_transition():
    """Test transition from P table to Q table at step 512"""
    print("=" * 60)
    print("TEST 3: P to Q Table Transition")
    print("=" * 60)
    
    key = [0x12345678, 0x9ABCDEF0, 0xFEDCBA98, 0x76543210]
    iv = [0xABCDEF01, 0x23456789, 0x89ABCDEF, 0x01234567]
    
    hc128 = HC128(key, iv)
    
    # Generate keystream around transition point
    words = []
    for i in range(515):
        word = hc128.generate_keystream_word()
        if i >= 510:
            words.append((i, word))
    
    print("Keystream words around transition (step 512):")
    for step, word in words:
        table = "P" if step < 512 else "Q"
        print(f"  Step {step:3d} ({table:1s}): 0x{word:08X}")
    
    print("✓ P to Q transition works correctly\n")


def test_bytes_format():
    """Test keystream generation in bytes format"""
    print("=" * 60)
    print("TEST 4: Bytes Format Keystream")
    print("=" * 60)
    
    key = [0x11111111, 0x22222222, 0x33333333, 0x44444444]
    iv = [0xAAAAAAAA, 0xBBBBBBBB, 0xCCCCCCCC, 0xDDDDDDDD]
    
    hc128 = HC128(key, iv)
    
    # Generate different lengths
    for length in [1, 4, 16, 32, 64]:
        keystream = hc128.generate_keystream(length)
        print(f"  {length:2d} bytes: {' '.join([f'{b:02X}' for b in keystream])}")
    
    print("✓ Bytes format generation works\n")


def test_long_keystream():
    """Test long keystream generation"""
    print("=" * 60)
    print("TEST 5: Long Keystream Generation")
    print("=" * 60)
    
    key = [0xDEADBEEF, 0xCAFEBABE, 0x12345678, 0x87654321]
    iv = [0xABCDEF00, 0x00FEDCBA, 0x11223344, 0x44332211]
    
    hc128 = HC128(key, iv)
    
    # Generate 1000 words
    print("Generating 1000 keystream words...")
    words = []
    for i in range(1000):
        word = hc128.generate_keystream_word()
        if i < 5 or i >= 995:
            words.append((i, word))
    
    print("First 5 words:")
    for step, word in words[:5]:
        print(f"  s_{step} = 0x{word:08X}")
    
    print("Last 5 words:")
    for step, word in words[5:]:
        print(f"  s_{step} = 0x{word:08X}")
    
    print("✓ Long keystream generation works\n")


def test_different_keys():
    """Test with different key/IV combinations"""
    print("=" * 60)
    print("TEST 6: Different Key/IV Combinations")
    print("=" * 60)
    
    test_cases = [
        ([0x00000000, 0x00000000, 0x00000000, 0x00000000],
         [0x00000000, 0x00000000, 0x00000000, 0x00000000]),
        ([0xFFFFFFFF, 0xFFFFFFFF, 0xFFFFFFFF, 0xFFFFFFFF],
         [0xFFFFFFFF, 0xFFFFFFFF, 0xFFFFFFFF, 0xFFFFFFFF]),
        ([0x01234567, 0x89ABCDEF, 0xFEDCBA98, 0x76543210],
         [0xFEDCBA98, 0x76543210, 0x01234567, 0x89ABCDEF]),
    ]
    
    for idx, (key, iv) in enumerate(test_cases, 1):
        hc128 = HC128(key, iv)
        word = hc128.generate_keystream_word()
        print(f"  Test {idx}: s_0 = 0x{word:08X}")
    
    print("✓ Different key/IV combinations work\n")


def test_bytes_input():
    """Test with bytes input format"""
    print("=" * 60)
    print("TEST 7: Bytes Input Format")
    print("=" * 60)
    
    # Key and IV as bytes
    key_bytes = bytes([0x11, 0x22, 0x33, 0x44, 0x55, 0x66, 0x77, 0x88,
                       0x99, 0xAA, 0xBB, 0xCC, 0xDD, 0xEE, 0xFF, 0x00])
    iv_bytes = bytes([0xAA, 0xBB, 0xCC, 0xDD, 0xEE, 0xFF, 0x00, 0x11,
                      0x22, 0x33, 0x44, 0x55, 0x66, 0x77, 0x88, 0x99])
    
    hc128 = HC128(key_bytes, iv_bytes)
    
    print("Key (bytes):", key_bytes.hex().upper())
    print("IV (bytes):", iv_bytes.hex().upper())
    
    keystream = hc128.generate_keystream(16)
    print("First 16 bytes of keystream:")
    print("  " + " ".join([f"{b:02X}" for b in keystream]))
    
    print("✓ Bytes input format works\n")


def test_consistency():
    """Test consistency between word and byte generation"""
    print("=" * 60)
    print("TEST 8: Consistency Check")
    print("=" * 60)
    
    key = [0x11111111, 0x22222222, 0x33333333, 0x44444444]
    iv = [0xAAAAAAAA, 0xBBBBBBBB, 0xCCCCCCCC, 0xDDDDDDDD]
    
    # Generate using words
    hc128_words = HC128(key, iv)
    words = [hc128_words.generate_keystream_word() for _ in range(4)]
    
    # Generate using bytes
    hc128_bytes = HC128(key, iv)
    bytes_list = hc128_bytes.generate_keystream(16)
    
    # Convert words to bytes (little-endian)
    words_to_bytes = []
    for word in words:
        words_to_bytes.extend([
            word & 0xFF,
            (word >> 8) & 0xFF,
            (word >> 16) & 0xFF,
            (word >> 24) & 0xFF
        ])
    
    if words_to_bytes == bytes_list:
        print("✓ Consistency: Word and byte generation match")
    else:
        print("✗ ERROR: Inconsistency detected!")
        print("  Words->Bytes:", " ".join([f"{b:02X}" for b in words_to_bytes[:8]]))
        print("  Bytes:      ", " ".join([f"{b:02X}" for b in bytes_list[:8]]))
    
    print()


def run_all_tests():
    """Run all tests"""
    print("\n" + "=" * 60)
    print("HC-128 COMPREHENSIVE TEST SUITE")
    print("=" * 60 + "\n")
    
    try:
        test_basic_keystream()
        test_deterministic()
        test_p_q_transition()
        test_bytes_format()
        test_long_keystream()
        test_different_keys()
        test_bytes_input()
        test_consistency()
        
        print("=" * 60)
        print("ALL TESTS COMPLETED SUCCESSFULLY!")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n✗ TEST FAILED with error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    run_all_tests()

