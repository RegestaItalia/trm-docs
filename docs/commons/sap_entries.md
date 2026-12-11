---
title: Declare SAP object and table prerequisites
description: Record SAP repository objects and table entries that a TRM package requires and validate them before installation.
---

# SAP Entries

The `sap_entries.json` file (formerly the `sapEntries` property in the manifest) is used to declare necessary SAP system entries that must exist to avoid runtime or syntax errors.

These entries typically reference dependencies on **standard SAP objects**, which lack versioning and therefore cannot be tracked like custom TRM packages.

## Why SAP Entries are needed

Standard SAP objects (e.g., function modules, function groups) cannot be versioned or bundled directly in a TRM package. To ensure a TRM package works correctly when it relies on SAP-delivered functionality, you must declare such dependencies explicitly using `sap_entries.json`.

---

## Example scenario

Suppose you're publishing a package that uses the standard function module `CONVERSION_EXIT_ALPHA_INPUT`, which belongs to the function group `ALFA`.

To indicate this dependency, you can define the `sap_entries.json` file as follows:

```json
{
  "TADIR": {
    "PGMID": "R3TR",
    "OBJECT": "FUGR",
    "OBJ_NAME": "ALFA"
  }
}
```

or even more precisely:

```json
{
  "TFDIR": {
    "FUNCNAME": "CONVERSION_EXIT_ALPHA_INPUT",
    "PNAME": "SAPLALFA"
  }
}
```

Before installing a TRM package, the system will verify whether the SAP entries declared in `sap_entries.json` exist in the target system. If any are missing, the installation may be aborted to prevent unstable or broken behavior.

### RAP types from newer releases

When a package that uses RAP is published on a newer release (for example SAP_BASIS 816), the automatic dependency detection records these RAP types:

```json
{
  "TADIR": [
    { "PGMID": "R3TR", "OBJECT": "DRTY", "OBJ_NAME": "ABP_BEHV_AUTH" },
    { "PGMID": "R3TR", "OBJECT": "DRTY", "OBJ_NAME": "ABP_BEHV_OP_CTRL" }
  ]
}
```

Older releases (for example SAP_BASIS 758) don't have them: there, the same values are typed by the interface `IF_ABAP_BEHV`. So when one of these two entries is missing but the target system has `IF_ABAP_BEHV`, the check counts it as found and shows its status as `OK (IF_ABAP_BEHV)`. Without `IF_ABAP_BEHV`, or for any other `DRTY` object (such as a CDS simple type), a missing entry still blocks the installation.

> ⚠️ **Note**: This verification can be skipped by the user, but doing so **may result in inconsistencies or runtime errors**.

> For best results, always declare critical SAP dependencies explicitly in `sap_entries.json`.
