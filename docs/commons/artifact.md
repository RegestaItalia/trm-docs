---
title: The .trm ABAP package artifact format
description: Understand the portable .trm artifact, including its manifest, transport index, and workbench, customizing, translation, and deletion transports.
---

# TRM Artifact

A **TRM artifact** is a file with the `.trm` extension. It is an archive that packages **transports** along with a **manifest** file describing the TRM package.

## Structure

A TRM artifact contains only these files:

```
├── dist
│   ├── TRMK100001
│   ├── TRMK100002
├── manifest.json
├── sap_entries.json
├── transport_index.json
├── LICENSE
├── NOTICE
```

- `dist/`: one file per transport, named after the transport request. Each one is an archive with the transport's cofile (`K…`), data file (`R…`) and its object list.
- `manifest.json`: the package [manifest](manifest.md).
- `sap_entries.json`: the [SAP entries](sap_entries.md) the package needs. Present only when there are any.
- `transport_index.json`: the transports in the artifact, with their type and description.
- `LICENSE`: the [license text](#license-and-notice). Optional.
- `NOTICE`: attribution notices and licenses of third-party code. Optional.

The artifact doesn't contain ABAP source code: objects are delivered only through the transports.

## LICENSE and NOTICE

The `license` field of the [manifest](manifest.md#license) only names the license, for example `MIT`.
Many licenses, MIT included, also require their full text and copyright line to accompany every copy.
Ship them in these two files when you publish, in particular when you redistribute someone else's project:

- `LICENSE` holds the original license text. Copy it from the original project without changing it,
  copyright line included.
- `NOTICE` holds anything else that must travel with the package, for example the `NOTICE` file of an
  Apache-2.0 project or the licenses of third-party code included in the package.

Both must be plain text (UTF-8), up to 1 MB each. The names are fixed: the public registry rejects an
artifact with other files. It shows the texts in the **License** tab of the package page. For a release
without its own text, the tab shows the one of the closest earlier release with the same license.

TRM doesn't import these files into the SAP system. See [License files](publish.md#license-files) to add them.

# Transport Types

For the transports TRM creates on your systems when you publish, install, update or uninstall,
see [Transports](transports.md).

Each transport in a TRM artifact is categorized by type, guiding its publish and install behavior. TRM-relevant transports also include two ZTRM comment objects that specify the package name and version from the manifest.

## DEVC

- **Description**: Contains R3TR objects of type `DEVC` (ABAP package definitions).
- **Usage**: Typically *not* imported by TRM, as ABAP packages are usually generated dynamically. However, users may choose to install original DEVC objects from a TRM package if needed.

## TADIR

- **Description**: Contains all objects from the package and its subpackages, *excluding* DEVC objects.
- **Role**: It includes the package manifest.
- **Purpose**: Workbench objects.

## LANG

- **Description**: Includes translation objects.
- **Purpose**: Ensures multilingual support by providing translated content.

## CUST

- **Description**: Contains customizing data.
- **Purpose**: Used to transport table data.

If you want to publish a TRM package with customizing transports, make sure to read the [customizing guidelines](customizing_guidelines.md) first.

# Manifest and SAP Entries

Read more about [manifest](manifest.md) and [SAP Entries](sap_entries.md).
