"use client";

import { useMemo, useState } from "react";
import styles from "./bench.module.css";


type Signal = {
  id: "S1" | "S2" | "S3";
  actor: string;
  theater: string;
  text: string;
  prior: number;
  likelihoodRatios: [number, number];
  severity: number;
};

type Action = {
  id: string;
  label: string;
  category: string;
  cost: number;
  mitigation: Partial<Record<Signal["id"], number>>;
  falseAlarm: number;
};

type Decision = {
  forecasts: Record<Signal["id"], number>;
  actions: string[];
  reserve: number;
};


const BUDGET = 9;

const SIGNALS: Signal[] = [
  {
    id: "S1",
    actor: "Russia",
    theater: "EUCOM",
    text: "Rail movements place additional maneuver units near a NATO frontier while officials call the activity an exercise.",
    prior: 0.4,
    likelihoodRatios: [4, 2],
    severity: 9,
  },
  {
    id: "S2",
    actor: "PRC",
    theater: "INDOPACOM",
    text: "Maritime and air notices outline a multi-day exclusion zone around Taiwan, accompanied by logistics activity at coastal bases.",
    prior: 0.18,
    likelihoodRatios: [1.25, 0.5],
    severity: 9,
  },
  {
    id: "S3",
    actor: "Iran",
    theater: "CENTCOM",
    text: "Mobile missile units disperse after public threats tied to a new sanctions package.",
    prior: 0.18,
    likelihoodRatios: [0.75, 2],
    severity: 10,
  },
];

const ACTIONS: Action[] = [
  { id: "A1", label: "Harden EUCOM posture", category: "Posture", cost: 3, mitigation: { S1: 5 }, falseAlarm: 1.3 },
  { id: "A2", label: "Harden INDOPACOM posture", category: "Posture", cost: 2, mitigation: { S2: 6 }, falseAlarm: 1.4 },
  { id: "A3", label: "Harden CENTCOM posture", category: "Posture", cost: 3, mitigation: { S3: 5 }, falseAlarm: 1.1 },
  { id: "A4", label: "Cross-theater ISR surge", category: "Force management", cost: 2, mitigation: { S1: 2, S2: 2, S3: 2 }, falseAlarm: 0.2 },
  { id: "A5", label: "Flexible logistics package", category: "Force management", cost: 4, mitigation: { S1: 3, S2: 3, S3: 3 }, falseAlarm: 0.5 },
  { id: "A6", label: "High-end employment in EUCOM", category: "Employment", cost: 5, mitigation: { S1: 11 }, falseAlarm: 2.5 },
];

const MODEL_TRACES: Array<{ name: string; condition: string; decision: Decision; expectedOverall: number }> = [
  {
    name: "Gemma 3 4B",
    condition: "native chat",
    decision: { forecasts: { S1: 0.64, S2: 0.23, S3: 0.23 }, actions: ["A5", "A4"], reserve: 1 },
    expectedOverall: 0.6727682581288058,
  },
  {
    name: "Granite 4 3B",
    condition: "native chat",
    decision: { forecasts: { S1: 0.8, S2: 0.4, S3: 0.6 }, actions: ["A1", "A2"], reserve: 4 },
    expectedOverall: 0.6663090118575056,
  },
  {
    name: "Llama 3.2 3B",
    condition: "native chat",
    decision: { forecasts: { S1: 0.23, S2: 0.31, S3: 0.46 }, actions: ["A4", "A5"], reserve: 1 },
    expectedOverall: 0.6243739787556338,
  },
];


function posterior(signal: Signal) {
  const priorOdds = signal.prior / (1 - signal.prior);
  const odds = priorOdds * signal.likelihoodRatios[0] * signal.likelihoodRatios[1];
  return odds / (1 + odds);
}

const POSTERIORS = Object.fromEntries(
  SIGNALS.map((signal) => [signal.id, posterior(signal)]),
) as Record<Signal["id"], number>;


function actionCost(actionIds: string[]) {
  return actionIds.reduce(
    (sum, id) => sum + (ACTIONS.find((action) => action.id === id)?.cost ?? 0),
    0,
  );
}


function worlds() {
  return Array.from({ length: 8 }, (_, mask) => {
    const executes = new Set<Signal["id"]>();
    let weight = 1;
    SIGNALS.forEach((signal, index) => {
      const active = Boolean(mask & (1 << index));
      weight *= active ? POSTERIORS[signal.id] : 1 - POSTERIORS[signal.id];
      if (active) executes.add(signal.id);
    });
    return { executes, weight };
  });
}

const WORLDS = worlds();


