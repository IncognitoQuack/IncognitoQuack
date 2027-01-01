# Sanjit Mathur

I work across formal proof, machine learning and systems software. The subjects vary; the standard is the same: a result should be something another person can check.

<a href="https://incognitoquack.github.io/IncognitoQuack/#p=641&b=2">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="figures/squaring-dark.svg">
    <img src="figures/squaring-light.svg" width="100%" alt="All 640 non-zero residues modulo 641, each joined to its square. Following 2 gives 4, 16, 256, 154 and 640, which is −1.">
  </picture>
</a>

Every non-zero residue modulo 641, joined to its square. Follow 2 inward and five squarings reach −1, which is enough to prove that 641 divides 2³² + 1, a number Fermat believed to be prime.

**Explore another prime:** [17](https://incognitoquack.github.io/IncognitoQuack/#p=17&b=2) · [97](https://incognitoquack.github.io/IncognitoQuack/#p=97&b=2) · [257](https://incognitoquack.github.io/IncognitoQuack/#p=257&b=2) · [769](https://incognitoquack.github.io/IncognitoQuack/#p=769&b=2) · [1321](https://incognitoquack.github.io/IncognitoQuack/#p=1321&b=2)

## Range

<a href="https://incognitoquack.github.io/IncognitoQuack/range.html">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="figures/range-dark.svg">
    <img src="figures/range-light.svg" width="100%" alt="A line runs through 44 projects from 2024 to 2026, moving between seven fields: formal proof and numerics, language models, learning and vision, security and privacy, infrastructure and data, native software, and web and real time.">
  </picture>
</a>

Forty-four projects in the order they began. Solid notes are my own; open notes are patches written for other people's, among them a robotics simulator, a vector database client, a chess engine and the Fortran standard library. **[Explore the score, or play it](https://incognitoquack.github.io/IncognitoQuack/range.html)**

The languages follow the problem: Lean, Python, TypeScript, Swift, Rust, Go, C++ and Fortran. Professional work has included adversarial evaluation of multilingual language models and full-stack product engineering. Work not yet public includes a real-time audio engine with a 6.3 ms delay, bilingual voice synthesis, film restoration and television software.

## Selected work

### A proof

**[OrbitCert](https://github.com/IncognitoQuack/orbitcert)** takes this idea to every Fermat number at once. For each prime below 100,000 and every n, a Lean 4 theorem states exactly when the prime divides 2^(2ⁿ) + 1. The same machinery finds the least prime factor of terms with around 10²¹²⁰ digits, numbers far too large to ever write down. The Lean kernel checks the whole library in 86 seconds.

### An experiment

**[Missing Words](https://github.com/IncognitoQuack/missing-words)** shows that a single token can hold a program. With every other weight in Gemma 4 frozen, training one token's embedding rows installs an arithmetic rule that carries over to numbers and question formats absent from training. It works for 19 of 24 rules, under a protocol fixed before the main runs.

<a href="https://github.com/IncognitoQuack/missing-words">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="figures/rules-dark.svg">
    <img src="figures/rules-light.svg" width="100%" alt="Accuracy of 24 one-token rules across five training seeds. 19 average at least 80%, five do not, and two control tables with no rule stay below 1%.">
  </picture>
</a>

Accuracy (%) of each rule on unseen numbers and formats. The dots step through five training seeds and the short bars are their means. Lookup tables with no rule to learn, marked "none", stay below 1%.

### A note on one bit

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="figures/signbit-dark.svg">
  <img src="figures/signbit-light.svg" width="100%" alt="Shifting a signed 32-bit value right by 16 copies the sign bit across the upper half, so 32,768 becomes −32,768. An unsigned shift keeps 32,768.">
</picture>

A physics engine packs two body ids into one signed integer. Body 32,768 is the first to reach the sign bit, so shifting it back out copies that bit across the upper half. The id turns negative and a valid model is refused. An unsigned shift resolves it. <sub>[patch](https://github.com/google-deepmind/mujoco/pull/3564)</sub>

## Instruments

**For evaluating models and agents**

- **[toolproof](https://github.com/IncognitoQuack/toolproof)** searches every sequence of tool calls an AI agent could make, up to a chosen depth, for one that breaks its permission rules.
- **[holdlog](https://github.com/IncognitoQuack/holdlog)** keeps a tamper-evident record of each look at a test set and bounds the overfitting that reuse can cause.
- **[errordep](https://github.com/IncognitoQuack/errordep)** estimates how many independent votes a panel of LLM judges is really worth.
- **[Refill](https://github.com/IncognitoQuack/refill)** drafts trivia with a local model and withholds what it cannot support. In a blind test against a careful prompt on the same model, wrong answers fell from 18 to 0 and broken cards from 23 to 5, of 64 each.

**For infrastructure and networks**

- **[harvest](https://github.com/IncognitoQuack/harvest)** fetches large public datasets and audits every record: 360,000 in 40 minutes, with no failures.
- **[fingerprint-lab](https://github.com/IncognitoQuack/fingerprint-lab)** shows what a server can infer from a client's TLS, HTTP/2 and QUIC handshakes, decrypting QUIC Initial packets from scratch.
- **[k8s-failure-harness](https://github.com/IncognitoQuack/k8s-failure-harness)** breaks a Kubernetes cluster in a controlled way, runs the repair, and confirms that it worked.
- **[tf-policy-analyzer](https://github.com/IncognitoQuack/tf-policy-analyzer)** finds Terraform misconfigurations before a plan is run.
- **[fleet-ops-console](https://github.com/IncognitoQuack/fleet-ops-console)** dispatches a fleet in real time, in Go and Angular.

**For the Mac**

- **[Halcyon](https://github.com/IncognitoQuack/halcyon)** finds the weak link in a Wi-Fi connection and tests whether a change helped.
- **[Strokebook](https://github.com/IncognitoQuack/Strokebook)** is a native Mac handwriting notebook for pen tablets that opens a 1,000-page PDF in under 0.1 seconds.

---

Correspondence on verification, evaluation and language models is always welcome: [email](mailto:sanjitmathur18@gmail.com) · [LinkedIn](https://www.linkedin.com/in/sanjit-mathur-346209320)

<sub>The figures on this page are computed from the work they describe. Source: [figures/build.py](figures/build.py)</sub>
