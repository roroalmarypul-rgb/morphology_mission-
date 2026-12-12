# Morphology Mission

**Best message score:** 176 wrong pixels (before: 1979)
**Kernel:** 3x3 rectangle, close then open

**Why order matters:**
Close->open first fills the white holes in the letters, then removes the black specks.
Open->close erodes letters that still have holes, and that damage is not fully repaired (980 vs 176).

Coin sieve: 7 large and medium coins. Alien hunt: 7 "+" aliens.
