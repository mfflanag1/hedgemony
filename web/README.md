# Hedgemony web workspace

This pnpm/Turborepo workspace contains two related projects:

- `apps/frontend`: the Strategic Hedge Bench microsite and playable Hedgemony interfaces;
- `apps/engine`: the Colyseus multiplayer server used by the game prototype.

The contest microsite at `/bench` is self-contained and does not require the multiplayer engine or a database.

## Local development

Requires Node 20 or newer and pnpm 9.

```bash
pnpm install --frozen-lockfile

# Contest microsite and frontend only
pnpm --filter @hedgemony/frontend dev

# Frontend and multiplayer engine
pnpm dev
```

Useful checks:

```bash
pnpm --filter @hedgemony/frontend build
pnpm typecheck
pnpm test
```

## Routes

| Route | Purpose |
| --- | --- |
| `/bench` | Strategic Hedge Bench microsite and playable evaluation cell |
| `/classic/new` | Create a classic-mode game |
| `/classic/[id]` | Classic multiplayer room |
| `/games/new` | Create a Takeoff game |
| `/games/[id]` | Takeoff multiplayer room |

The benchmark is submission-ready. The multiplayer game remains an applied research prototype: it has room creation, turn progression, card play, White Cell controls, and optional Postgres snapshots, but it has not received production security or load testing.

## Workspace layout

```text
web/
  apps/
    frontend/     Next.js interface
    engine/       Colyseus server
  packages/
    db/           Drizzle schema and migrations
    shared/       Shared game types
    spec/         Card-catalog parser and generated source data
```

## Deployment

For the public contest microsite, deploy only the frontend. The existing `vercel.json` builds `@hedgemony/frontend` from this workspace.

For a public multiplayer game, deploy the frontend and engine as separate services and provision Postgres. Set the frontend's `NEXT_PUBLIC_ENGINE_WS_URL` to the public secure WebSocket URL for the engine. Do not expose the card-editing or room-management surfaces publicly without access controls.

## Source material

The game specifications live in `../ORIGINAL/` and `../AI_VARIANT/`. The frontend and engine are implementations of those documents; rule changes should be made at the source and then propagated through the card parser.
