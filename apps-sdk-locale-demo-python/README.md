# Python Apps SDK locale/location + widget demo

Minimal MCP server in Python that:

- reads `_meta["openai/locale"]`
- reads `_meta["openai/userLocation"]`
- returns a widget page (`ui://widget/user-context.html`) during tool calls

## Files

- `server.py`: low-level MCP `Server` with tool + widget resource
- `widget/user-context.html`: simple widget UI

## Setup

```bash
cd /Users/karthikts/Documents/New\ project/apps-sdk-locale-demo-python
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run

```bash
uvicorn server:app --host 127.0.0.1 --port 8000
```

MCP endpoint:

- `http://127.0.0.1:8000/mcp`

## Connector fields to paste in ChatGPT

ChatGPT connector creation uses UI fields (not a JSON config file).

In ChatGPT: `Settings -> Connectors -> Create`, paste:

- Connector name: `Locale + Location Demo (Python)`
- Description: `Reads ChatGPT locale and approximate user location during tool calls and shows a widget.`
- Connector URL: `https://YOUR_PUBLIC_HOST/mcp`

For local testing, expose port 8000 first:

```bash
ngrok http 8000
```

Then use the HTTPS forwarding URL from ngrok as `https://YOUR_PUBLIC_HOST`.

## Tool

- `get_user_context(note?: string)`

Expected metadata from ChatGPT at tool-call time:

- `openai/locale` (example: `en-US`)
- `openai/userLocation` (coarse location object, optional)

## Notes

- Location can be missing; handle `null` safely.
- Do not use this for security decisions.

## Test prompt in ChatGPT

Use:

`Use the Locale + Location Demo (Python) connector and call get_user_context. Open the rendered app.`

In the rendered widget:

- Type any text in the input
- Click `Send`
- The widget calls `get_user_context` again from UI and shows:
  - locale metadata received by MCP server
  - location metadata (if present)
  - locale check status (`ok` or `missing`)
