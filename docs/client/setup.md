---
title: Set up a TRM client
description: Choose between TRM GUI and the TRM command-line client, and configure connections to SAP systems for ABAP package publishing, installation, and maintenance.
---

# Client setup

A **TRM client** runs on your computer and acts as the bridge between you, the registry and **TRM server**. There are two:

- [**TRM GUI**](gui.md): the desktop app for Windows and macOS. Recommended for interactive use.
- **trm-client**: the command-line client (CLI), for Windows, macOS and Linux. Recommended for automation, such as [CI/CD pipelines](../commons/github_actions.md).

TRM GUI is built on trm-client, so both run the same commands and ask the same questions.

To use TRM GUI, [install it from its page](gui.md#install). To use the command line, install trm-client as described below. The connection types on this page apply to both.

<!-- START OF SETUP.MD -->
## Install via npm

After installing [Node.js and npm](https://nodejs.org/en/download), install [trm-client](https://www.npmjs.com/package/trm-client) from npm:

```bash
npm install -g trm-client
```

## Connect to SAP via REST

REST is available immediately after installing the client; no additional step is required. The SAP system must have both [trm-server and trm-rest installed](../server/setup.md).

When prompted for the connection, select REST and enter the SAP system address and HTTP port.

To find the required URL, run transaction `/ATRM/REST` in the SAP system.

<p align="center">
    <img src="../assets/client/rest_tcode.png" alt="/ATRM/REST">
</p>

<details>
  <summary>Get system address via SICF</summary><br>
If you do not know the address or port:

1. Open transaction `SICF` in the SAP system.
2. Navigate to `default_host` > `sap` > `ztrmserver`.
3. Right-click `ztrmserver` and select **Test Service**.
4. Use the address and port from the URL that opens in your browser.

<p align="center">
    <img src="../assets/client/sicf.png" alt="SICF">
</p>
</details>

### Long-running requests and the ICM timeout

Every TRM call over REST is an HTTP request that passes through the ICM of the SAP system, and the ICM ends a request whose processing takes longer than the processing timeout of its HTTP/HTTPS port: option `PROCTIMEOUT` of profile parameter `icm/server_port_<n>`, or `TIMEOUT` when `PROCTIMEOUT` isn't set. The default depends on the release and on the profile, and is often 60 seconds.

Some TRM operations can run longer than that on a large package or a slow system: releasing (exporting) a transport, importing, running post activities. When the ICM ends such a request, the TRM client gets an ICM timeout error, while the operation may still go on in the SAP system. RFC connections don't go through the ICM and have no such limit.

To check and raise the limit:

1. Open transaction `SMICM`, then **Goto** > **Services**: column **Proc. Timeout** shows the processing timeout of each port.
2. For the port TRM connects to (the one shown by transaction `/ATRM/REST`), raise `PROCTIMEOUT` in the instance profile (`RZ10`), for example `icm/server_port_0 = PROT=HTTPS,PORT=44300,TIMEOUT=60,PROCTIMEOUT=600`, keeping the port's other options as they are, then restart the ICM. A change made in `SMICM` (**Service** > **Change**) only lasts until the next restart.
3. If the client reaches the system through SAP Web Dispatcher, a reverse proxy or a load balancer, raise its request timeout too: the shortest timeout on the way applies.

## Connect to SAP via BTP

SAP BTP is the preferred connection method, especially in CI/CD environments, because traffic reaches the SAP system through SAP's secure connectivity channels.

To connect to an SAP system through a destination exposed by SAP BTP, install the prerequisites for [trm-plugin-btp-dest](https://github.com/RegestaItalia/trm-plugin-btp-dest), then run:

```bash
npm install -g trm-plugin-btp-dest
```

BTP should now be available as an option when trying to connect to a system.

See [Connect through SAP BTP](btp_destination.md) for the one-time BTP setup and for connecting without prompts, for example from [GitHub Actions](../commons/github_actions.md).

## Connect to SAP via RFC

### Using open-rfc

> ⚠️ **Note**: The `open-rfc` connection is experimental. You can try it, but it is not recommended for production use.

To connect to an SAP system through [open-rfc](https://github.com/marianfoo/open-rfc) run:

```bash
npm install -g trm-plugin-open-rfc-dest
```

OpenRFC should now be available as an option when trying to connect to a system.

### Using SAP RFC SDK

> ⚠️ **Note**: The `node-rfc` library is deprecated. It still works, but RFC connection support is moving to `open-rfc`.

To connect to an SAP system through RFC, install the prerequisites for [node-rfc](https://github.com/SAP-archive/node-rfc), then run:

```bash
npm install -g node-rfc
```

RFC should now be available as an option when trying to connect to a system.
<!-- END OF SETUP.MD -->
