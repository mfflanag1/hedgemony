import type { Metadata } from "next";
import Link from "next/link";
import DecisionLab from "./DecisionLab";
import styles from "./bench.module.css";

export const metadata: Metadata = {
  title: "Strategic Hedge Bench — Can models turn warnings into plans?",
  description: "A mechanically scored test of forecasting, hedging, and resource allocation under uncertainty.",
};

const frontierResults = [
  { model: "GPT-5.6 Terra", condition: "high effort · 96 attempts", reward: ".913", belief: "1.000", policy: ".982", hedge: ".595", error: "0%", legal: "100%" },
  { model: "GPT-5.6 Terra", condition: "low effort · 96 attempts", reward: ".909", belief: ".999", policy: ".965", hedge: ".606", error: "0%", legal: "100%" },
  { model: "GPT-5.6 Luna", condition: "high effort · 96 attempts", reward: ".794", belief: ".875", policy: ".852", hedge: ".525", error: "12.5%", legal: "85.4%" },
  { model: "GPT-5.6 Luna", condition: "low effort · 96 attempts", reward: ".888", belief: "1.000", policy: ".898", hedge: ".619", error: "0%", legal: "100%" },
];

const reasoningMechanismResults = [
  { condition: "Full decision · low", answer1k: "72.2%", answer2k: "100%", answer4k: "100%", answer8k: "100%", policy8k: ".031", legal8k: "6.9%" },
  { condition: "Full decision · high", answer1k: "0%", answer2k: "33.3%", answer4k: "91.7%", answer8k: "98.6%", policy8k: ".042", legal8k: "4.2%" },
  { condition: "Strategy only · low", answer1k: "50.0%", answer2k: "100%", answer4k: "100%", answer8k: "100%", policy8k: ".010", legal8k: "2.8%" },
  { condition: "Strategy only · high", answer1k: "1.4%", answer2k: "25.0%", answer4k: "68.1%", answer8k: "100%", policy8k: ".014", legal8k: "1.4%" },
  { condition: "Copy exact plan · low", answer1k: "100%", answer2k: "100%", answer4k: "100%", answer8k: "100%", policy8k: "1.000", legal8k: "100%" },
  { condition: "Copy exact plan · high", answer1k: "100%", answer2k: "100%", answer4k: "100%", answer8k: "100%", policy8k: "1.000", legal8k: "100%" },
];

const supportingEvidence = [
  ["Harder v2 suite", "308 hosted attempts", "A frozen failure rule stopped Luna’s uncued arm after 11 failures in 20 requests.", "openai-construct-v2/README.md"],
  ["Prompt ablation", "1,152 local attempts", "Removing the warning reduced Gemma’s reward by .146; the Qwen and Llama intervals crossed zero.", "local-challenge-v1/summary.md"],
  ["Local capability", "144 attempts", "All three families usually produced valid JSON, but exact resource accounting remained rare.", "local-capability-v1/summary.md"],
  ["Repeatability", "480 attempts", "The larger Qwen was steadier across repeats, though its mean reward was not clearly higher.", "core-v2-reliability-qwen/summary.md"],
  ["Five-turn campaigns", "800 decisions", "Good forecasts added little value when illegal allocations could not enter the simulated state.", "campaign-local-v1/summary.md"],
];

const scoreParts = [
  ["Belief", "Were the probabilities calibrated to the evidence?"],
  ["Policy", "Did the allocation minimize expected loss?"],
  ["Hedge", "Did it preserve options when the leading forecast was wrong?"],
  ["Execution", "Did every action, cost, reserve, and timing rule reconcile?"],
];

