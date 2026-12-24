/* PS1 ADPCM blocks (16 bytes: shift+filter, flags, 28 nibbles) to 16-bit samples. gcc -O2 -shared -fPIC -o adpcm.so adpcm.c */
void decode(const unsigned char *in, int blocks, short *out, int *state) {
  static const int A[5] = {0, 60, 115, 98, 122}, B[5] = {0, 0, -52, -55, -60};
  int a = state[0], b = state[1];
  for (int i = 0; i < blocks; ++i, in += 16) {
    int shift = in[0] & 15, filter = in[0] >> 4 & 7;
    if (filter > 4) filter = 0;
    if (shift > 12) shift = 9;
    for (int k = 0; k < 28; ++k) {
      int nibble = in[2 + k / 2] >> (k & 1 ? 4 : 0) & 15;
      int v = (short)(nibble << 12) >> shift;
      v += (a * A[filter] + b * B[filter] + 32) >> 6;
      v = v > 32767 ? 32767 : v < -32768 ? -32768 : v;
      *out++ = (short)v;
      b = a;
      a = v;
    }
  }
  state[0] = a, state[1] = b;
}
