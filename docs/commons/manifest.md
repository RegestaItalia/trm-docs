---
title: TRM ABAP package manifest reference
description: Reference for manifest.json fields that define a TRM package, its semantic version, dependencies, requirements, transports, and metadata.
---

# Manifest

The **manifest** is a JSON document that contains metadata about a TRM package. It is created during publishing and is included in the `.trm` artifact under the name `manifest.json`.

Manifest values are used by registries to **index, verify, and resolve** packages.

---

## Manifest Structure

Below are the properties defined in `manifest.json`:

### `name`
- **Description**: Full name (including scope) of the package.

### `version`
- **Description**: [SemVer](https://semver.org/) compliant version string.

### `private`
- **Description**: Boolean flag indicating package visibility.
- **Usage**: Private packages are typically accessible only to specific registry users.

### `registry`
- **Description**: URL of the package registry.
- **Default**: [public](https://trmregistry.com/registry/) if left blank.

### `distFolder`
- **Description**: Name of the distribution folder in the `.trm` artifact (typically `dist`).

### `backwardsCompatible`
- **Description**: Reserved indicator for future use.

### `description`
- **Description**: Short description of the package.

### `git`
- **Description**: URL of the package's source repository.

### `website`
- **Description**: Link to the project or documentation website.

### `license`
- **Description**: License identifier (must be [OSI approved](https://opensource.org/licenses/)).
- **More info**: This is only the name of the license. To ship its text, see [LICENSE and NOTICE](artifact.md#license-and-notice).

### `authors`
- **Description**: List of authors.
- **Format**: Array of objects with the following fields:
  - `name`: Author's full name.
  - `email`: Contact email.

### `keywords`
- **Description**: Array of keywords to improve searchability.

### `dependencies`
- **Description**: List of required TRM packages.
- **Format**: Array of objects with the following fields:
  - `name`: Name of the dependency package.
  - `version`: Valid SemVer version or range.
  - `registry`: Registry endpoint (optional; a blank value indicates the [public registry](https://trmregistry.com/registry/)).

### `engines`
- **Description**: SAP system requirements checked before installation: software component releases and support packages, product versions, implemented SAP Notes and table conditions.
- **Example**: `"engines": { "components": { "SAP_BASIS": { "release": ">=750" } } }`
- **More info**: See the [engines guide](engines.md).

### `postActivities`
- **Description**: List of activities to run automatically after installation.
- **More info**: See the [post-activities section](post_activities.md).

### `namespace`
- **Description**: SAP namespace in use by the TRM package.
- **Structure**:
  - `ns`: Namespace.
  - `replicense`: Namespace repair key.
  - `texts`: Array of objects with the following fields:
    - `description`: Namespace description.
    - `owner`: Namespace owner.
    - `language`: Texts language.

### `prefix`
- **Description**: Whether the ABAP packages follow the abapGit **PREFIX** folder logic: the name of every subpackage starts with the name of its parent package (`ZACME_TOOLS` → `ZACME_TOOLS_UI`).
- **Values**: `true` when the folder logic in `.abapgit.xml` is `PREFIX`, `false` when it is another one (`FULL`, `MIXED`). The property is missing when the package isn't linked to an abapGit repository, or when its ABAP packages don't follow the declared prefix.
- **Usage**: Set by TRM during publishing, it can't be edited. When it is `true`, `trm install` can [rename the whole hierarchy from the root package](install.md#prefix-packages).

### `preferTemporary`
- **Description**: Whether the package is better installed in temporary (`$`) ABAP packages, for example a developer tool that isn't meant to be transported.
- **Values**: `true` or `false`. A missing property is the same as `false`.
- **Usage**: TRM doesn't ask for it: add it when you [review the manifest](publish.md#reviewing-the-manifest) during publishing. When it is `true`, `trm install` [proposes temporary packages](install.md#packages-that-prefer-to-be-temporary).

---

## Manifest in Transport Requests

TRM embeds the `manifest.json` content inside transport request documentation (viewable in transaction `SE01`).

For SAP transport documentation, the JSON is transformed into an **XML** format, making it visible directly within the transport logs after package installation. Technical properties, such as `distFolder`, `prefix` and `preferTemporary`, are only in `manifest.json`.
