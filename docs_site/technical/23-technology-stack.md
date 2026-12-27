# Technology Stack

What ANUMAAN is built with, and why. Reasons behind the larger choices: [Engineering Decisions](24-engineering-decisions.md).

| Part | Technology | Why |
|---|---|---|
| Engine model and monitoring | Python, NumPy, SciPy | The same code serves the live application, the tests and the experiments |
| Learned models | scikit-learn | Small models that train in minutes and run on a small server |
| Service | FastAPI and Uvicorn, WebSocket | One process publishes many clients; messages are checked against a schema |
| Recordings | Parquet with a hash manifest | Compact, readable elsewhere, and changes can be detected |
| CAN link | python-can and cantools on a virtual bus | The same frames as a real bus, without hardware |
| Web application | React, TypeScript, Vite | Types generated from the service's schema |
| 3D view | Three.js through React Three Fiber | Runs in the browser with nothing to install |
| Copilot | Google Gemini, or a local model through Ollama | It explains the state; it never decides. Without a model it answers from the live data itself |
| Search in the manuals | A small language model (all-MiniLM-L6-v2) with ONNX Runtime | Finds passages by meaning on the server's own processor; nothing to pay, no database |
| Tests | pytest, Vitest, Playwright | Physics and logic, interface parts, and the whole application in a real browser |
| Delivery | Docker, GitHub Actions | The same image everywhere; every push is tested |
| Hosting | Vercel (website), an ARM server on Oracle Cloud (service), Render (backup service) | The website moves to the backup by itself when the main service does not answer |

## Live addresses

| Part | Address |
|---|---|
| Application | [www.midnight-ciphers.in](https://www.midnight-ciphers.in) |
| Service | [api.midnight-ciphers.in](https://api.midnight-ciphers.in/ready) |
| Interface description | [api.midnight-ciphers.in/docs](https://api.midnight-ciphers.in/docs) |

## Repository

```text
backend/
  sim/         the simulated engine (physics, wear, sensors)
  sources/     where frames come from: simulator, CAN link
  detect/      sensor check, healthy reference, alarms, drift
  diagnose/    fault ranking, second opinion, maintenance advice
  prognose/    time to limit, life use, remaining life
  status/      GO, ADVISORY, CAUTION, NO-GO
  mission/     mission outlook, glide
  runtime/     runs the engines and the steps in order
  server/      REST, WebSocket, state message
  agent/       copilot
configs/       engines, faults, limits, laws: every number with its source
frontend/      web application
tests/         automatic tests
docs/          engineering documents and verification reports
docs_site/     this website
```

Folders not listed here hold research code that the application does not use.

## Related Systems

- [System Architecture](04-system-architecture.md)
- [Validation and Experiments](21-validation-and-experiments.md)
