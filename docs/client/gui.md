---
title: TRM GUI, the desktop app for TRM
description: Install TRM GUI on Windows or macOS and use it to publish, install, update, compare, and uninstall SAP ABAP packages without the command line.
---

# TRM GUI

**TRM GUI** is the desktop app for TRM, for Windows and macOS. It is the easiest way to work with TRM interactively.

It is built on [trm-client](setup.md), the command-line client: it runs the same commands and asks the same questions. The guides and examples in this documentation show the command line, but they apply to TRM GUI too.

<p align="center">
  <img src="../assets/client/gui_dashboard.png" alt="TRM GUI dashboard: the packages installed on the connected SAP system, with their version, SAP package and transport">
</p>

## What you can do

- See the packages installed on the connected system, with available updates and [dirty packages](../commons/install.md#local-changes)
- Install, update, publish, and uninstall packages, with guided prompts and live progress
- Import and export packages as local [`.trm` files](../commons/artifact.md)
- Browse a registry: README, license, versions, dependencies, manifest, and contents of each package
- Compare the packages installed on different systems, or two releases of a package (on the public registry, comparing releases requires a Pro plan)
- Manage system aliases, registries, and distribution tags
- Read the logs of the actions you ran

For CI/CD pipelines, or on Linux, use the [command-line client](setup.md).

## Install

Download the installer for your computer from [trmregistry.com/trm-gui](https://trmregistry.com/trm-gui). TRM GUI includes everything it needs to run: you don't have to install Node.js or `trm-client`.

> ⚠️ **Note**: The installers are not signed, so Windows and macOS show a warning the first time.

### Windows

1. Run the `.exe` file.
2. If Microsoft Defender SmartScreen shows a warning, select **More info** > **Run anyway**.

### macOS

1. Open the `.dmg` file and drag **TRM GUI** to **Applications**.
2. On the first install only, remove the quarantine attribute, because macOS blocks unsigned applications downloaded from the internet:

    ```bash
    xattr -dr com.apple.quarantine "/Applications/TRM GUI.app"
    ```

3. Open **TRM GUI** from **Applications**.

### Updates

TRM GUI checks for a new version when it starts, and can download and open its installer. On macOS, drag **TRM GUI** to **Applications** again and replace the existing one.

## Connect to SAP

The SAP system must have [trm-server installed](../server/setup.md), and trm-rest too for REST connections.

To save a connection, open **System Aliases** and select **Create**. Then select the alias and **Connect**.

- **REST** is available immediately.
- **SAP BTP** and **RFC** each need an additional npm package, installed globally with [Node.js and npm](https://nodejs.org/en/download). The packages are the same ones the command-line client uses: see [Connect to SAP via BTP](setup.md#connect-to-sap-via-btp) and [Connect to SAP via RFC](setup.md#connect-to-sap-via-rfc).

If a connection type doesn't appear after you install its package, set **Settings** > **Global modules path** to the path returned by this command, then restart TRM GUI:

```bash
npm root -g
```

## Use it together with the command line

On the same computer and user, TRM GUI and the command-line client share their system aliases and registries: an alias created in one is available in the other.
