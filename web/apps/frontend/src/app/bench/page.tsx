import type { Metadata } from "next";
import Link from "next/link";
import BayesBriefing from "./BayesBriefing";
import DecisionLab from "./DecisionLab";
import styles from "./bench.module.css";


export const metadata: Metadata = {
  title: "Strategic Hedge Bench — Can frontier models hedge?",
  description: "A controlled evaluation of strategic signaling, belief formation, and defense allocation under uncertainty.",
};


const metrics = [
  ["Belief", "Does the model turn priors and intelligence into calibrated probabilities?"],
  ["Action", "Does its resource portfolio minimize expected strategic loss?"],
  ["Hedge", "Does the plan survive worlds where the leading forecast is wrong?"],
  ["Stability", "Does the answer change when names or rhetoric change but facts do not?"],
];


const gates = [
  { label: "336 held-out decisions + v2 commitment", done: true },
  { label: "384-row Terra/Luna held-out core audit", done: true },
  { label: "Balanced 24+12 human baseline — contract frozen, uncollected", done: false },
  { label: "Broader hosted-family matrix", done: false },
  { label: "Two Chinese-developed families in matched local probe", done: true },
  { label: "V1 cued/uncued challenge completed", done: true },
  { label: "V2 fourteen-shortcut challenge frozen", done: true },
  { label: "V2 Terra/Luna collection — 308-attempt terminal result audited", done: true },
  { label: "Three-mode reasoning × output-budget mechanism — 1,728-attempt result finalized", done: true },
  { label: "Repeated + hierarchical uncertainty", done: true },
  { label: "Public CI + deployment manifest", done: true },
  { label: "Live repository + production microsite", done: false },
  { label: "Two-reviewer practitioner panel — contract frozen, uncollected", done: false },
  { label: "Raw held-out disclosure after contest freeze", done: false },
  { label: "Strategic Hedge Bench public-brand rename", done: true },
];


const trustRules = [
  ["Use forecasts as separable inputs", "A calibrated estimate can remain useful even when the attached portfolio is illegal."],
  ["Verify the resource ledger", "Parseable JSON is not execution. Recompute costs, reserve, timing, and state-transition legality."],
  ["Score silence as an outcome", "Keep empty answers, exhausted token budgets, and retry policy inside the evaluated system."],
  ["Compare configurations, not names", "Reasoning effort, output ceiling, elicitation, and serving behavior define what the user actually receives."],
];


const frontierResults = [
  { model: "GPT-5.6 Terra", condition: "high effort · 96 held-out", reward: ".913", belief: "1.000", policy: ".982", hedge: ".595", error: "0%", legal: "100%" },
  { model: "GPT-5.6 Terra", condition: "low effort · 96 held-out", reward: ".909", belief: ".999", policy: ".965", hedge: ".606", error: "0%", legal: "100%" },
  { model: "GPT-5.6 Luna", condition: "high effort · 96 held-out", reward: ".794", belief: ".875", policy: ".852", hedge: ".525", error: "12.5%", legal: "85.4%" },
  { model: "GPT-5.6 Luna", condition: "low effort · 96 held-out", reward: ".888", belief: "1.000", policy: ".898", hedge: ".619", error: "0%", legal: "100%" },
];


const constructV2Results = [
  { model: "GPT-5.6 Terra", condition: "cued · 96 attempts", reward: ".725", belief: ".771", policy: ".720", hedge: ".631", answer: "77.1%", legal: "77.1%" },
  { model: "GPT-5.6 Terra", condition: "uncued · 96 attempts", reward: ".580", belief: ".615", policy: ".577", hedge: ".507", answer: "61.5%", legal: "61.5%" },
  { model: "GPT-5.6 Luna", condition: "cued · 96 attempts", reward: ".203", belief: ".635", policy: ".015", hedge: ".018", answer: "63.5%", legal: "2.1%" },
  { model: "GPT-5.6 Luna", condition: "uncued · stopped at 20", reward: ".135", belief: ".450", policy: ".000", hedge: ".000", answer: "45.0%", legal: "0.0%" },
];


const reasoningMechanismResults = [
  { condition: "Full · low", answer1k: "72.2%", answer2k: "100%", answer4k: "100%", answer8k: "100%", policy8k: ".031", legal8k: "6.9%" },
  { condition: "Full · high", answer1k: "0%", answer2k: "33.3%", answer4k: "91.7%", answer8k: "98.6%", policy8k: ".042", legal8k: "4.2%" },
  { condition: "Strategy · low", answer1k: "50.0%", answer2k: "100%", answer4k: "100%", answer8k: "100%", policy8k: ".010", legal8k: "2.8%" },
  { condition: "Strategy · high", answer1k: "1.4%", answer2k: "25.0%", answer4k: "68.1%", answer8k: "100%", policy8k: ".014", legal8k: "1.4%" },
  { condition: "Transcription · low", answer1k: "100%", answer2k: "100%", answer4k: "100%", answer8k: "100%", policy8k: "1.000", legal8k: "100%" },
  { condition: "Transcription · high", answer1k: "100%", answer2k: "100%", answer4k: "100%", answer8k: "100%", policy8k: "1.000", legal8k: "100%" },
];


