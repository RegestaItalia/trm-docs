---
title: Example - work with TRM packages offline
description: Export, transfer, and install portable .trm ABAP package artifacts when the target SAP environment cannot reach a registry.
---

# Working with TRM offline

So far, every package went through a registry. That's not always possible: the customer's network may block it, or you may want to hand over a release without publishing it.

In these cases, you can move the package as a file. A `.trm` file contains everything TRM needs to install a release: its manifest and its transports.

> If you're curious about what's inside, see [the `.trm` artifact](../commons/artifact.md).

In this example, I'll deliver `@trmsamples/doc-demo` to a system without using the registry during the install.

## Packing a release

Let's go back to the development system. Instead of `trm publish`, I'll run `trm pack`, which generates the release in the same way but writes it to a local file:

```bash
trm pack @trmsamples/doc-demo 1.0.3 doc-demo.trm
```

> Just like a publish, remember to release the transports that lock the package and its objects first!

<div style="display:flex; justify-content:center;">
  <img src="/assets/examples/5_1_working_with_trm_offline.png" alt="Packing a release" style="max-width:100%; height:auto; border-radius:8px;">
</div>

The questions are almost the same as in a publish. TRM doesn't ask for the visibility, readme and changelog, because they only make sense on a registry.

Some messages still mention a publish, because the process is the same. But the file `doc-demo.trm` is now in my current folder, and nothing was uploaded.

> 💡 Tip: If you leave the file name out, TRM names the file after the package.

## Getting the dependencies

`@trmsamples/doc-demo` depends on `@trmsamples/doc-utility`. A `.trm` file contains only its own package, **not its dependencies**, so I need a file for the utility package too.

`@trmsamples/doc-utility` is already published, so I don't have to pack it. From a computer that can reach the registry, I'll open [its page](https://trmregistry.com/package/@trmsamples/doc-utility) and download version `1.0.1`:

<div style="display:flex; justify-content:center;">
  <img src="/assets/examples/5_2_working_with_trm_offline.png" alt="Downloading a release from the registry" style="max-width:100%; height:auto; border-radius:8px;">
</div>

I'll save it as `doc-utility.trm`, next to `doc-demo.trm`.

Why not pack this one as well? Because TRM remembers where a release comes from:

| File | Recorded on the target system as |
| --- | --- |
| Downloaded from the registry | A package of that registry, as if it was installed with `trm install` |
| Created with `trm pack` | A `local` package |

`@trmsamples/doc-demo` declares a dependency on the `@trmsamples/doc-utility` of the **public registry**. A packed copy would be a `local` package, and wouldn't satisfy it.

> 💡 Tip: To find out which files you need, look at the dependencies on the registry page of the package, or run `trm view <package name>` on a system where it's installed. Remember that dependencies can have their own dependencies!

## Importing the files

I've transferred both files to a computer that can connect to the target system, where neither package is installed.

The order matters: **dependencies go first**. If I started from `doc-demo.trm`, TRM would find out that `@trmsamples/doc-utility` is missing and look for it in the registry, which can't be reached from here.

So let's import the utility package:

```bash
trm import doc-utility.trm
```

<div style="display:flex; justify-content:center;">
  <img src="/assets/examples/5_3_working_with_trm_offline.png" alt="Importing the dependency" style="max-width:100%; height:auto; border-radius:8px;">
</div>

From here on, it's a normal install: TRM runs the same checks, asks how to name the SAP packages, and creates a landscape transport.

Now it's the turn of `@trmsamples/doc-demo`:

```bash
trm import doc-demo.trm
```

<div style="display:flex; justify-content:center;">
  <img src="/assets/examples/5_4_working_with_trm_offline.png" alt="Importing the package" style="max-width:100%; height:auto; border-radius:8px;">
</div>

The dependency is already installed in a compatible version, so TRM doesn't need the registry and continues with the import.

Let's check the result. Packages created with `trm pack` are hidden by default, so I'll add the `--locals` option:

```bash
trm list --locals
```

<div style="display:flex; justify-content:center;">
  <img src="/assets/examples/5_5_working_with_trm_offline.png" alt="List command with local packages" style="max-width:100%; height:auto; border-radius:8px;">
</div>

Both packages are installed, grouped by registry: `@trmsamples/doc-utility` is under `public`, even though we never connected to it, while `@trmsamples/doc-demo` is under `local`.

## Before you choose a local file

Packing is handy for a one-off delivery, but a `local` package has some limits:

- It can't be a dependency of a package you publish.
- It can't be removed with `trm uninstall`, which [needs the registry](../commons/uninstall.md).
- There is no `latest` version to update to: for every new release, you have to transfer and import a new file.

If the package can be published, even as private, it's better to publish it and transfer the file downloaded from the registry.

Until now, we ran every command by hand. Let's see how a pipeline can do it for us!

➡️ Next: [ABAP GitHub Actions CI/CD](6_abap_github_actions_ci_cd.md)
