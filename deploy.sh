#!/usr/bin/env bash
# Despliega o actualiza el bot en un servidor Debian por SSH (necesita sudo allí).
#   ./deploy.sh HOST          instala lo que falte, trae el código de GitHub y reinicia el bot
#   ./deploy.sh HOST --env    además reescribe su .env: Telegram y lo de CIVORIA_* (de tu .env) y la sesión del juego
#                             (de la ventana abierta). Hazlo la primera vez y cuando caduque la cookie.
set -euo pipefail
host=${1:?Uso: ./deploy.sh HOST [--env]}
cd "$(dirname "$0")"
# Se despliega lo que hay subido en tu remoto (por HTTPS: el servidor no tiene tu clave), no tu copia local.
REPO=$(git remote get-url origin | sed -E 's#^git@([^:]+):#https://\1/#')

if [ "$(git rev-parse HEAD)" != "$(git rev-parse '@{u}' 2>/dev/null)" ] || [ -n "$(git status --porcelain)" ]; then
    echo "Aviso: tienes cambios sin subir; el servidor recibirá lo que hay en GitHub." >&2
fi

ssh "$host" REPO="$REPO" bash -s <<'REMOTO'
set -euo pipefail
dir=/opt/civoria/civoria-cli
# Requisitos del servidor: se comprueban, no se instalan (es tu máquina).
falta=""
for c in git curl python3 sudo systemctl; do command -v "$c" >/dev/null || falta="$falta $c"; done
python3 -c 'import sys, venv, ensurepip; sys.exit(sys.version_info < (3, 11))' 2>/dev/null || falta="$falta python3-venv(>=3.11)"
[ -z "$falta" ] || { echo "Faltan en el servidor:$falta. En Debian: sudo apt install git curl python3-venv chromium" >&2; exit 1; }
# Usuario propio sin sudo: el agente no corre con tu cuenta.
getent passwd civoria >/dev/null || sudo useradd --system --create-home --home-dir /opt/civoria --shell /usr/sbin/nologin civoria
sudo chmod 750 /opt/civoria
# con sudo: /opt/civoria es privado y tu usuario no ve lo que hay dentro
sudo test -d "$dir/.git" || sudo -u civoria -H git clone -q "$REPO" "$dir"
sudo -u civoria -H git -C "$dir" pull -q --ff-only
sudo test -x /opt/civoria/.local/bin/claude || sudo -u civoria -H bash -c 'cd ~ && curl -fsSL https://claude.ai/install.sh | bash' >/dev/null
# Playwright solo para enviar órdenes: abre el Chromium del sistema sin ventana mientras dura cada una.
sudo test -x /opt/civoria/venv/bin/python || { sudo -u civoria -H python3 -m venv /opt/civoria/venv && sudo -u civoria -H /opt/civoria/venv/bin/pip install -q playwright; }
command -v chromium >/dev/null || command -v chromium-browser >/dev/null || echo "Aviso: no hay Chromium en el servidor; el bot podrá consultar pero no enviar órdenes." >&2
sudo install -m 644 "$dir/civoria-bot.service" /etc/systemd/system/civoria-bot.service
sudo install -m 644 "$dir/civoria-vigila.service" "$dir/civoria-vigila.timer" /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable -q --now civoria-vigila.timer  # avisa de lo nuevo cada 30 min (CIVORIA_AVISOS=0 lo calla)
echo "Código: $(sudo -u civoria git -C "$dir" log --oneline -1) · Claude Code $(sudo -u civoria -H /opt/civoria/.local/bin/claude --version)"
REMOTO

if [ "${2:-}" = "--env" ]; then
    # Se arma entero aquí antes de enviar: si falta algo, el .env del servidor no se toca.
    env_txt=$(grep -E '^(TELEGRAM_(BOT_TOKEN|CHAT_ID)|CIVORIA_(BOT_TOKEN|AGENT|CLAUDE_MODEL|CODEX_MODEL|AVISOS))=' .env && ./civ.py cookie)
    [ "$(printf '%s\n' "$env_txt" | grep -cE '^TELEGRAM_(BOT_TOKEN|CHAT_ID)=')" -eq 2 ] || { echo "Faltan TELEGRAM_BOT_TOKEN o TELEGRAM_CHAT_ID en .env" >&2; exit 1; }
    printf '%s\n' "$env_txt" | ssh "$host" 'sudo -u civoria -H sh -c "umask 077; cat > /opt/civoria/civoria-cli/.env"'
    echo ".env del servidor actualizado (Telegram y sesión del juego)"
fi

# Memoria compartida (notas.md): manda la del servidor, que es donde escribe el bot. La tuya solo sube si allí no hay.
# shortcut: una nota añadida solo en tu equipo se pierde al desplegar; añádelas con `/recuerda` o antes del primer despliegue.
# Lo mismo con reglas.md, las reglas del juego que apunta el bot.
for f in notas.md reglas.md; do
    if ssh "$host" "sudo test -s /opt/civoria/civoria-cli/$f"; then
        ssh "$host" "sudo cat /opt/civoria/civoria-cli/$f" > "$f"
    elif [ -s "$f" ]; then
        ssh "$host" "sudo -u civoria -H sh -c 'umask 077; cat > /opt/civoria/civoria-cli/$f'" < "$f"
    fi
done

ssh "$host" bash -s <<'REMOTO'
set -euo pipefail
sudo -u civoria -H sh -c 'cd /opt/civoria/civoria-cli && python3 civ.py estado' | head -1
codex=""
if sudo grep -q '^CIVORIA_AGENT=codex' /opt/civoria/civoria-cli/.env; then
    codex=1  # Codex no se instala desde aquí: su sesión hay que iniciarla a mano
    sudo -u civoria -H sh -c 'PATH=/opt/civoria/.local/bin:$PATH command -v codex' >/dev/null ||
        echo "Aviso: CIVORIA_AGENT=codex, pero el usuario civoria no tiene Codex. Instálalo para él e inicia sesión: sudo -u civoria -H codex login --device-auth" >&2
fi
if [ -n "$codex" ] || sudo test -s /etc/default/civoria-bot.env; then
    sudo systemctl enable -q civoria-bot
    sudo systemctl restart civoria-bot
    sleep 3
    echo "Bot: $(systemctl is-active civoria-bot)"
else
    echo "Bot sin arrancar: falta /etc/default/civoria-bot.env con CLAUDE_CODE_OAUTH_TOKEN (ver README)"
fi
REMOTO
