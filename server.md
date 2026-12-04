# Linux Server Setup

The following is my secure Debian Linux server setup. Feel free to follow this setup if you want to get your own homelab server up and running.

In order to complete this guide, you will need the following prerequisites:

* Unused Machine (will run 24/7; should not be used for anything besides your homelab)
* USB Stick (at least 8GB, preferably 16GB or larger)
* Internet Access

## 1. Installing Debian

[Debian](https://www.debian.org/) is a Linux distro that is known for its stability and server-grade reliability. It is not as "cutting-edge" as other distros like [Fedora](https://fedoraproject.org/), [Arch](https://archlinux.org/), etc (don't worry, it still gets all those pesky security patches). As such, it is a perfect pick for a machine that needs to run 24/7.

**NOTE:** There are some other well-known server distros, like [Ubuntu Server](https://ubuntu.com/download/server), but let's be honest, do you really wanna deal with all the nonsense from Canonical? Debian is community-based and has a beautiful, clean slate for you to run your server on. And plus, Ubuntu is based off Debian anyway.

Click [here](https://cdimage.debian.org/debian-cd/current/amd64/iso-cd/debian-13.8.0-amd64-netinst.iso) to install the **Debian 13.8.0 ISO for 64-bit devices**. If you are looking for Debian ARM or the ISO provided here is out-of-date, you can also visit the [Debian website](https://www.debian.org/).

Once you install the ISO, you will need to plug in a USB stick to flash the installer ISO into. This process will clear any data stored in your USB stick, so be sure to save any important information you may have on there. I recommend installing a software like [Balena Etcher](https://etcher.balena.io/) to flash the stick. Install it, open it, select `Flash from file` and choose the ISO you downloaded from the file selector, select `Select target` and set your target to your USB stick, and finally select `Flash!`. Once the process is complete, you are free to close the software and take out your USB stick.

Before you actually install Debian on your server machine, make sure to **backup any important data** you may have on it. Thoroughly check the files and directories on your system, if you miss something and don't back it up, **IT WILL BE LOST FOREVER**. Files like game saves, important documents (banking, bills, etc), passwords, browser data (history, bookmarks, etc), SSH keys, and more can be lost.

With your USB stick flashed and your system files backed up, you are now ready to install Debian!

Shutdown your server machine, plug the flashed USB stick into it, turn it on, and while it is booting up, mash your BIOS key until you reach your BIOS menu. Your BIOS key is specific to your motherboard, but here are some common keys: `DEL`, `F2`, `ESC`, `ENTER`. If none of these worked for you, try hitting the other function keys (`F1`, `F3`, `F4`, etc) or search up your motherboard's BIOS key online.

Once you are in your BIOS menu:

1. Make sure `Secure Boot` is enabled.
2. Head over to your `Boot Order` settings and set the USB stick as the first thing that should boot.
3. Select `Save and Exit`.

You should now boot into the Debian installer!

When going through the installer, here are the settings that I would recommend:

* Set your network name to something you can recognize on your router's admin panel, on Tailscale, etc. Ex: `debian-server`.
* Set your domain name to `home.arpa`; this doesn't really matter since this is a home server.
* Do not set a root password, this will just be your user password.
* Enable LUKS disk encryption; in the rare case that your server is stolen, the thief cannot extract any data from your drives, BUT if you forget your encryption password, you will also be unable to access your data.
* For you server environment, select:
  - Headless (no Debian Desktop Environment)
  - SSH Server
  - System Utilities

Once you go through the Debian installer, you should be rebooted into your Debian server environment (or the LUKS encryption screen, type in your encryption password). Type in your username and password and you are in! Feel free to take out your USB stick as it is no longer necessary!

On your server, you should update all packages on the system by calling the commands:

```bash
sudo apt update
sudo apt upgrade
sudo apt autoremove
```

After updating, reboot your system by calling `sudo reboot`.

## 2. Accessing Your Server With SSH

Before properly configuring your server, you should open your router's admin panel in your browser (using addresses `192.168.1.1` or `192.168.0.1`), head over to your `DHCP` settings, and provide your server with a static lease, which is used to assign a fixed IP address to your server (ex: `192.168.1.10`). This will make it more convenient for you to remotely access your server via SSH and open your self-hosted web services on your local network. Make sure to restart your server by running `sudo reboot` and ensure your static lease is working by calling `ip a` and checking if `YOUR_STATIC_IP/24` (ex: `192.168.1.10/24`) is present.

You can now remotely access your server via SSH using the static IP address you provided to it. If possible, I recommend taking another desktop machine, opening your terminal, and accessing the server by calling `ssh USERNAME@SERVER_IP_ADDRESS` (ex: `ssh server@192.168.1.10`). You should be asked for the user's password, type it in and you should now be let into your server. By using SSH on your other machine, you can open this guide on the same machine, allowing you to copy and paste upcoming commands and any public SSH keys you will be using to access the server. If you want to exit SSH, simply call the `exit` command.

## 3. Securing Your Server

Currently your server is quite insecure:

* You are only relying on your router's firewall to protect your server from outside connections.
* Connecting to your server via SSH only requires the user's password.
* There is no system to ban hosts that cause multiple authentication errors.

Let's solve these issues.

### UFW (Uncomplicated Firewall)

To avoid relying on your router's firewall for protection alone, you will use a firewall running on your server as an extra layer of protection. To do this, we will use a simple firewall CLI (command-line interface) called [UFW](https://wiki.ubuntu.com/UFW).

To install UFW, run the following commands on your server:

```bash
sudo apt update
sudo apt install -y ufw
```

With UFW installed, let's set some secure default settings (these should already be set up by default, but it is better to be safe than sorry):

```bash
# Deny what's coming into your server from the outside
sudo ufw default deny incoming

# Allow what's coming out of your server
sudo ufw default allow outgoing
```

Before enabling the firewall, let's allow incoming traffic through the SSH ports:

```bash
# Temporarily allow default ssh port; this will be removed after configuring ssh
sudo ufw allow 22/tcp

# Allow a custom ssh port which will be configured later
sudo ufw allow 2200/tcp
sudo ufw limit 2200/tcp
```

Now enable the firewall:

```bash
sudo ufw enable
```