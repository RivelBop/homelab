# Self-Hosting Fluxer via Tailscale

## Overview

In this guide, you will be using [rexctl](https://docs.fluxer.com/operator/rexctl/), [tailscale](https://hub.docker.com/r/tailscale/tailscale), [caddy](https://hub.docker.com/_/caddy), and [socat](https://hub.docker.com/r/alpine/socat/) to self-host your own Discord-alternative, [Fluxer](https://fluxer.com/), on your Linux server with access via your [Tailnet](https://tailscale.com/docs/concepts/tailnet).

## 1. Pre-Requisites

According to the [Fluxer Docs](https://docs.fluxer.com/operator/), you will need a 64-bit Linux machine with at least 4 GB of memory, with `7881/tcp` and `7882/udp` as free ports for [livekit](https://hub.docker.com/r/livekit/livekit-server). You do not need to [install Docker](https://docs.docker.com/engine/install/), rexctl will do it for you.

Make sure you have [created a Tailnet on Tailscale](https://tailscale.com/docs/how-to/quickstart#create-a-tailnet) and enabled [HTTPS Certificates](https://tailscale.com/docs/how-to/set-up-https-certificates).

It is recommended that you rename your Tailnet in [Network > DNS](https://console.tailscale.com/admin/dns) under `Tailnet DNS name` to create an easy-to-remember domain to access your Tailscale services.

It is also recommended that you [create a tag](https://tailscale.com/docs/features/tags) for your Fluxer server to control access to it for users in your Tailnet; you can call this tag `fluxer-server` or anything you like. You can provide members of your Tailnet [access](https://tailscale.com/docs/features/access-control) to ports `tcp:443`, `tcp:7881`, and `udp:7882`.

## 2. Installation

Before installing rexctl and setting up your Fluxer server, create a directory to store the server in:

```bash
mkdir <DIRECTORY> && cd <DIRECTORY>
```

Replace `<DIRECTORY>` with the path to the new directory that you want to create (ex: `~/fluxer`).

To [install rexctl and create your Fluxer server](https://docs.fluxer.com/operator/#install), run the following command in your terminal:

```bash
curl -fsSL https://fluxer.dev/install.sh | sh -s -- install --behind-proxy --bind 127.0.0.1:<PORT>
```

Replace `<PORT>` with an available, unused port on your machine (ex: `8080`). Avoid using ports `80`, `443`, `7881`, and `7882`.

Once you run the command, answer the questions with these responses (ignore the "can't find address" warning):

```text
What address will people use to open your instance?
> https://<TAILSCALE_HOSTNAME>.<TAILNET>.ts.net

Where do you want to keep uploaded files?
> <UPLOAD_LOCATION>

Where do you want to create your admin account?
> Here in the terminal

Add a systemd service that starts Fluxer with this machine? Docker already starts Fluxer again after a restart. The service also starts its services in order and stops them cleanly.
> Yes

Set up the service that starts Fluxer with this machine?
> Yes

Will people sign in with an email address or a username?
> <SIGN_IN_TYPE>

...

Who can create an account?
> <ACCOUNT_CREATION>
```

* `<TAILSCALE_HOSTNAME>`: The `hostname` for your Fluxer service on Tailnet. Choose `fluxer` as a recommended default.
* `<TAILNET>`: Insert your Tailscale Tailnet. If you renamed your Tailnet, put it here.
* `<UPLOAD_LOCATION>`: Your choice. For the recommended, basic, local storage option, choose `In Fluxer's bundled object store`.
* `<SIGN_IN_TYPE>`: Your choice. To avoid storing emails, it is recommended to choose `Username`.
* `<ACCOUNT_CREATION>`: Choose either `Anyone, after you approve them` or `Anyone` since your Fluxer instance is restricted to members of your Tailnet anyway.

## 3. Linking Fluxer to Your Tailnet

Shutdown the Fluxer server:

```bash
~/.local/bin/rexctl down
```

Add a Tailscale Caddy Sidecar to `custom.compose.yml`:

```yaml
services:
  tailscale:
    image: tailscale/tailscale:latest
    container_name: tailscale-<SERVICE_NAME>
    hostname: <TAILSCALE_HOSTNAME>
    environment:
      - TS_AUTHKEY=<TS_AUTHKEY>
      - TS_STATE_DIR=/var/lib/tailscale
      - TS_USERSPACE=false
      - TS_ENABLE_HEALTH_CHECK=true
      - TS_LOCAL_ADDR_PORT=127.0.0.1:41234
      - TS_ACCEPT_DNS=false
      - TS_AUTH_ONCE=true
    networks:
      - fluxer
    volumes:
      - ./config:/config
      - ./ts/state:/var/lib/tailscale
      - ./tailscale/tmp:/tmp
    devices:
      - /dev/net/tun:/dev/net/tun
    cap_add:
      - net_admin
    healthcheck:
      test: ["CMD", "wget", "--spider", "-q", "http://127.0.0.1:41234/healthz"]
      interval: 1m
      timeout: 10s
      retries: 3
      start_period: 10s
    restart: always

  tailscale-caddy:
    image: caddy:latest
    network_mode: service:tailscale
    container_name: tailscale-caddy-<SERVICE_NAME>
    environment:
      - PUID=1000
      - PGID=1000
      - TZ=<TZ>
    volumes:
      - ./Caddyfile:/etc/caddy/Caddyfile
      - ./site:/srv
      - ./caddy_data:/data
      - ./caddy_config:/config
      - ./tailscale/tmp:/var/run/tailscale
    depends_on:
      tailscale:
        condition: service_healthy
    healthcheck:
      test: ["CMD", "wget", "-q", "-O", "/dev/null", "http://127.0.0.1:2019/config/"]
      interval: 1m
      timeout: 10s
      retries: 3
      start_period: 30s
    restart: always
```

Create a `Caddyfile` (keep the port `8080` below, even if you set a different port):

```text
<TAILSCALE_HOSTNAME>.<TAILNET>.ts.net {
    reverse_proxy http://edge:8080
}
```

* `<SERVICE_NAME>`: The name for your Fluxer service (ex: `fluxer`, `fluxer-server`).
* `<TAILSCALE_HOSTNAME>`: Reuse the same hostname from your rexctl setup.
* `<TS_AUTHKEY>`: [Generate an authentication key](https://tailscale.com/docs/features/access-control/auth-keys) to add your server to your Tailnet; if you created a tag for your server, you should attach it to your authentication key. You should also set the expiration to 1 day and make it pre-approved.
* `<TZ>`: Insert your [time zone](https://en.wikipedia.org/wiki/List_of_tz_database_time_zones) (ex: `America/New_York`).

Start the Fluxer server:

```bash
~/.local/bin/rexctl start
```

Once the Fluxer server is up, wait a few seconds for Caddy to fetch the Tailscale TLS certificate, and open your instance on a Tailnet device:

```text
https://<TAILSCALE_HOSTNAME>.<TAILNET>.ts.net
```

## 4. Linking Livekit to Your Tailnet

Shutdown the Fluxer server:

```bash
~/.local/bin/rexctl down
```

You should change the Tailnet IP of your Fluxer server to something more memorable. Head over to your [Tailscale Console](https://console.tailscale.com/), find your Fluxer server in your Tailnet, hover over it and select `...`, select `Edit machine IPv4...`, and set an IP address `100.x.y.z`.

Configure Livekit to advertise your Fluxer server's Tailnet IP:

```bash
~/.local/bin/rexctl config set voice.public_ip <TAILNET_IP>
```

Replace `<TAILNET_IP>` with your Fluxer server's Tailnet IP (`100.x.y.z`).

Add socat to the bottom of `custom.compose.yml`:

```yaml
services:
  # ... existing tailscale and tailscale-caddy services ...

  tailscale-livekit-tcp:
    image: alpine/socat:latest
    network_mode: service:tailscale
    container_name: tailscale-livekit-tcp-<SERVICE_NAME>
    command: "TCP-LISTEN:7881,fork,reuseaddr TCP:livekit:7881"
    depends_on:
      tailscale:
        condition: service_healthy
    restart: always

  tailscale-livekit-udp:
    image: alpine/socat:latest
    network_mode: service:tailscale
    container_name: tailscale-livekit-udp-<SERVICE_NAME>
    command: "-T 60 UDP-LISTEN:7882,fork,reuseaddr UDP:livekit:7882"
    depends_on:
      tailscale:
        condition: service_healthy
    restart: always
```

Replace `<SERVICE_NAME>` with your previously defined one.

Here is a complete sample `custom.compose.yml` you can reference:

```yaml
services:
  tailscale:
    image: tailscale/tailscale:latest
    container_name: tailscale-fluxer
    hostname: fluxer
    environment:
      - TS_AUTHKEY=tskey-auth-key
      - TS_STATE_DIR=/var/lib/tailscale
      - TS_USERSPACE=false
      - TS_ENABLE_HEALTH_CHECK=true
      - TS_LOCAL_ADDR_PORT=127.0.0.1:41234
      - TS_ACCEPT_DNS=false
      - TS_AUTH_ONCE=true
    networks:
      - fluxer
    volumes:
      - ./config:/config
      - ./ts/state:/var/lib/tailscale
      - ./tailscale/tmp:/tmp
    devices:
      - /dev/net/tun:/dev/net/tun
    cap_add:
      - net_admin
    healthcheck:
      test: ["CMD", "wget", "--spider", "-q", "http://127.0.0.1:41234/healthz"]
      interval: 1m
      timeout: 10s
      retries: 3
      start_period: 10s
    restart: always

  tailscale-caddy:
    image: caddy:latest
    network_mode: service:tailscale
    container_name: tailscale-caddy-fluxer
    environment:
      - PUID=1000
      - PGID=1000
      - TZ=America/New_York
    volumes:
      - ./Caddyfile:/etc/caddy/Caddyfile
      - ./site:/srv
      - ./caddy_data:/data
      - ./caddy_config:/config
      - ./tailscale/tmp:/var/run/tailscale
    depends_on:
      tailscale:
        condition: service_healthy
    healthcheck:
      test: ["CMD", "wget", "-q", "-O", "/dev/null", "http://127.0.0.1:2019/config/"]
      interval: 1m
      timeout: 10s
      retries: 3
      start_period: 30s
    restart: always

  tailscale-livekit-tcp:
    image: alpine/socat:latest
    network_mode: service:tailscale
    container_name: tailscale-livekit-tcp-fluxer
    command: "TCP-LISTEN:7881,fork,reuseaddr TCP:livekit:7881"
    depends_on:
      tailscale:
        condition: service_healthy
    restart: always

  tailscale-livekit-udp:
    image: alpine/socat:latest
    network_mode: service:tailscale
    container_name: tailscale-livekit-udp-fluxer
    command: "-T 60 UDP-LISTEN:7882,fork,reuseaddr UDP:livekit:7882"
    depends_on:
      tailscale:
        condition: service_healthy
    restart: always
```

Start the Fluxer server:

```bash
~/.local/bin/rexctl start
```

## 5. Test Your Fluxer Server

Your server should now be fully configured; to make sure it is working as intended, call the following command:

```bash
~/.local/bin/rexctl doctor
```

The result should be something like this:

```text
Using <FLUXER_SERVER_DIRECTORY> (the current folder).
✓ Docker <DOCKER_VERSION> is running.
✓ This machine has <MEMORY> GB of memory.
✓ <FLUXER_SERVER_DIRECTORY>, the instance folder, has <FREE_SPACE> GB of free disk space.
✓ fluxer uses 7881, 7882 and <PORT>.
✓ <TAILSCALE_HOSTNAME>.<TAILNET>.ts.net points to <TAILNET_IP>.
✓ rexctl keeps all of your instance's settings.
✓ Fluxer's files are all in place.
✓ Your instance's address is https://<TAILSCALE_HOSTNAME>.<TAILNET>.ts.net everywhere.
✓ Browser notifications are set up.
✓ Fluxer is running.
✓ Every Fluxer service runs the version on this machine.
✓ Fluxer answers on this machine.
✓ Apps are told to connect to <TAILSCALE_HOSTNAME>.<TAILNET>.ts.net.
✓ The web app loads.
✓ The media proxy can write its temporary files.
✓ Fluxer can sign in to its database.
✓ The database password works with this release.
✓ Voice calls use <TAILNET_IP>, which accepts voice connections on port 7881.
✓ Every voice server has its own API key.
✓ Every active voice server is up.
```

If all is good above, you can test your Fluxer instance by having members of your Tailnet:

* Create an account
* Send a Friend Request
* Send a Direct Message
* Send an Attachment
* Call a Friend Directly (speak and screen-share)
* Create a Group Chat
* Send a Message to a Group Chat
* Call a Group Chat (speak and screen-share)
* Create a Server
* Invite Friends to the Server
* Send a Message to the Server
* Call the Server (speak and screen-share)

If something does not work, check out the following sources for help:

* [General Help](https://docs.fluxer.com/operator/running/#when-something-is-wrong)
* [Voice Server Help](https://docs.fluxer.com/operator/voice-servers/#troubleshooting)
* [Errors](https://docs.fluxer.com/http-api/errors/)

## Misc

### Mobile Push Notifications

To enable push notifications via Fluxer's Push Relay (uses official Apple and Google mobile app notifications), head to `https://<TAILSCALE_HOSTNAME>.<TAILNET>.ts.net/admin`. In the admin panel, go to `CONFIGURATION > Push notifications > Push Relay`, select the `Accept the push relay supplemental privacy notice` checkbox, and finally press the `Save Push Relay Settings` button. Your mobile devices should now receive notifications from Fluxer (if you allowed the notification permission on the mobile device).

### GIF Integration

To enable GIF integration via [Klipy](https://partner.klipy.com/), head to `https://<TAILSCALE_HOSTNAME>.<TAILNET>.ts.net/admin`. In the admin panel, go to `CONFIGURATION > Runtime integrations > GIF provider`. Paste your `KLIPY API key`, scroll down, and select `Save runtime integrations`. Refresh your Fluxer client, it should now display a GIF button.

## Sources

[Fluxer Server Installation](https://docs.fluxer.com/operator/)

[Tailscale Caddy Sidecar](https://github.com/tailscale-dev/ScaleTail/tree/main/services/caddy)

[Fluxer Voice Servers](https://docs.fluxer.com/operator/voice-servers/)

[socat Example](https://github.com/alpine-docker/multi-arch-docker-images/blob/master/socat/README.md#example-2)