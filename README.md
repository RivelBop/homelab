# homelab

This repo features parts of my homelab stack:

* [Docker](https://www.docker.com/) containers that I put together, each with a [Tailscale](https://tailscale.com/) sidecar from [ScaleTail](https://github.com/tailscale-dev/ScaleTail).

* [Custom server scripts](scripts/) that I wrote.

* [My Linux server setup](server.md).

Feel free to use or learn from anything you find here.

## Docker Containers

This repo features the following Docker containers:

* [Cloud Storage](docker/cloud-storage/): Links multiple cloud storage accounts into one pool of storage using [rclone](https://github.com/rclone/rclone). Provides independent and private access to that storage pool to any user on your Tailnet via [SFTPGo](https://github.com/drakkan/sftpgo).

* [Fluxer](docker/fluxer/): Self-host and provide access to a [Fluxer server](https://fluxer.com/) to users on your Tailnet.

* [VPN](docker/vpn/): Utilizes [gluetun](https://github.com/passteque/gluetun) to provide an exit node that routes internet traffic from users on your Tailnet through your chosen VPN provider.

## Scripts

Currently only one script is available, the [scheduler](scripts/scheduler/), which takes in a schedule of terminal commands for it to call, parses it, and executes them in the given time frames.