---
title: Example - ABAP CI/CD with GitHub Actions
description: Build a GitHub Actions workflow that publishes versioned ABAP packages through TRM with secure automated authentication.
---

# ABAP GitHub Actions CI/CD

In the previous examples, I typed every command and answered every question myself. That's fine for a few releases, but the steps are always the same, so let's hand them over to a pipeline.

In this example, creating a release on GitHub will:

1. Publish a new version of `@trmsamples/doc-demo` from the development system.
2. Install that version on a test system.

> I'm using GitHub Actions, but TRM runs in any CI/CD tool. All the options are described in [GitHub Actions](../commons/github_actions.md).

## Before we start

The pipeline runs on a computer hosted by GitHub, so it needs a way to reach SAP and the registry.

### Connecting to SAP

My systems can't be reached from the internet, but they are connected to SAP BTP with the Cloud Connector. I'll use the `trm-plugin-btp-dest` plugin, which reaches them through a BTP destination.

I've already completed the [one-time setup](../client/btp_destination.md#one-time-setup) and created two destinations: `SAP_DEV` for the development system and `SAP_TEST` for the test system.

> No SAP BTP? You can use a REST connection on a runner inside your network instead. See [Reaching the SAP system](../commons/github_actions.md#reaching-the-sap-system).

The pipeline logs in to BTP with a technical user. In the GitHub repository, under **Settings > Secrets and variables > Actions**, I'll save its credentials as `BTP_EMAIL` and `BTP_PASSWORD`.

### Connecting to the registry

There's no registry token to save: with [trusted publishing](../registry/public/authentication.md#github-actions-trusted-publishing), the registry recognizes the GitHub user who started the pipeline.

I only have to link my GitHub account once: in the [registry settings](https://trmregistry.com/settings), I'll press **Link GitHub**.

> Whoever creates the GitHub release needs a linked account that is allowed to publish the package.

## Writing the workflow

My repository contains three files:

```text
.github/workflows/release.yml
CHANGELOG.md
README.md
```

Where's the ABAP code? **TRM publishes what's in the SAP system, not what's in the repository**. You can keep the code there too, for example with abapGit, but the pipeline doesn't need it.

This is `release.yml`:

```yaml
name: Release

on:
  release:
    types: [published]

permissions:
  contents: read
  id-token: write # lets TRM log in to the registry

jobs:
  publish:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - uses: actions/setup-node@v4
        with:
          node-version: 22

      - name: Install TRM
        run: npm install -g trm-client trm-plugin-btp-dest

      - name: Publish
        env:
          TRM_CONNECTION_TYPE: BTP
          TRM_CONNECTION_ARGS: >-
            {"cfRegion": "eu10", "btpDestination": "SAP_DEV", "forwardRfcDest": "NONE",
            "btpEmail": ${{ toJSON(secrets.BTP_EMAIL) }},
            "btpPassword": ${{ toJSON(secrets.BTP_PASSWORD) }}}
        run: |
          trm publish @trmsamples/doc-demo "${GITHUB_REF_NAME#v}" \
            --no-prompts \
            --sap-package ZTRM_DOCS_SAMPLE \
            --readme README.md \
            --changelog CHANGELOG.md

  install:
    needs: publish
    runs-on: ubuntu-latest
    steps:
      - uses: actions/setup-node@v4
        with:
          node-version: 22

      - name: Install TRM
        run: npm install -g trm-client trm-plugin-btp-dest

      - name: Install on the test system
        env:
          TRM_CONNECTION_TYPE: BTP
          TRM_CONNECTION_ARGS: >-
            {"cfRegion": "eu10", "btpDestination": "SAP_TEST", "forwardRfcDest": "NONE",
            "btpEmail": ${{ toJSON(secrets.BTP_EMAIL) }},
            "btpPassword": ${{ toJSON(secrets.BTP_PASSWORD) }}}
        run: |
          trm install @trmsamples/doc-demo "${GITHUB_REF_NAME#v}" \
            --no-prompts
```

The two commands are the same ones we've used so far. Here's what's new:

- `"${GITHUB_REF_NAME#v}"` is the tag of the GitHub release without the initial `v`: the tag `v1.1.0` becomes version `1.1.0`.
- `--no-prompts` tells TRM not to ask anything. If a required value is missing, the command stops with an error instead of waiting for an answer.
- `TRM_CONNECTION_TYPE` and `TRM_CONNECTION_ARGS` replace the questions about the connection.
- `needs: publish` makes the install wait for the publish. If the publish fails, nothing is installed.

What about the description, license and the other manifest values? TRM takes them from the [previous release](../commons/publish.md#what-trm-reuses-from-the-previous-release), and it still detects the dependencies on its own.

> If your package was never published before, also add `--public` or `--private` to the publish command.

## Creating a release

Let's try it out. In the development system, I've added a new method to `ZCL_TRM_DOCS_SAMPLE` and released its transport, just like in the [first example](1_publish_and_install.md#coding).

> The pipeline can't do this for you: if an object is still locked in an open transport, the publish stops.

It's a new feature, so the next version is `1.1.0`. I'll describe it in `CHANGELOG.md`, push the change, and create a GitHub release with the tag `v1.1.0`.

As soon as I press **Publish release**, the workflow starts. I can follow it in the **Actions** tab, where the log of each job shows the same output we'd get in the terminal, without the questions.

Once the publish is done, the install job starts on the test system. Just like in a manual install, TRM checks the requirements and installs any missing dependency. Without prompts, it keeps the original names of the SAP packages on the first install, and the names already in use on an update.

When both jobs are green, version `1.1.0` is installed on the test system and available on the [registry](https://trmregistry.com/package/@trmsamples/doc-demo), with the readme and the changelog taken from the repository.

From now on, a new version is just a GitHub release away! 🎉

## What about production?

I've stopped at the test system on purpose. The pipeline takes care of the repetitive steps, but going live should still be **your decision**.

Once the tests are done, move the landscape transport created by the install to quality and production, as you would with any other transport. See [Move an installed package through the landscape](../commons/package_across_landscape.md).

> 💡 Tip: To install exactly the same dependency versions every time, commit a lockfile and use `trm clean-install` in the pipeline. See [Install with a lockfile](3_install_with_a_lockfile.md).
