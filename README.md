<p>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/readme/wordmark-dark.svg">
    <img src="assets/readme/wordmark.svg" alt="OCTAVIUS" width="407">
  </picture>
</p>

# AI agents that work together without messages.

Octavius gives every agent the same shared page. They read it, write to it, and the strongest version of each part wins.

<br>

<a href="#01-try-it"><img src="assets/readme/run-a-formation.svg" alt="Run a formation" height="64"></a>

<sub>v0.9.1 · Needs Python 3.12 or newer. The first run is free and needs no API key.</sub>

<br>

| Go to | When you want to |
|:---|:---|
| **[01 Try it](#01-try-it)** | Set it up and watch agents compete |
| **[02 The idea](#02-the-idea)** | Understand the idea |
| **[03 Use real models](#03-use-real-models)** | Run it with real AI models |
| **[04 Limits](#04-limits)** | Know what doesn't work yet |
| **[05 Reference](#05-reference)** | Read the design and the license |

<img src="assets/readme/section-1.svg" alt="Section 1 of 5" width="100%" height="80">

## 01 Try it

**1. Get the code**

```bash
git clone https://github.com/JosephOIbrahim/Octavius.git
cd Octavius
python3.12 -m venv .venv
source .venv/bin/activate
```

On Windows, the last two lines are `python -m venv .venv` and `.venv\Scripts\activate`.

<br>

**2. Install what it needs**

```bash
pip install usd-core pydantic anthropic httpx pytest pytest-asyncio
```

`pip install -e .` doesn't work yet, so install the packages directly.

<br>

**3. Check it**

```bash
python scripts/health_check.py
```

You should see `ALL CHECKS PASSED`.

<br>

**4. Run a formation**

```bash
python scripts/first_formation.py
```

Six agents start. Three lose their place in the first round and stop. The other three fill eight sections with placeholder text.

<img src="assets/readme/section-2.svg" alt="Section 2 of 5" width="100%" height="80">

## 02 The idea

Most agent systems pass messages. Octavius works more like termites building a mound: each one changes the shared space, and the others react to the change.

<br>

```mermaid
flowchart TD
    accTitle: One round in Octavius
    accDescr: You set the goal. Agents read the shared stage and write to it. USD picks the strongest version of each section, and you get the result.
    A["You set<br/>the goal"] --> B["Agents read<br/>the shared stage"]
    B --> C["Agents write<br/>to it"]
    C --> D["Strongest version<br/>wins each part"]
    D --> E["You read<br/>the result"]
    classDef default fill:#CFCFCF,stroke:#0A0A0A,stroke-width:1.5px,color:#0A0A0A
    classDef software fill:#FF7759,stroke:#0A0A0A,stroke-width:2.5px,color:#0A0A0A
    class B,C,D software
    linkStyle default stroke:#808080,stroke-width:2px
```

<sub>Orange is Octavius. Gray is you. The orange steps repeat every round.</sub>

<br>

The shared stage is **USD**, the scene format used in film. USD already has rules for which layer wins, so Octavius doesn't need a manager.

<img src="assets/readme/section-3.svg" alt="Section 3 of 5" width="100%" height="80">

## 03 Use real models

**This costs money.** The recorded run would cost about $0.55 on Haiku 4.5.

<br>

```bash
export ANTHROPIC_API_KEY="your-key-here"
export OCTAVIUS_MODEL_OVERRIDE=haiku
python scripts/first_formation_live.py
```

In PowerShell, set them with `$env:ANTHROPIC_API_KEY="your-key-here"` and `$env:OCTAVIUS_MODEL_OVERRIDE="haiku"`.

<br>

**Keep the Haiku line.** Two of the three agent roles use a Sonnet model that Anthropic has retired, so their calls fail without it.

<img src="assets/readme/section-4.svg" alt="Section 4 of 5" width="100%" height="80">

## 04 Limits

| Limit | What it means for you |
|:---|:---|
| **It doesn't stop by itself** | A run goes to its last round: 10 for the free run, 25 for the live one |
| **A failed agent stays out** | If a call fails or times out, that agent doesn't come back |
| **Finished text can be lost** | A reply of only `[SECTION COMPLETE]` replaces what the agent wrote |
| **It slows down at scale** | 200 agents take about 8.4 seconds a round before any AI call |

<br>

Fixes are planned in the **[memory design](docs/designs/memory_design.md)**.

**[Report a problem](https://github.com/JosephOIbrahim/Octavius/issues)**

<img src="assets/readme/section-5.svg" alt="Section 5 of 5" width="100%" height="80">

## 05 Reference

| Page | What it holds |
|:---|:---|
| **[Full guide](docs/guide.md)** | Concepts, diagrams, the live run and the roadmap |
| **[Architecture](ARCHITECTURE.md)** | The full specification |
| **[Memory design](docs/designs/memory_design.md)** | What comes next, and why |
| **[Synapse integration](docs/synapse-loop.md)** | The small part that Synapse uses |

<br>

### License

**[Apache 2.0](LICENSE).** Patent applications are pending on parts of this work. Section 3 of the license is the patent license you get with this code, on the terms written there. See also the [notice](NOTICE).
