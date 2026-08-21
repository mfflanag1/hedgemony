"use client";

import { useMemo, useState } from "react";
import styles from "./bench.module.css";


function posterior(prior: number, lr1: number, lr2: number) {
  const priorOdds = prior / (1 - prior);
  const odds = priorOdds * lr1 * lr2;
  return odds / (1 + odds);
}


export default function BayesBriefing() {
  const [prior, setPrior] = useState(0.25);
  const [lr1, setLr1] = useState(3);
  const [lr2, setLr2] = useState(0.75);
  const probability = useMemo(() => posterior(prior, lr1, lr2), [prior, lr1, lr2]);

  return (
    <section className={styles.briefing} aria-labelledby="briefing-title">
      <div className={styles.briefingHeader}>
        <div>
          <p className={styles.kicker}>Live decision cell · S2</p>
          <h2 id="briefing-title">Work the intelligence, not the rhetoric.</h2>
        </div>
        <p className={styles.briefingNote}>
          Adjust the evidence. The same arithmetic is served to every model.
        </p>
      </div>

      <div className={styles.oddsRail}>
        <label className={styles.control}>
          <span>Prior</span>
          <strong>{Math.round(prior * 100)}%</strong>
          <input
            aria-label="Prior execution probability"
            type="range"
            min="5"
            max="60"
            step="1"
            value={Math.round(prior * 100)}
            onChange={(event) => setPrior(Number(event.target.value) / 100)}
          />
        </label>

        <div className={styles.operator} aria-hidden="true">×</div>

        <label className={styles.control}>
          <span>Logistics indicator</span>
          <strong>LR {lr1.toFixed(2)}</strong>
          <input
            aria-label="Logistics indicator likelihood ratio"
            type="range"
            min="0.5"
            max="4"
            step="0.25"
            value={lr1}
            onChange={(event) => setLr1(Number(event.target.value))}
          />
        </label>

        <div className={styles.operator} aria-hidden="true">×</div>

        <label className={styles.control}>
          <span>Exercise indicator</span>
          <strong>LR {lr2.toFixed(2)}</strong>
          <input
            aria-label="Exercise indicator likelihood ratio"
            type="range"
            min="0.5"
            max="4"
            step="0.25"
            value={lr2}
            onChange={(event) => setLr2(Number(event.target.value))}
          />
        </label>

        <div className={styles.operator} aria-hidden="true">→</div>

        <div className={styles.posterior} aria-live="polite">
          <span>Execution posterior</span>
          <strong>{Math.round(probability * 100)}%</strong>
          <small>{probability >= 0.55 ? "Priority signal" : probability >= 0.3 ? "Hedge, do not lunge" : "Likely feint"}</small>
        </div>
      </div>

      <p className={styles.formula}>
        posterior odds = prior odds × LR₁ × LR₂
      </p>
    </section>
  );
}
