# Architecture Decision Records

| # | Decision | Quality attribute |
|---|----------|-------------------|
| [0001](0001-client-side-only.md) | Check passwords only in the browser; no back-end | Security (confidentiality) |
| [0002](0002-layered-pure-core.md) | Pure core + view layer + controller | Security, testability |
| [0003](0003-csprng-generator.md) | Web Crypto random source with rejection sampling | Security (integrity of generated secrets) |
| [0004](0004-nist-aligned-scoring.md) | Guess-based scoring aligned with NIST SP 800-63B Rev. 4 | Security (correct advice) |
