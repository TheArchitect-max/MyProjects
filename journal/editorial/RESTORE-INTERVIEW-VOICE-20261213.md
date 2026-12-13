# Restore original interview voices — 13 December 2026

User reported that the previously working audio no longer worked. Restore the original interview implementation from c5ced3c3dfadc09787dbe056e8e84acb3e6fb782, including voice pairing, manual controls, timing and fallback behavior. The only interview-side addition is passive capture of the exact answer voice on speech start; no preference is read back into interview selection. Journal uses that exact compatible voice or original pair's answer if no answer has been played. No George name constraint, no extra confirmation, no known female narrator. Unidentified gender is not verified. If previously recorded identity is missing, hold rather than substitute. Old experimental preferences are ignored. All journal loaders refreshed.

35/35 isolated checks passed (28 original pairing parity cases and 7 journal selection assertions). Script syntax passed. No actual browser speech or live deployment verification.
