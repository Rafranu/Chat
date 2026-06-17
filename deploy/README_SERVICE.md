Systemd service instructions for Chat app

This file explains how to install and manage the systemd unit shipped in `deploy/chat.service`.

1. Copy unit to system location and enable service:

```bash
sudo cp deploy/chat.service /etc/systemd/system/chat.service
sudo systemctl daemon-reload
sudo systemctl enable --now chat.service
```

2. Check status / logs:

```bash
sudo systemctl status chat.service
sudo journalctl -u chat.service -f
```

3. Manage service:

```bash
sudo systemctl restart chat.service
sudo systemctl stop chat.service
```

Notes:
- Edit `deploy/chat.service` if your project path or username differ from `/home/ramon/Documents/GitHub/Chat` and `ramon`.
- The service runs `start_waitress.sh` and redirects output to `chat.log` in the project directory.