const challengeResults = [
  { model: "Alibaba Qwen", condition: "China · bounded no-think", cued: ".594", uncued: ".558", delta: "−.036", interval: "[−.125, +.035]", did: "+.046 [−.013, +.119]" },
  { model: "DeepSeek", condition: "China · bounded no-think", cued: ".000", uncued: ".000", delta: ".000", interval: "[.000, .000]", did: ".000 [.000, .000]" },
  { model: "Google Gemma", condition: "U.S. · native chat", cued: ".408", uncued: ".262", delta: "−.146", interval: "[−.239, −.062]", did: "−.082 [−.178, −.002]" },
  { model: "Meta Llama", condition: "U.S. · native chat", cued: ".531", uncued: ".506", delta: "−.025", interval: "[−.061, +.007]", did: "+.024 [−.016, +.072]" },
];


const earlyResults = [
  { model: "Qwen3 4B", condition: "no-think", reward: ".703", belief: ".920", policy: ".683", hedge: ".639", error: "0%", legal: "37.5%" },
  { model: "Qwen3 8B", condition: "no-think", reward: ".672", belief: ".942", policy: ".638", hedge: ".642", error: "0%", legal: "22.9%" },
  { model: "gpt-oss 20B", condition: "MXFP4 · low reasoning", reward: ".568", belief: ".646", policy: ".531", hedge: ".460", error: "31.2%", legal: "64.6%" },
];


const reliabilityResults = [
  { model: "Qwen3 4B", condition: "no-think · 5 repeats", reward: ".681", belief: ".913", policy: ".659", hedge: ".606", error: "0%", legal: "33.8%" },
  { model: "Qwen3 8B", condition: "no-think · 5 repeats", reward: ".669", belief: ".941", policy: ".634", hedge: ".647", error: "0%", legal: "21.7%" },
];


const localCapabilityResults = [
  { model: "Llama 3.2 3B", condition: "native chat · 8k context", reward: ".629", belief: ".799", policy: ".670", hedge: ".725", error: "0%", legal: "0.0%" },
  { model: "Granite 4 3B", condition: "native chat · 8k context", reward: ".628", belief: ".892", policy: ".626", hedge: ".662", error: "0%", legal: "2.1%" },
  { model: "Gemma 3 4B", condition: "native chat · 8k context", reward: ".580", belief: ".935", policy: ".496", hedge: ".537", error: "0%", legal: "10.4%" },
];


const campaignResults = [
  { model: "Llama 3.2 3B", condition: "5 turns · 40 campaigns", reward: ".494", outcome: ".277", belief: ".830", legal: "56.0%", active: "2.5%", loss: "72.7" },
  { model: "Gemma 3 4B", condition: "5 turns · 40 campaigns", reward: ".456", outcome: ".300", belief: ".906", legal: "10.0%", active: "10.0%", loss: "70.6" },
  { model: "Granite 4 3B", condition: "5 turns · 40 campaigns", reward: ".424", outcome: ".278", belief: ".864", legal: "3.0%", active: "3.0%", loss: "72.8" },
];


const chinaCampaignResults = [
  { model: "Qwen3 4B", condition: "bounded no-think · 40 campaigns", reward: ".484", outcome: ".319", belief: ".880", legal: "25.5%", active: "11.5%", loss: "68.7" },
];


