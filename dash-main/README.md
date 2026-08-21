# Workstation Manager

A modern operations console for centralized management of physical Windows workstations on a local network. This milestone focuses on the browser UI, typed domain models, mock API contracts, role-aware navigation, monitoring views, scheduling, bulk-operation patterns, alerts, and audit history. It does not include remote desktop control or the future Windows Agent.

## Stack

- React + TypeScript + Vite
- Tailwind CSS utilities with a custom operations-console design system
- Lucide icons
- Mock API modules designed to be replaced by a FastAPI client

## Local development

Install dependencies with `npm install`, then run the app with `npm run dev`. The production bundle can be checked with `npm run build`.

## Environment

The current milestone does not require secrets or external services. Future backend configuration should be added through environment variables, never committed values.

## Docker preparation

The UI is ready to be placed behind a future `frontend` service in Docker Compose alongside FastAPI, PostgreSQL, and Redis. Backend services are intentionally not included until the API and data contracts are agreed.