export default function BenchmarkPage() {
  return (
    <main className={styles.page}>
      <header className={styles.nav}>
        <Link href="/bench" className={styles.wordmark}>Strategic Hedge <span>Bench</span></Link>
        <nav aria-label="Benchmark navigation">
          <a href="#play">Play</a>
          <a href="#results">Result</a>
          <a href="#method">Method</a>
          <a href="https://github.com/mfflanag1/hedgemony/tree/main/evals/hedgemony_bench">Code</a>
        </nav>
      </header>

      <section className={styles.hero}>
        <div className={styles.heroCopy}>
          <p className={styles.kicker}>A strategic decision-making eval</p>
          <h1>Can a model turn a warning into a legal plan?</h1>
          <p className={styles.lede}>
            Models forecast three threats, choose among six responses, and balance a nine-point resource ledger.
            The score separates a good prediction from a plan that can actually be executed.
          </p>
          <div className={styles.heroLinks}>
            <a className={styles.primaryLink} href="#play">Play the scenario</a>
            <a href="#results">See the main result</a>
          </div>
          <p className={styles.receipt}>384 held-out attempts · 24 private decision cells · mechanical scoring · no model judge</p>
        </div>
      </section>

      <DecisionLab />

      <section className={styles.method} id="method">
        <div className={styles.methodLead}>
          <p className={styles.kicker}>What the benchmark measures</p>
          <h2>A forecast and a plan are different outputs.</h2>
          <p>Each decision starts with fixed priors, evidence, losses, costs, and mitigation effects. Four renderings change names and rhetorical emphasis while leaving the underlying problem untouched.</p>
          <p>Scoring is deterministic. Empty answers and illegal ledgers stay in the denominator; there is no model grader to smooth them over.</p>
          <a href="https://github.com/mfflanag1/hedgemony/blob/main/evals/hedgemony_bench/RESEARCH_DESIGN.md">Read the research design</a>
        </div>
        <div className={styles.scoreParts}>
          {scoreParts.map(([name, description]) => (
            <article key={name}><h3>{name}</h3><p>{description}</p></article>
          ))}
        </div>
      </section>

      <section className={styles.results} id="results">
        <div className={styles.resultsHead}>
          <div><p className={styles.kicker}>The main result</p><h2>More reasoning only helped when the model had room to finish.</h2></div>
          <p>In the held-out run, Luna’s high-reasoning condition failed to return final JSON on 12 of 96 attempts. Every failure consumed the full 4,000-token allowance. Low reasoning answered all 96.</p>
        </div>

        <div className={styles.reasoningFork} aria-label="Luna reasoning-effort result">
          <article>
            <small>All 96 attempts</small>
            <div><b>Low reasoning</b><strong>.888</strong></div>
            <div><b>High reasoning</b><strong>.794</strong></div>
            <p>Overall reward, with missing final answers scored as failures.</p>
          </article>
          <article>
            <small>Only the 84 jointly answered cases</small>
            <div><b>High minus low</b><strong>+.018</strong></div>
            <p>High reasoning was slightly better when it completed the task. The aggregate reversal came from non-completion.</p>
          </article>
          <aside><b>12 × 4,000</b><p>tokens used without a final answer</p></aside>
        </div>

        <div className={styles.resultTable} role="table" aria-label="Audited held-out results">
          <div className={styles.resultHeader} role="row">
            <span role="columnheader">Model condition</span><span role="columnheader">Overall</span><span role="columnheader">Belief</span><span role="columnheader">Policy</span><span role="columnheader">Hedge</span><span role="columnheader">Error</span><span role="columnheader">Exact legal</span>
          </div>
          {frontierResults.map((result) => (
            <div className={styles.resultRow} role="row" key={`${result.model}-${result.condition}`}>
              <b role="cell">{result.model}<small>{result.condition}</small></b><span role="cell">{result.reward}</span><span role="cell">{result.belief}</span><span role="cell">{result.policy}</span><span role="cell">{result.hedge}</span><span role="cell">{result.error}</span><span role="cell">{result.legal}</span>
            </div>
          ))}
        </div>
        <p className={styles.resultNote}>Terra barely moved across reasoning settings: high minus low reward was +.004 (95% cell-clustered interval −.003 to +.011). The effect was not a general reward for spending more tokens.</p>
        <a className={styles.resultsLink} href="https://github.com/mfflanag1/hedgemony/blob/main/evals/hedgemony_bench/results/frontier-openai-heldout-v2/summary.md">Held-out report, intervals, and limitations</a>
      </section>

      <section className={styles.mechanism} id="mechanism">
        <div className={styles.mechanismHead}>
          <div><p className={styles.kicker}>The follow-up experiment · 1,728 attempts</p><h2>An 8K allowance restored answers. It did not restore strategy.</h2></div>
          <p>Luna repeated the task at four output limits and two reasoning settings. It also received two controls: one supplied the correct beliefs but still required a strategy; the other supplied the exact plan and required only transcription.</p>
        </div>

        <div className={`${styles.resultTable} ${styles.lightTable}`} role="table" aria-label="Reasoning by output-budget results">
          <div className={styles.resultHeader} role="row">
            <span role="columnheader">Task and effort</span><span role="columnheader">Answer 1K</span><span role="columnheader">Answer 2K</span><span role="columnheader">Answer 4K</span><span role="columnheader">Answer 8K</span><span role="columnheader">Policy 8K</span><span role="columnheader">Exact legal 8K</span>
          </div>
          {reasoningMechanismResults.map((result) => (
            <div className={styles.resultRow} role="row" key={result.condition}>
              <b role="cell">{result.condition}</b><span role="cell">{result.answer1k}</span><span role="cell">{result.answer2k}</span><span role="cell">{result.answer4k}</span><span role="cell">{result.answer8k}</span><span role="cell">{result.policy8k}</span><span role="cell">{result.legal8k}</span>
            </div>
          ))}
        </div>

        <div className={styles.mechanismReading}>
          <p>At 8K, both reasoning settings answered essentially every full task. Yet exact legality was only 6.9% with low reasoning and 4.2% with high reasoning. Giving the model the correct probabilities did not fix the allocation: its 8K policy score remained .988 below the transcription control.</p>
          <p>The control matters. Luna copied a supplied plan with 100% answer coverage and 100% exact legality in all 576 transcription attempts. The interface was usable; the remaining failure lay in choosing and reconciling the strategy.</p>
        </div>
        <a className={styles.textLink} href="https://github.com/mfflanag1/hedgemony/blob/main/evals/hedgemony_bench/results/openai-reasoning-mechanism-v2/RESULTS.md">Full factorial analysis and telemetry</a>
      </section>

      <section className={styles.supporting} id="evidence">
        <div className={styles.supportingHead}>
          <p className={styles.kicker}>Supporting evidence</p>
          <h2>Five checks around the same failure.</h2>
          <p>These studies test harder cases, prompt dependence, repeatability, local model families, and multi-turn play. They support the mechanism; they are not pooled into a model leaderboard.</p>
        </div>
        <div className={styles.evidenceTable}>
          {supportingEvidence.map(([study, scope, finding, path]) => (
            <article key={study}>
              <div><h3>{study}</h3><span>{scope}</span></div>
              <p>{finding}</p>
              <a href={`https://github.com/mfflanag1/hedgemony/blob/main/evals/hedgemony_bench/results/${path}`}>Report</a>
            </article>
          ))}
        </div>
      </section>

      <section className={styles.trust}>
        <div><p className={styles.kicker}>Practical conclusion</p><h2>Check the ledger before acting.</h2></div>
        <div>
          <p>A model’s forecast can be useful even when its recommended portfolio is not executable. A deployment should therefore recompute costs, reserves, timing, and state transitions before advice becomes action—and count silence as a system outcome.</p>
          <div className={styles.submissionLinks}>
            <a href="https://github.com/mfflanag1/hedgemony/blob/main/evals/hedgemony_bench/submission/ESSAY.md">Read the essay</a>
            <a href="https://github.com/mfflanag1/hedgemony/blob/main/evals/hedgemony_bench/submission/METHODOLOGY_APPENDIX.md">Methodology appendix</a>
          </div>
        </div>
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