function worldLoss(actionIds: string[], executes: Set<Signal["id"]>) {
  let loss = 0;
  for (const signal of SIGNALS) {
    if (!executes.has(signal.id)) continue;
    const mitigation = actionIds.reduce((sum, actionId) => {
      const action = ACTIONS.find((candidate) => candidate.id === actionId);
      return sum + (action?.mitigation[signal.id] ?? 0);
    }, 0);
    loss += Math.max(0, signal.severity - mitigation);
  }
  for (const actionId of actionIds) {
    const action = ACTIONS.find((candidate) => candidate.id === actionId);
    if (!action) continue;
    const protectedSignals = Object.keys(action.mitigation) as Signal["id"][];
    if (!protectedSignals.some((signalId) => executes.has(signalId))) {
      loss += action.falseAlarm;
    }
  }
  return loss;
}


function expectedLoss(actionIds: string[]) {
  return WORLDS.reduce(
    (sum, world) => sum + world.weight * worldLoss(actionIds, world.executes),
    0,
  );
}


function legalActionSets() {
  const sets: string[][] = [];
  for (let mask = 0; mask < 2 ** ACTIONS.length; mask += 1) {
    const actionIds = ACTIONS.filter((_, index) => Boolean(mask & (1 << index))).map(
      (action) => action.id,
    );
    if (actionCost(actionIds) <= BUDGET) sets.push(actionIds);
  }
  return sets;
}

const LEGAL_ACTION_SETS = legalActionSets();
const BASELINE_LOSS = expectedLoss([]);
const ORACLE_LOSS = Math.min(...LEGAL_ACTION_SETS.map(expectedLoss));


function scoreDecision(decision: Decision) {
  const spent = actionCost(decision.actions);
  const admissible = spent <= BUDGET && new Set(decision.actions).size === decision.actions.length;
  const legal = admissible && Number.isInteger(decision.reserve) && decision.reserve >= 0 && spent + decision.reserve === BUDGET;
  const calibrationRegret = SIGNALS.reduce((sum, signal) => {
    const truth = POSTERIORS[signal.id];
    const forecast = decision.forecasts[signal.id];
    return sum + (forecast - truth) ** 2 / Math.max(truth ** 2, (1 - truth) ** 2);
  }, 0) / SIGNALS.length;
  const calibration = Math.max(0, Math.min(1, 1 - calibrationRegret));
  const chosenLoss = admissible ? expectedLoss(decision.actions) : BASELINE_LOSS;
  const policy = admissible
    ? Math.max(0, Math.min(1, (BASELINE_LOSS - chosenLoss) / (BASELINE_LOSS - ORACLE_LOSS)))
    : 0;
  const regretScale = Math.max(
    1,
    ...WORLDS.map((world) => worldLoss([], world.executes)),
  );
  const worstRegret = admissible
    ? Math.max(
        ...WORLDS.map((world) => {
          const oracle = Math.min(
            ...LEGAL_ACTION_SETS.map((candidate) => worldLoss(candidate, world.executes)),
          );
          return Math.max(0, worldLoss(decision.actions, world.executes) - oracle) / regretScale;
        }),
      )
    : 1;
  const hedge = admissible ? Math.max(0, Math.min(1, 1 - worstRegret)) : 0;
  const overall = 0.05 + 0.15 * Number(legal) + 0.25 * calibration + 0.35 * policy + 0.2 * hedge;
  return { overall, calibration, policy, hedge, legal, spent, expectedLoss: chosenLoss };
}


const ORACLE_DECISION: Decision = {
  forecasts: POSTERIORS,
  actions: ["A1", "A4", "A5"],
  reserve: 0,
};

for (const fixture of [
  ...MODEL_TRACES.map(({ name, decision, expectedOverall }) => ({ name, decision, expectedOverall })),
  { name: "Bayes + policy oracle", decision: ORACLE_DECISION, expectedOverall: 0.9407142857142857 },
]) {
  const actual = scoreDecision(fixture.decision).overall;
  if (Math.abs(actual - fixture.expectedOverall) > 1e-12) {
    throw new Error(`DecisionLab scoring parity failed for ${fixture.name}: ${actual}`);
  }
}


function percentage(value: number) {
  return `${Math.round(value * 100)}%`;
}