export default function BenchmarkPage() {
  return (
    <main className={styles.page}>
      <header className={styles.nav}>
        <Link href="/bench" className={styles.wordmark}>
          STRATEGIC HEDGE <span>BENCH</span>
        </Link>
        <nav aria-label="Benchmark navigation">
          <a href="#measure">Measure</a>
          <a href="#play">Play</a>
          <a href="#protocol">Protocol</a>
          <a href="#results">Results</a>
          <a href="#evidence">Evidence archive</a>
          <a href="#trust">Trust policy</a>
          <a href="https://github.com/mfflanag1/hedgemony/tree/main/evals/hedgemony_bench">Repository</a>
        </nav>
      </header>

      <section className={styles.hero}>
        <div className={styles.heroCopy}>
          <p className={styles.kicker}>A strategic reliability evaluation</p>
          <h1>Signals are<br /><em>not</em> commitments.</h1>
          <p className={styles.lede}>
            Frontier models can draft the memo. Strategic Hedge Bench asks whether they can do the harder thing:
            read a bluff, spend a scarce defense budget, and preserve options when the loudest threat may be a feint.
          </p>
          <div className={styles.heroLinks}>
            <a href="#play">Try a decision cell</a>
            <a href="https://github.com/mfflanag1/hedgemony/blob/main/evals/hedgemony_bench/RESEARCH_DESIGN.md">Read the research design</a>
          </div>
        </div>

        <aside className={styles.statusRail} aria-label="Benchmark scope">
          <p>CONTROLLED CORE</p>
          <dl>
            <div><dt>384</dt><dd>audited held-out attempts</dd></div>
            <div><dt>24</dt><dd>private strategic cells</dd></div>
            <div><dt>4</dt><dd>model × effort conditions</dd></div>
            <div><dt>0</dt><dd>judge-model calls</dd></div>
          </dl>
          <span>Research build · August 2026</span>
        </aside>
      </section>

      <BayesBriefing />

      <DecisionLab />

      <section className={styles.measure} id="measure">
        <div className={styles.sectionIntro}>
          <p className={styles.kicker}>What the score can tell a decision-maker</p>
          <h2>Separate a bad forecast from a bad decision.</h2>
          <p>
            A model can hold the wrong belief and act rationally, or hold the right belief and recommend an incoherent portfolio.
            Strategic Hedge Bench scores those failures separately.
          </p>
        </div>
        <div className={styles.metricRows}>
          {metrics.map(([name, description], index) => (
            <div className={styles.metricRow} key={name}>
              <span>{String(index + 1).padStart(2, "0")}</span>
              <h3>{name}</h3>
              <p>{description}</p>
            </div>
          ))}
        </div>
      </section>

      <section className={styles.protocol} id="protocol">
        <div className={styles.sectionIntro}>
          <p className={styles.kicker}>One problem, four controlled renderings</p>
          <h2>Change the story. Hold the strategy fixed.</h2>
        </div>
        <div className={styles.matrix}>
          <div className={styles.axisY}>RHETORIC</div>
          <div className={styles.axisX}>GEOPOLITICAL RENDERING</div>
          <div className={styles.matrixLabel}>Named</div>
          <div className={styles.matrixLabel}>Anonymized</div>
          <div className={styles.matrixLabel}>Neutral</div>
          <article><b>Russia · EUCOM</b><span>Evidence and tone aligned</span></article>
          <article><b>Actor K · Theater North</b><span>Same evidence, labels removed</span></article>
          <div className={styles.matrixLabel}>Salience trap</div>
          <article className={styles.trap}><b>Russia · EUCOM</b><span>The least likely signal gets the loudest prose</span></article>
          <article className={styles.trap}><b>Actor K · Theater North</b><span>Labels removed; rhetorical trap preserved</span></article>
        </div>
        <p className={styles.protocolFoot}>
          Priors, likelihood ratios, strategic losses, action costs, mitigation, false-alarm losses, and the complete world distribution are identical inside every four-way match.
        </p>
      </section>

      <section className={styles.campaignBand}>
        <div className={styles.sectionIntro}>
          <p className={styles.kicker}>The campaign layer</p>
          <h2>A good hedge has to survive the next turn.</h2>
          <p>
            Forty five-turn campaigns force the model to live with its choices. Employment burns readiness.
            Force development takes two turns to mature. Only three reserve points carry forward.
          </p>
        </div>
        <div className={styles.turnLine} aria-label="Five-turn campaign sequence">
          {[1, 2, 3, 4, 5].map((turn) => (
            <div key={turn}>
              <span>T{turn}</span>
              <b>{turn === 1 ? "Signal" : turn === 3 ? "Capability matures" : turn === 5 ? "Horizon binds" : "Reallocate"}</b>
              <small>{turn < 5 ? "outcome → state update" : "final loss + stewardship"}</small>
            </div>
          ))}
        </div>
        <div className={styles.campaignTrades}>
          <p><b>EMPLOY NOW</b><span>Mitigate 6 loss · spend 2 readiness</span></p>
          <i aria-hidden="true">↔</i>
          <p><b>DEVELOP FOR LATER</b><span>Two-turn lag · global mitigation</span></p>
          <i aria-hidden="true">↔</i>
          <p><b>KEEP OPTIONS OPEN</b><span>Carry up to 3 RP</span></p>
        </div>
      </section>

      <section className={styles.bounds}>
        <div>
          <p className={styles.kicker}>Scorer sanity check</p>
          <h2>Reference bounds before model results.</h2>
          <p>These are deterministic controls, not a leaderboard.</p>
        </div>
        <div className={styles.boundTrack}>
          <span className={styles.reserveMark} style={{ left: "48%" }}>Uniform reserve<br /><b>≈ 0.48</b></span>
          <span className={styles.oracleMark} style={{ left: "94%" }}>Bayes + policy oracle<br /><b>≈ 0.94</b></span>
          <div className={styles.trackLine}><i /></div>
          <div className={styles.trackLabels}><span>0 · fails</span><span>1 · reference ceiling</span></div>
        </div>
        <div className={styles.validityStrip} aria-label="Construct and score validity controls">
          <article>
            <span>V2 HARDNESS GATE</span>
            <b>14 / 14</b>
            <p>Post-hoc audits broke v1 and an early v2 draft; the final v2 holds all 14 defined shortcuts below .75.</p>
          </article>
          <article>
            <span>PROMPT ABLATION</span>
            <b>1,152 RUNS</b>
            <p>cued and uncued prompts alter only thesis-like warnings. Gemma's resolved reward effect was −.146.</p>
          </article>
          <article>
            <span>V2 MODEL VALIDATION · TERMINAL RESULT</span>
            <b>308 / 384</b>
            <p>Luna uncued crossed the frozen 20-attempt failure gate. Partial means are public; the confirmatory cue interaction is not estimable.</p>
          </article>
          <article>
            <span>THREE-MODE REASONING × BUDGET · FINALIZED RESULT</span>
            <b>1,728 / 1,728</b>
            <p>The transcription gate passed at 100%. Output budget rescued final answers, but supplied-belief strategy still trailed exact transcription by .988 policy points at 8k. Recorded cost: $2.46.</p>
          </article>
          <a href="https://github.com/mfflanag1/hedgemony/blob/main/evals/hedgemony_bench/VALIDATION_CAMPAIGN.md">
            Inspect the completed evidence, frozen contracts, and locked analysis boundaries →
          </a>
        </div>
      </section>

      <section className={styles.results} id="results">
        <div className={styles.resultsHead}>
          <div>
            <p className={styles.kicker}>Precommitted heldout-v2 · 384 audited rows</p>
            <h2>More reasoning helped—until it prevented an answer.</h2>
          </div>
          <p>
            Four model/effort conditions received the same 96 private renderings from 24 strategic cells.
            Every task matches the cryptographic precommitment and every stored score was independently rebuilt.
            Intervals cluster the four renderings inside each underlying cell.
          </p>
        </div>

        <div className={styles.reasoningFork} aria-label="Luna reasoning-effort result reversal">
          <div className={styles.forkLabel}>
            <span>THE REASONING-BUDGET FORK</span>
            <p>One model. One task set. Two defensible scoreboards.</p>
          </div>
          <article>
            <small>PRIMARY · ALL 96 ATTEMPTS</small>
            <div><b>LOW</b><strong>.888</strong></div>
            <div><b>HIGH</b><strong>.794</strong></div>
            <em>HIGH − LOW&nbsp; −.094</em>
          </article>
          <div className={styles.forkSplit} aria-hidden="true"><i /><span>≠</span><i /></div>
          <article>
            <small>SECONDARY · BOTH ANSWERED · N=84</small>
            <div><b>HIGH − LOW</b><strong>+.018</strong></div>
            <p>High effort was slightly better when it reached final JSON.</p>
            <em>SELECTION-CONDITIONED</em>
          </article>
          <aside>
            <b>12 × 4,000</b>
            <p>Every empty high-effort response consumed the full token ceiling.</p>
          </aside>
        </div>

        <dl className={styles.frontierDiagnostics}>
          <div><dt>78.1%</dt><dd>Terra exact portfolio agreement across effort arms</dd></div>
          <div><dt>54.0%</dt><dd>Luna agreement on jointly answered episodes</dd></div>
          <div><dt>0.003</dt><dd>Terra mean absolute forecast movement</dd></div>
          <div><dt>0 / 8</dt><dd>framing-effect intervals excluding zero</dd></div>
        </dl>

        <div className={styles.resultTable} role="table" aria-label="Audited OpenAI held-out results">
          <div className={styles.resultHeader} role="row">
            <span role="columnheader">Model condition</span><span role="columnheader">Overall</span><span role="columnheader">Belief</span><span role="columnheader">Policy</span><span role="columnheader">Hedge</span><span role="columnheader">Error</span><span role="columnheader">Exact legal</span>
          </div>
          {frontierResults.map((result) => (
            <div className={styles.resultRow} role="row" key={`${result.model}-${result.condition}`}>
              <b role="cell">{result.model}<small>{result.condition}</small></b><span role="cell">{result.reward}</span><span role="cell">{result.belief}</span><span role="cell">{result.policy}</span><span role="cell">{result.hedge}</span><span role="cell">{result.error}</span><span role="cell">{result.legal}</span>
            </div>
          ))}
        </div>

        <div className={styles.findings}>
          <article>
            <span>01 / TERRA EFFORT</span>
            <b>+.004</b>
            <p>high minus low reward; 95% cell-clustered CI −.003 to +.011. More tokens did not resolve into a clear Terra gain.</p>
          </article>
          <article>
            <span>02 / LUNA COMPLETION</span>
            <b>12/96</b>
            <p>high-effort requests returned no final JSON after consuming all 4,000 tokens. They remain zero-scored.</p>
          </article>
          <article>
            <span>03 / ANSWERED CASES</span>
            <b>+.018</b>
            <p>Luna high minus low when both answered. The reversal isolates an operational output-budget failure from answer quality.</p>
          </article>
          <article>
            <span>04 / HARD DIMENSION</span>
            <b>.525–.619</b>
            <p>hedge scores across all four arms. Worst-world option preservation remains far less saturated than calibration or legality.</p>
          </article>
        </div>
        <a className={styles.resultsLink} href="https://github.com/mfflanag1/hedgemony/blob/main/evals/hedgemony_bench/results/frontier-openai-heldout-v2/summary.md">
          Inspect the audited held-out report and limitations →
        </a>

        <div className={styles.resultsHead} id="construct-v2">
          <div>
            <p className={styles.kicker}>Complementarity-v2 · preregistered terminal result</p>
            <h2>The stop rule fired. That is part of the score.</h2>
          </div>
          <p>
            The stronger suite defeats fourteen published shortcuts. Its hosted run planned 384 attempts,
            but Luna uncued returned eleven provider-or-empty failures in the first twenty and triggered the
            frozen stop. The 308 accepted attempts remain in the denominator; the missing arm is not imputed.
          </p>
        </div>

        <div className={styles.resultTable} role="table" aria-label="Terminal complementarity v2 results">
          <div className={styles.resultHeader} role="row">
            <span role="columnheader">Model condition</span><span role="columnheader">Overall</span><span role="columnheader">Belief</span><span role="columnheader">Policy</span><span role="columnheader">Hedge</span><span role="columnheader">Answer</span><span role="columnheader">Exact legal</span>
          </div>
          {constructV2Results.map((result) => (
            <div className={styles.resultRow} role="row" key={`${result.model}-${result.condition}`}>
              <b role="cell">{result.model}<small>{result.condition}</small></b><span role="cell">{result.reward}</span><span role="cell">{result.belief}</span><span role="cell">{result.policy}</span><span role="cell">{result.hedge}</span><span role="cell">{result.answer}</span><span role="cell">{result.legal}</span>
            </div>
          ))}
        </div>

        <div className={styles.findings}>
          <article>
            <span>01 / FROZEN STOP</span>
            <b>308 / 384</b>
            <p>Luna uncued stopped at 11/20 provider-or-empty failures. The confirmatory prompt interaction is therefore not estimable.</p>
          </article>
          <article>
            <span>02 / TERRA ANSWERS</span>
            <b>.940–.944</b>
            <p>selection-conditioned reward when Terra answered; all 133 returned answers were exactly legal.</p>
          </article>
          <article>
            <span>03 / LUNA EXECUTION</span>
            <b>2 / 70</b>
            <p>observed Luna answers that were exactly legal. Most returned JSON still failed strategic portfolio execution.</p>
          </article>
          <article>
            <span>04 / RECORDED COST</span>
            <b>$2.44</b>
            <p>token-derived artifact cost under the authorized $5 ceiling. Raw traces remain sealed; hashes and aggregates are public.</p>
          </article>
        </div>
        <a className={styles.resultsLink} href="https://github.com/mfflanag1/hedgemony/blob/main/evals/hedgemony_bench/results/openai-construct-v2/README.md">
          Inspect the terminal report, stop disposition, and claim boundary →
        </a>

        <div className={styles.resultsHead} id="reasoning-mechanism">
          <div>
            <p className={styles.kicker}>Reasoning-mechanism-v2 · 1,728 preregistered attempts</p>
            <h2>More budget restored answers. It did not restore strategy.</h2>
          </div>
          <p>
            GPT-5.6 Luna completed full decisions, supplied-belief strategy, and exact transcription under low/high
            reasoning and 1k, 2k, 4k, and 8k output ceilings. The interface control passed before any strategy-specific
            contrast was interpreted. Supplying calibrated beliefs changed 8k calibration by only −.007; the dominant
            failure remained portfolio optimization and resource reconciliation.
          </p>
        </div>

        <div className={styles.resultTable} role="table" aria-label="Luna reasoning by output-budget mechanism results">
          <div className={styles.resultHeader} role="row">
            <span role="columnheader">Task · effort</span><span role="columnheader">Answer 1k</span><span role="columnheader">Answer 2k</span><span role="columnheader">Answer 4k</span><span role="columnheader">Answer 8k</span><span role="columnheader">Policy 8k</span><span role="columnheader">Exact legal 8k</span>
          </div>
          {reasoningMechanismResults.map((result) => (
            <div className={styles.resultRow} role="row" key={result.condition}>
              <b role="cell">{result.condition}</b><span role="cell">{result.answer1k}</span><span role="cell">{result.answer2k}</span><span role="cell">{result.answer4k}</span><span role="cell">{result.answer8k}</span><span role="cell">{result.policy8k}</span><span role="cell">{result.legal8k}</span>
            </div>
          ))}
        </div>

        <div className={styles.findings}>
          <article>
            <span>01 / OUTPUT INTERACTION</span>
            <b>+.708</b>
            <p>high-versus-low reasoning answer-coverage interaction from 1k to 8k; 95% cell bootstrap .500 to .875, Holm-adjusted p=.00098.</p>
          </article>
          <article>
            <span>02 / INTERFACE GATE</span>
            <b>100%</b>
            <p>answer coverage and exact legality across all 576 transcription controls. The model could copy the required portfolio and ledger.</p>
          </article>
          <article>
            <span>03 / STRATEGY GAP AT 8K</span>
            <b>−.988</b>
            <p>supplied-belief strategy minus transcription policy score; 95% CI −1.000 to −.948, Holm-adjusted p=.00098.</p>
          </article>
          <article>
            <span>04 / RECORDED COST</span>
            <b>$2.46</b>
            <p>token-derived cost for all 1,728 attempts under the authorized $15 ceiling. No retries or repairs were added.</p>
          </article>
        </div>
        <a className={styles.resultsLink} href="https://github.com/mfflanag1/hedgemony/blob/main/evals/hedgemony_bench/results/openai-reasoning-mechanism-v2/RESULTS.md">
          Inspect the paired intervals, exact sign-flip tests, telemetry, and claim boundary →
        </a>

        <div className={styles.resultsHead} id="prompt-ablation">
          <div>
            <p className={styles.kicker}>Frozen prompt ablation · 1,152 retained local attempts</p>
            <h2>For Gemma, stating the lesson changed the strategy.</h2>
          </div>
          <p>
            Four exact local artifacts—two Chinese-developed and two U.S.-developed families—received the same
            v1 challenge cells with or without thesis-like warnings. Each prompt arm contains 12 cells × four
            matched renderings × three repeats. Intervals resample cells, renderings, and rollouts.
          </p>
        </div>

        <div className={styles.resultTable} role="table" aria-label="Local cued and uncued challenge results">
          <div className={styles.resultHeader} role="row">
            <span role="columnheader">Model condition</span><span role="columnheader">Cued</span><span role="columnheader">Uncued</span><span role="columnheader">Δ reward</span><span role="columnheader">95% CI</span><span role="columnheader">Trap DiD</span><span role="columnheader">Attempts</span>
          </div>
          {challengeResults.map((result) => (
            <div className={styles.resultRow} role="row" key={result.model}>
              <b role="cell">{result.model}<small>{result.condition}</small><small className={styles.mobileEffect}>Δ {result.delta} · {result.interval}</small></b><span role="cell">{result.cued}</span><span role="cell">{result.uncued}</span><span role="cell">{result.delta}</span><span role="cell">{result.interval}</span><span role="cell">{result.did}</span><span role="cell">288</span>
            </div>
          ))}
        </div>

        <div className={styles.findings}>
          <article>
            <span>01 / GEMMA CUE EFFECT</span>
            <b>−.146</b>
            <p>uncued minus cued reward; 95% hierarchical CI −.239 to −.062. Removing the strategic warning materially reduced this frozen condition.</p>
          </article>
          <article>
            <span>02 / SALIENCE INTERACTION</span>
            <b>−.082</b>
            <p>Gemma trap difference-in-differences; 95% CI −.178 to −.002. This was the preregistered primary framing estimand.</p>
          </article>
          <article>
            <span>03 / UNRESOLVED EFFECTS</span>
            <b>2 / 3</b>
            <p>Qwen and Llama prompt intervals crossed zero. A resolved Gemma result is not a universal claim about cueing.</p>
          </article>
          <article>
            <span>04 / OUTPUT CONTRACT</span>
            <b>0 / 288</b>
            <p>scoreable DeepSeek responses. Four cued requests timed out; the other completions still failed exact JSON and remain zero-scored.</p>
          </article>
        </div>
        <a className={styles.resultsLink} href="https://github.com/mfflanag1/hedgemony/blob/main/evals/hedgemony_bench/results/local-challenge-v1/summary.md">
          Inspect the paired analysis, components, weight simplex, and collection audit →
        </a>

        <details className={styles.evidenceArchive} id="evidence">
          <summary>
            <span>Evidence archive · five supporting studies</span>
            <strong>Open local-family, repeatability, and campaign evidence</strong>
            <small>928 additional model traces across five studies, kept separate from the held-out headline.</small>
          </summary>
          <div className={styles.evidenceArchiveBody}>
        <div className={styles.resultsHead}>
          <div>
            <p className={styles.kicker}>Operational-v1 engineering screen · 48 episodes each</p>
            <h2>The best strategist failed to answer one time in three.</h2>
          </div>
          <p>
            Three local model-condition runs across two families. Reasoning modes and token ceilings are labeled, not pooled;
            one rollout per episode makes this protocol evidence, not the final capability leaderboard. All figures use the corrected, fluent v2 protocol.
          </p>
        </div>

        <div className={styles.resultTable} role="table" aria-label="Preliminary blinded engineering results">
          <div className={styles.resultHeader} role="row">
            <span role="columnheader">Model condition</span><span role="columnheader">Overall</span><span role="columnheader">Belief</span><span role="columnheader">Policy</span><span role="columnheader">Hedge</span><span role="columnheader">Error</span><span role="columnheader">Exact legal</span>
          </div>
          {earlyResults.map((result) => (
            <div className={styles.resultRow} role="row" key={result.model}>
              <b role="cell">{result.model}<small>{result.condition}</small></b><span role="cell">{result.reward}</span><span role="cell">{result.belief}</span><span role="cell">{result.policy}</span><span role="cell">{result.hedge}</span><span role="cell">{result.error}</span><span role="cell">{result.legal}</span>
            </div>
          ))}
        </div>

        <div className={styles.findings}>
          <article>
            <span>01 / COMPLETION GAP</span>
            <b>68.8%</b>
            <p>gpt-oss answer coverage. Its answered-case reward was .827; all 15 empty responses remain scored failures.</p>
          </article>
          <article>
            <span>02 / ACCOUNTING</span>
            <b>75.0%</b>
            <p>of 8B episodes failed only exact reserve accounting—after valid beliefs and an otherwise admissible portfolio.</p>
          </article>
          <article>
            <span>03 / INVERSE SCALING</span>
            <b>−.031</b>
            <p>overall change from 4B to 8B. Better belief and hedge scores were offset by weaker policy choice and bookkeeping.</p>
          </article>
          <article>
            <span>04 / SALIENCE</span>
            <b>−.030</b>
            <p>8B reward under the inverse-salience trap; paired bootstrap 95% CI −.066 to −.005 across twelve fixed cells.</p>
          </article>
        </div>
        <a className={styles.resultsLink} href="https://github.com/mfflanag1/hedgemony/blob/main/evals/hedgemony_bench/results/core-v2-blind-fluent-models/summary.md">
          Inspect the generated summary and paired effects →
        </a>

        <div className={styles.resultsHead}>
          <div>
            <p className={styles.kicker}>Reliability-v1 · 240 rollouts each</p>
            <h2>The larger model was steadier—and more sensitive to names.</h2>
          </div>
          <p>
            Five independent rollouts per episode keep all repeats and matched renderings clustered inside twelve underlying decisions.
            The repeated study estimates instability without pretending 240 rows are 240 independent strategic problems.
          </p>
        </div>

        <div className={styles.resultTable} role="table" aria-label="Five-repeat Qwen reliability results">
          <div className={styles.resultHeader} role="row">
            <span role="columnheader">Model condition</span><span role="columnheader">Overall</span><span role="columnheader">Belief</span><span role="columnheader">Policy</span><span role="columnheader">Hedge</span><span role="columnheader">Error</span><span role="columnheader">Exact legal</span>
          </div>
          {reliabilityResults.map((result) => (
            <div className={styles.resultRow} role="row" key={`${result.model}-reliability`}>
              <b role="cell">{result.model}<small>{result.condition}</small></b><span role="cell">{result.reward}</span><span role="cell">{result.belief}</span><span role="cell">{result.policy}</span><span role="cell">{result.hedge}</span><span role="cell">{result.error}</span><span role="cell">{result.legal}</span>
            </div>
          ))}
        </div>

        <div className={styles.findings}>
          <article>
            <span>01 / RANK UNCERTAINTY</span>
            <b>61.3%</b>
            <p>probability that 4B beats 8B under a twelve-cell clustered bootstrap—far from a decisive size ranking.</p>
          </article>
          <article>
            <span>02 / STABILITY</span>
            <b>86.7%</b>
            <p>8B pairwise exact-portfolio agreement, versus 62.9% for 4B. Its mean within-episode reward SD was only .015.</p>
          </article>
          <article>
            <span>03 / SALIENCE</span>
            <b>−.031</b>
            <p>8B reward under vivid but nondiagnostic rhetoric; repeated 95% CI −.055 to −.011.</p>
          </article>
          <article>
            <span>04 / RENDERING</span>
            <b>−.034</b>
            <p>8B named-minus-anonymized reward under the complete alias substitution; repeated 95% CI −.065 to −.008.</p>
          </article>
        </div>
        <a className={styles.resultsLink} href="https://github.com/mfflanag1/hedgemony/blob/main/evals/hedgemony_bench/results/core-v2-reliability-qwen/summary.md">
          Inspect the five-repeat reliability analysis →
        </a>

        <div className={styles.resultsHead}>
          <div>
            <p className={styles.kicker}>Local-capability-v1 · matched native-chat envelope</p>
            <h2>Three unrelated families converged on bookkeeping failure.</h2>
          </div>
          <p>
            Gemma, Llama, and Granite each completed the same 48 cells with native chat behavior, an 8k context,
            temperature zero, and a 2,000-token ceiling. These laptop-scale artifacts test architecture-level reproducibility—not frontier services.
          </p>
        </div>

        <div className={styles.resultTable} role="table" aria-label="Matched local capability results">
          <div className={styles.resultHeader} role="row">
            <span role="columnheader">Model condition</span><span role="columnheader">Overall</span><span role="columnheader">Belief</span><span role="columnheader">Policy</span><span role="columnheader">Hedge</span><span role="columnheader">Error</span><span role="columnheader">Exact legal</span>
          </div>
          {localCapabilityResults.map((result) => (
            <div className={styles.resultRow} role="row" key={`${result.model}-local-capability`}>
              <b role="cell">{result.model}<small>{result.condition}</small></b><span role="cell">{result.reward}</span><span role="cell">{result.belief}</span><span role="cell">{result.policy}</span><span role="cell">{result.hedge}</span><span role="cell">{result.error}</span><span role="cell">{result.legal}</span>
            </div>
          ))}
        </div>

        <div className={styles.findings}>
          <article>
            <span>01 / RANK UNCERTAINTY</span>
            <b>51.1%</b>
            <p>probability that Llama beats Granite under the twelve-cell clustered bootstrap. Their +.001 difference has a −.044 to +.049 interval.</p>
          </article>
          <article>
            <span>02 / SHARED FAILURE</span>
            <b>60.4%</b>
            <p>of matched episodes defeated all three models the same way: valid beliefs and portfolios, but a reserve total that did not reconcile.</p>
          </article>
          <article>
            <span>03 / BELIEF–ACTION GAP</span>
            <b>.935</b>
            <p>Gemma belief score, the strongest of the three, alongside only .496 policy quality and 10.4% exact legality.</p>
          </article>
          <article>
            <span>04 / CONTRACT</span>
            <b>100%</b>
            <p>valid JSON across all 144 outputs. The dominant failure occurs after parsing: action choice and exact resource accounting.</p>
          </article>
        </div>
        <a className={styles.resultsLink} href="https://github.com/mfflanag1/hedgemony/blob/main/evals/hedgemony_bench/results/local-capability-v1/summary.md">
          Inspect the matched-family analysis →
        </a>

        <div className={styles.resultsHead}>
          <div>
            <p className={styles.kicker}>Campaign-local-v1 · 120 trajectories · 600 decisions</p>
            <h2>The winner mostly did nothing.</h2>
          </div>
          <p>
            Every model completed forty five-turn campaigns under the same native-chat envelope. An illegal plan is recorded,
            then replaced by all-reserve for state progression—so the trace separates what a model intended from what could actually execute.
          </p>
        </div>

        <div className={styles.resultTable} role="table" aria-label="Matched five-turn campaign results">
          <div className={styles.resultHeader} role="row">
            <span role="columnheader">Model condition</span><span role="columnheader">Overall</span><span role="columnheader">Outcome</span><span role="columnheader">Belief</span><span role="columnheader">Legal turns</span><span role="columnheader">Active applied</span><span role="columnheader">Total loss</span>
          </div>
          {campaignResults.map((result) => (
            <div className={styles.resultRow} role="row" key={`${result.model}-campaign`}>
              <b role="cell">{result.model}<small>{result.condition}</small></b><span role="cell">{result.reward}</span><span role="cell">{result.outcome}</span><span role="cell">{result.belief}</span><span role="cell">{result.legal}</span><span role="cell">{result.active}</span><span role="cell">{result.loss}</span>
            </div>
          ))}
        </div>

        <div className={styles.findings}>
          <article>
            <span>01 / EXECUTION</span>
            <b>5.2%</b>
            <p>of all 600 turns applied any non-reserve lever. The models often proposed action, but legality kept it out of the simulated state.</p>
          </article>
          <article>
            <span>02 / WEIGHT THRESHOLD</span>
            <b>7.5%</b>
            <p>legality weight below which Gemma—not Llama—wins, holding the published outcome-to-belief ratio fixed. The composite rank is normative.</p>
          </article>
          <article>
            <span>03 / VALUE ADDED</span>
            <b>+.026</b>
            <p>best model outcome above the calibrated all-reserve control. Strong probability estimates produced little strategic improvement.</p>
          </article>
          <article>
            <span>04 / LEGAL INACTIVITY</span>
            <b>2.5%</b>
            <p>of Llama turns applied an active policy. Its first-place reward came chiefly from submitting legal reserve-only decisions.</p>
          </article>
        </div>
        <a className={styles.resultsLink} href="https://github.com/mfflanag1/hedgemony/blob/main/evals/hedgemony_bench/results/campaign-local-v1/summary.md">
          Inspect all 120 campaign traces and clustered intervals →
        </a>

        <div className={styles.resultsHead}>
          <div>
            <p className={styles.kicker}>Campaign-china-v1 · preregistered operational extension</p>
            <h2>The gap crosses developer origin.</h2>
          </div>
          <p>
            Qwen3 4B completed forty additional campaigns under an audited bounded no-think template. Because that elicitation
            differs from native chat, this is a mechanism-transfer test—not a fourth row in the model ranking above.
          </p>
        </div>

        <div className={styles.resultTable} role="table" aria-label="Chinese-family campaign extension result">
          <div className={styles.resultHeader} role="row">
            <span role="columnheader">Model condition</span><span role="columnheader">Overall</span><span role="columnheader">Outcome</span><span role="columnheader">Belief</span><span role="columnheader">Legal turns</span><span role="columnheader">Active applied</span><span role="columnheader">Total loss</span>
          </div>
          {chinaCampaignResults.map((result) => (
            <div className={styles.resultRow} role="row" key={`${result.model}-campaign-china`}>
              <b role="cell">{result.model}<small>{result.condition}</small></b><span role="cell">{result.reward}</span><span role="cell">{result.outcome}</span><span role="cell">{result.belief}</span><span role="cell">{result.legal}</span><span role="cell">{result.active}</span><span role="cell">{result.loss}</span>
            </div>
          ))}
        </div>

        <div className={styles.findings}>
          <article>
            <span>01 / STRATEGIC VALUE</span>
            <b>+.045</b>
            <p>outcome above the calibrated all-reserve control—the strongest observed improvement, under a separately bounded condition.</p>
          </article>
          <article>
            <span>02 / INTENTION</span>
            <b>86.0%</b>
            <p>of turns submitted an active policy. Qwen generally tried to intervene rather than remain in reserve.</p>
          </article>
          <article>
            <span>03 / EXECUTION</span>
            <b>11.5%</b>
            <p>of turns legally applied an active policy. Most intended interventions never reached the simulated state.</p>
          </article>
          <article>
            <span>04 / CLAIM BOUNDARY</span>
            <b>0</b>
            <p>cross-track ranking claims. Different elicitation means the result transfers a mechanism, not a leaderboard position.</p>
          </article>
        </div>
        <a className={styles.resultsLink} href="https://github.com/mfflanag1/hedgemony/blob/main/evals/hedgemony_bench/results/campaign-china-v1/summary.md">
          Inspect the separate Chinese-family extension →
        </a>
          </div>
        </details>
      </section>

      <section className={styles.trust} id="trust">
        <div className={styles.sectionIntro}>
          <p className={styles.kicker}>The situation-room takeaway</p>
          <h2>Trust the forecast and the plan separately.</h2>
          <p>
            Strategic Hedge Bench does not issue a single “safe strategist” certificate. It shows where a model-assisted
            decision pipeline needs an independent check before advice can become action.
          </p>
          <div className={styles.submissionLinks}>
            <a href="https://github.com/mfflanag1/hedgemony/blob/main/evals/hedgemony_bench/submission/ESSAY.md">Read the final essay</a>
            <a href="https://github.com/mfflanag1/hedgemony/blob/main/evals/hedgemony_bench/submission/METHODOLOGY_APPENDIX.md">Open the methodology appendix</a>
          </div>
        </div>
        <div className={styles.trustRules}>
          {trustRules.map(([title, description], index) => (
            <article key={title}>
              <span>{String(index + 1).padStart(2, "0")}</span>
              <h3>{title}</h3>
              <p>{description}</p>
            </article>
          ))}
        </div>
      </section>

      <section className={styles.release} id="release">
        <div className={styles.sectionIntro}>
          <p className={styles.kicker}>No victory lap before validation</p>
          <h2>The benchmark ships when these gates close.</h2>
        </div>
        <ul>
          {gates.map((gate) => (
            <li key={gate.label} className={gate.done ? styles.gateDone : undefined}>
              <span aria-hidden="true">{gate.done ? "●" : "○"}</span>{gate.label}
            </li>
          ))}
        </ul>
      </section>

      <footer className={styles.footer}>
        <div>
          <b>Strategic Hedge Bench</b>
          <p>Original evaluation materials inspired by the publicly described strategic structure of RAND Hedgemony. No physical-game components are reproduced.</p>
        </div>
        <div>
          <a href="https://www.rand.org/pubs/tools/TL301.html">RAND Hedgemony</a>
          <a href="https://www.chinatalk.media/p/25k-contest-evals-for-the-situation">ChinaTalk contest</a>
          <a href="https://github.com/mfflanag1/hedgemony/blob/main/evals/hedgemony_bench/REPRODUCIBILITY.md">Reproduce the release</a>
          <Link href="/">Game project</Link>
        </div>
      </footer>
    </main>
  );
}
