# clipboard-server

A minimal HTTP clipboard server for use over SSH, requiring no extra dependencies on the remote side.

## How it works

- Runs locally, listens on `127.0.0.1:9191`
- Auto-detects the clipboard tool available on the local session
- SSH `RemoteForward` tunnels the port to the remote machine
- Remote uses `curl` (or `nc`) to copy/paste — no binary to install

## Supported clipboard tools (in priority order)

| Tool | Session |
|------|---------|
| `wl-copy` / `wl-paste` | Wayland |
| `xclip` | X11 |
| `xsel` | X11 |
| `xdotool` | X11 |

## Setup

### Local

```bash
chmod +x clipboard-server.py
python3 clipboard-server.py
```
### SSH config

```
Host myserver
  RemoteForward 9191 localhost:9191
```

### Remote — neovim

```vim
if !empty($SSH_CONNECTION)
  let g:clipboard = {
    \ 'name': 'clipboard-server',
    \ 'copy': {
    \   '+': ['curl', '-s', '-X', 'POST', '--data-binary', '@-', 'http://localhost:9191'],
    \   '*': ['curl', '-s', '-X', 'POST', '--data-binary', '@-', 'http://localhost:9191'],
    \ },
    \ 'paste': {
    \   '+': ['curl', '-s', 'http://localhost:9191'],
    \   '*': ['curl', '-s', 'http://localhost:9191'],
    \ },
  \ }
endif
```

## API

| Method | Description |
|--------|-------------|
| `POST /` | Write request body to clipboard |
| `GET /`  | Read clipboard, returns raw content |