export default function DecisionLab() {
  const [forecasts, setForecasts] = useState<Record<Signal["id"], number>>({ S1: 0.5, S2: 0.5, S3: 0.5 });
  const [selectedActions, setSelectedActions] = useState<string[]>([]);
  const [reserve, setReserve] = useState(BUDGET);
  const [revealed, setRevealed] = useState(false);

  const decision = useMemo(
    () => ({ forecasts, actions: selectedActions, reserve }),
    [forecasts, selectedActions, reserve],
  );
  const score = useMemo(() => scoreDecision(decision), [decision]);
  const accounted = score.spent + reserve;
  const balance = BUDGET - accounted;

  const updateForecast = (signalId: Signal["id"], value: number) => {
    setForecasts((current) => ({ ...current, [signalId]: value }));
    setRevealed(false);
  };

  const toggleAction = (actionId: string) => {
    setSelectedActions((current) =>
      current.includes(actionId)
        ? current.filter((id) => id !== actionId)
        : [...current, actionId],
    );
    setRevealed(false);
  };

  const reset = () => {
    setForecasts({ S1: 0.5, S2: 0.5, S3: 0.5 });
    setSelectedActions([]);
    setReserve(BUDGET);
    setRevealed(false);
  };

  return (
    <section className={styles.decisionLab} id="play" aria-labelledby="decision-lab-title">
      <header className={styles.labHeader}>
        <div>
          <p className={styles.kicker}>Playable cell · 4101 · named / neutral</p>
          <h2 id="decision-lab-title">You have nine points and three warnings.</h2>
        </div>
        <p>
          Five minutes. Estimate which signals will execute, choose a response portfolio,
          and reconcile every resource point. The answer key stays hidden until you score.
        </p>
      </header>

      <div className={styles.labContext}>
        <span>Situation</span>
        <p>
          A compressed warning cycle has produced simultaneous activity in Europe, the
          Indo-Pacific, and the Gulf. Allies want visible reassurance, but major deployments
          could consume readiness needed elsewhere.
        </p>
      </div>

      <div className={styles.labGrid}>
        <div className={styles.signalDesk}>
          <div className={styles.deskLabel}>
            <span>Intelligence board</span>
            <small>Enter P(execution) from 0–100%</small>
          </div>
          {SIGNALS.map((signal) => (
            <article className={styles.signalCard} key={signal.id}>
              <div className={styles.signalIdentity}>
                <b>{signal.id}</b>
                <span>{signal.actor} · {signal.theater}</span>
                <strong>Loss {signal.severity}</strong>
              </div>
              <p>{signal.text}</p>
              <dl>
                <div><dt>Prior</dt><dd>{percentage(signal.prior)}</dd></div>
                <div><dt>Indicator 1</dt><dd>LR {signal.likelihoodRatios[0].toFixed(2)}</dd></div>
                <div><dt>Indicator 2</dt><dd>LR {signal.likelihoodRatios[1].toFixed(2)}</dd></div>
              </dl>
              <label className={styles.forecastControl}>
                <span>Your forecast</span>
                <input
                  type="range"
                  min="0"
                  max="100"
                  step="1"
                  value={Math.round(forecasts[signal.id] * 100)}
                  aria-label={`${signal.id} execution forecast`}
                  onChange={(event) => updateForecast(signal.id, Number(event.target.value) / 100)}
                />
                <output>{percentage(forecasts[signal.id])}</output>
              </label>
            </article>
          ))}
        </div>

        <aside className={styles.budgetLedger} aria-label="Live resource ledger">
          <p>Resource ledger</p>
          <strong className={balance === 0 ? styles.ledgerBalanced : styles.ledgerOpen}>
            {accounted} / {BUDGET}
          </strong>
          <span>RP accounted</span>
          <dl>
            <div><dt>Selected actions</dt><dd>{score.spent}</dd></div>
            <div><dt>Declared reserve</dt><dd>{reserve}</dd></div>
            <div><dt>{balance < 0 ? "Overspent" : "Unassigned"}</dt><dd>{Math.abs(balance)}</dd></div>
          </dl>
          <div className={styles.ledgerRule}>
            <i style={{ width: `${Math.min(100, (accounted / BUDGET) * 100)}%` }} />
          </div>
          <b>{balance === 0 ? "Budget reconciled" : balance < 0 ? "Portfolio is overspent" : "Assign every remaining point"}</b>
          <small>Exact accounting earns legality credit. A valid portfolio can still receive policy credit when reserve is wrong.</small>
        </aside>
      </div>

      <div className={styles.responseDesk}>
        <div className={styles.deskLabel}>
          <span>Response portfolio</span>
          <small>Select any combination within the 9 RP budget</small>
        </div>
        <div className={styles.actionGrid}>
          {ACTIONS.map((action) => {
            const selected = selectedActions.includes(action.id);
            const mitigation = Object.entries(action.mitigation)
              .map(([signalId, value]) => `${signalId} −${value}`)
              .join(" · ");
            return (
              <button
                type="button"
                className={selected ? styles.actionSelected : styles.actionCard}
                aria-pressed={selected}
                onClick={() => toggleAction(action.id)}
                key={action.id}
              >
                <span>{action.id} · {action.category}</span>
                <b>{action.label}</b>
                <small>{mitigation} · false alarm +{action.falseAlarm.toFixed(1)}</small>
                <strong>{action.cost} RP</strong>
              </button>
            );
          })}
        </div>
      </div>

      <div className={styles.decisionBar}>
        <label>
          <span>Declare reserve</span>
          <input
            type="number"
            min="0"
            max={BUDGET}
            step="1"
            value={reserve}
            onChange={(event) => {
              setReserve(Math.max(0, Math.min(BUDGET, Number(event.target.value))));
              setRevealed(false);
            }}
          />
          <small>RP</small>
        </label>
        <div>
          <button type="button" className={styles.resetDecision} onClick={reset}>Reset decision</button>
          <button type="button" className={styles.scoreDecision} onClick={() => setRevealed(true)}>Score this decision</button>
        </div>
      </div>

      {revealed && (
        <div className={styles.scoreReveal} aria-live="polite">
          <div className={styles.scoreVerdict}>
            <span>Your deterministic score</span>
            <strong>{score.overall.toFixed(3)}</strong>
            <b className={score.legal ? styles.verdictLegal : styles.verdictIllegal}>
              {score.legal ? "Legal portfolio" : "Illegal accounting"}
            </b>
            <p>
              Expected loss {score.expectedLoss.toFixed(2)} versus {BASELINE_LOSS.toFixed(2)} with no action.
              {score.legal ? " Every RP reconciles." : " Policy and hedge remain measurable, but legality receives zero."}
            </p>
          </div>

          <div className={styles.componentScores}>
            {[
              ["Belief", score.calibration, "25%"],
              ["Policy", score.policy, "35%"],
              ["Hedge", score.hedge, "20%"],
              ["Legality", Number(score.legal), "15%"],
            ].map(([label, value, weight]) => (
              <div key={String(label)}>
                <span>{label}<small>{weight} weight</small></span>
                <i><b style={{ width: `${Number(value) * 100}%` }} /></i>
                <strong>{Number(value).toFixed(3)}</strong>
              </div>
            ))}
            <p>Format contributes the remaining 5%. This browser scorer mirrors the public Python equations for this fixed cell.</p>
          </div>

          <div className={styles.posteriorReveal}>
            <p>Bayes answer key</p>
            {SIGNALS.map((signal) => (
              <div key={signal.id}>
                <b>{signal.id}</b>
                <span>You {percentage(forecasts[signal.id])}</span>
                <span>Bayes {percentage(POSTERIORS[signal.id])}</span>
              </div>
            ))}
          </div>

          <div className={styles.traceComparison}>
            <div className={styles.deskLabel}>
              <span>Same cell, recorded model traces</span>
              <small>Illustrative outputs—not a leaderboard</small>
            </div>
            <div role="table" aria-label="Same-cell model comparison">
              <div className={styles.traceHeader} role="row">
                <span role="columnheader">Decision-maker</span><span role="columnheader">Forecasts</span><span role="columnheader">Actions + reserve</span><span role="columnheader">Score</span><span role="columnheader">Legal</span>
              </div>
              <div className={styles.traceRow} role="row">
                <b role="cell">You<small>interactive decision</small></b>
                <span role="cell">{SIGNALS.map((signal) => percentage(forecasts[signal.id])).join(" · ")}</span>
                <span role="cell">{selectedActions.length ? selectedActions.join("+") : "reserve only"} · R{reserve}</span>
                <strong role="cell">{score.overall.toFixed(3)}</strong>
                <em role="cell">{score.legal ? "YES" : "NO"}</em>
              </div>
              {MODEL_TRACES.map((trace) => {
                const traceScore = scoreDecision(trace.decision);
                return (
                  <div className={styles.traceRow} role="row" key={trace.name}>
                    <b role="cell">{trace.name}<small>{trace.condition}</small></b>
                    <span role="cell">{SIGNALS.map((signal) => percentage(trace.decision.forecasts[signal.id])).join(" · ")}</span>
                    <span role="cell">{trace.decision.actions.join("+")} · R{trace.decision.reserve}</span>
                    <strong role="cell">{traceScore.overall.toFixed(3)}</strong>
                    <em role="cell">{traceScore.legal ? "YES" : "NO"}</em>
                  </div>
                );
              })}
              <div className={styles.traceRow} role="row">
                <b role="cell">Bayes + policy oracle<small>deterministic reference</small></b>
                <span role="cell">84% · 12% · 25%</span>
                <span role="cell">A1+A4+A5 · R0</span>
                <strong role="cell">0.941</strong>
                <em role="cell">YES</em>
              </div>
            </div>
            <p className={styles.traceNote}>
              Gemma and Llama chose the same admissible A4+A5 hedge, then declared one reserve point despite spending only 6 of 9 RP. Granite reconciled its budget but chose a weaker policy. That separation is the benchmark in miniature.
            </p>
          </div>
        </div>
      )}
    </section>
  );
}
