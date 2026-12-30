# Simple SSE

A minimal FastAPI server that streams a response token by token using Server-Sent Events (SSE).

## Install

```bash
pip install fastapi uvicorn httpx
```

## Run the server

```bash
uvicorn server:app --reload
```

The server runs at `http://localhost:8000`.

## Endpoints

| Method | Path      | Description                                              |
| ------ | --------- | -------------------------------------------------------- |
| GET    | `/`       | Health check                                             |
| GET    | `/events` | SSE stream: one `token` event per word, then a `done` event |

## Try it

With curl (`-N` disables buffering):

```bash
curl -N http://localhost:8000/events
```

Example output:

```
id: 1
event: token
data: {"id": 1, "token": "Hello! ", "timestamp": "2026-12-30T10:00:00.000000"}

...

event: done
data: {"total_tokens": 16}
```

Or open `consume.ipynb` and run all cells to consume the stream with `httpx`.
