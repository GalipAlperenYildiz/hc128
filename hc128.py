"""
HC-128 Stream Cipher Implementation
Keystream Generation Phase
"""


class HC128:
    def __init__(self, key, iv):
        """
        HC-128 cipher initialization
        
        Args:
            key: 128-bit key (16 bytes or list of 4 32-bit words)
            iv: 128-bit IV (16 bytes or list of 4 32-bit words)
        """
        # Convert key and IV to 32-bit words if needed
        if isinstance(key, bytes):
            self.K = [int.from_bytes(key[i:i+4], 'little') for i in range(0, 16, 4)]
        else:
            self.K = list(key)
            
        if isinstance(iv, bytes):
            self.IV = [int.from_bytes(iv[i:i+4], 'little') for i in range(0, 16, 4)]
        else:
            self.IV = list(iv)
        
        # Initialize P and Q tables (512 elements each, 32-bit words)
        self.P = [0] * 512
        self.Q = [0] * 512
        
        # Counter for keystream generation
        self.i = 0
        
        # Key setup
        self._key_setup()
    
    def _rotate_right(self, x, n):
        """Right rotation (>>>)"""
        return ((x >> n) | (x << (32 - n))) & 0xFFFFFFFF
    
    def _rotate_left(self, x, n):
        """Left rotation (<<<)"""
        return ((x << n) | (x >> (32 - n))) & 0xFFFFFFFF
    
    def _f1(self, x):
        """f1(x) = (x>>>7) ⊕ (x>>>18) ⊕ (x>>3)"""
        return (self._rotate_right(x, 7) ^ 
                self._rotate_right(x, 18) ^ 
                (x >> 3)) & 0xFFFFFFFF
    
    def _f2(self, x):
        """f2(x) = (x>>>17) ⊕ (x>>>19) ⊕ (x>>10)"""
        return (self._rotate_right(x, 17) ^ 
                self._rotate_right(x, 19) ^ 
                (x >> 10)) & 0xFFFFFFFF
    
    def _g1(self, x, y, z):
        """g1(x,y,z) = ((x>>>10) ⊕ (z>>>23)) + (y>>>8)"""
        return (((self._rotate_right(x, 10) ^ self._rotate_right(z, 23)) + 
                 self._rotate_right(y, 8)) & 0xFFFFFFFF)
    
    def _g2(self, x, y, z):
        """g2(x,y,z) = ((x<<<10) ⊕ (z<<<23)) + (y<<<8)"""
        return (((self._rotate_left(x, 10) ^ self._rotate_left(z, 23)) + 
                 self._rotate_left(y, 8)) & 0xFFFFFFFF)
    
    def _h1(self, x):
        """h1(x) = Q[x_0] + Q[256+x_2]"""
        # x = x_3 || x_2 || x_1 || x_0 (32-bit word split into bytes)
        x_0 = x & 0xFF
        x_2 = (x >> 16) & 0xFF
        return (self.Q[x_0] + self.Q[256 + x_2]) & 0xFFFFFFFF
    
    def _h2(self, x):
        """h2(x) = P[x_0] + P[256+x_2]"""
        x_0 = x & 0xFF
        x_2 = (x >> 16) & 0xFF
        return (self.P[x_0] + self.P[256 + x_2]) & 0xFFFFFFFF
    
    def _mod512_sub(self, i, n):
        """Mod 512 subtraction (⊟)"""
        return (i - n) % 512
    
    def _key_setup(self):
        """
        HC-128 Key Setup Phase
        Expands key and IV into W array, then creates P and Q tables
        """
        # Extend K and IV
        K_extended = self.K + self.K  # K[0..7]
        IV_extended = self.IV + self.IV  # IV[0..7] as IV[8..15]
        
        # Initialize W array (1280 elements)
        W = [0] * 1280
        
        # W[0..7] = K, W[8..15] = IV
        for i in range(8):
            W[i] = K_extended[i] & 0xFFFFFFFF
            W[i + 8] = IV_extended[i] & 0xFFFFFFFF
        
        # Expand W[16..1279]
        for i in range(16, 1280):
            W[i] = ((self._f2(W[i - 2]) + 
                    W[i - 7] + 
                    self._f1(W[i - 15]) + 
                    W[i - 16] + 
                    i) & 0xFFFFFFFF)
        
        # Create P and Q tables
        # P[i] = W[i+256] for i = 0..511
        # Q[i] = W[i+768] for i = 0..511
        for i in range(512):
            self.P[i] = W[i + 256]
            self.Q[i] = W[i + 768]
        
        # 1024-step internal mixing
        # Update P table
        for i in range(512):
            self.P[i] = ((self.P[i] + 
                         self._g1(self.P[self._mod512_sub(i, 3)],
                                  self.P[self._mod512_sub(i, 10)],
                                  self.P[self._mod512_sub(i, 511)])) ^ 
                        self._h1(self.P[self._mod512_sub(i, 12)])) & 0xFFFFFFFF
        
        # Update Q table
        for i in range(512):
            self.Q[i] = ((self.Q[i] + 
                         self._g2(self.Q[self._mod512_sub(i, 3)],
                                  self.Q[self._mod512_sub(i, 10)],
                                  self.Q[self._mod512_sub(i, 511)])) ^ 
                        self._h2(self.Q[self._mod512_sub(i, 12)])) & 0xFFFFFFFF
    
    def generate_keystream_word(self):
        """
        Generate one 32-bit keystream word
        
        Returns:
            32-bit keystream word
        """
        j = self.i % 512
        
        if (self.i % 1024) < 512:
            # Use P table
            self.P[j] = (self.P[j] + 
                        self._g1(self.P[self._mod512_sub(j, 3)],
                                self.P[self._mod512_sub(j, 10)],
                                self.P[self._mod512_sub(j, 511)])) & 0xFFFFFFFF
            s = self._h1(self.P[self._mod512_sub(j, 12)]) ^ self.P[j]
        else:
            # Use Q table
            self.Q[j] = (self.Q[j] + 
                        self._g2(self.Q[self._mod512_sub(j, 3)],
                                self.Q[self._mod512_sub(j, 10)],
                                self.Q[self._mod512_sub(j, 511)])) & 0xFFFFFFFF
            s = self._h2(self.Q[self._mod512_sub(j, 12)]) ^ self.Q[j]
        
        self.i += 1
        return s & 0xFFFFFFFF
    
    def generate_keystream(self, length):
        """
        Generate keystream bytes
        
        Args:
            length: Number of bytes to generate
            
        Returns:
            List of keystream bytes
        """
        keystream = []
        words_needed = (length + 3) // 4  # Number of 32-bit words needed
        
        for _ in range(words_needed):
            word = self.generate_keystream_word()
            # Convert 32-bit word to bytes (little-endian)
            keystream.extend([
                word & 0xFF,
                (word >> 8) & 0xFF,
                (word >> 16) & 0xFF,
                (word >> 24) & 0xFF
            ])
        
        return keystream[:length]


# Example usage
if __name__ == "__main__":
    # Example from the specification
    # Key: 0x11111111, 0x22222222, 0x33333333, 0x44444444
    # IV: 0xAAAAAAAA, 0xBBBBBBBB, 0xCCCCCCCC, 0xDDDDDDDD
    
    key = [0x11111111, 0x22222222, 0x33333333, 0x44444444]
    iv = [0xAAAAAAAA, 0xBBBBBBBB, 0xCCCCCCCC, 0xDDDDDDDD]
    
    # Initialize HC-128
    hc128 = HC128(key, iv)
    
    # Generate first few keystream words
    print("HC-128 Keystream Generation")
    print("=" * 50)
    print(f"Key: {[hex(k) for k in key]}")
    print(f"IV: {[hex(v) for v in iv]}")
    print("\nFirst 10 keystream words (32-bit):")
    for i in range(10):
        keystream_word = hc128.generate_keystream_word()
        print(f"s_{i} = 0x{keystream_word:08X}")
    
    # Generate keystream bytes
    print("\n" + "=" * 50)
    print("Generating 32 bytes of keystream:")
    keystream_bytes = hc128.generate_keystream(32)
    print(" ".join([f"{b:02X}" for b in keystream_bytes]))

