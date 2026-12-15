---
title: Run ABAP post-install activities with TRM
description: Define repeatable ABAP activities that TRM executes after package installation for setup, cache refresh, roles, and other follow-up work.
---

# Post Activities

When a TRM package is published, the publisher can define a set of **post-install activities** to be automatically executed after the package is installed.

These post activities run ABAP code directly on the **target system** (the system where the package is installed) and are useful for tasks such as:

- Client-dependent customizing
- Cache clearing or refreshing

To avoid redundant executions, each post activity typically includes a **pre-check**.

> ⚠️ **Post activities do not support rollback or uninstall.** They are intended
> for actions that run after installation and should not generate persistent
> objects or other content that would need to be removed if the package is rolled
> back or uninstalled. Keep them safe to repeat and limited to operations that do
> not require a compensating cleanup action.

They are defined in the `manifest.json` file and each entry in `postActivities` includes:
- `name`: The name of the ABAP class implementing the post activity
- `parameters`: A list of key-value (name and value) pairs passed to the class. A value can be the
  [`&LANDSCAPE_TRANSPORT&` placeholder](#the-landscape_transport-placeholder)

Example:

```json
"postActivities": [
  {
    "name": "ZCL_MY_CUSTOM_TRM_PA",
    "parameters": [
      {
        "name": "ARG",
        "value": "SOME VALUE"
      }
    ]
  }
]
```

Post activities run in manifest order, in the client and with the user of the TRM connection. The same
class can be listed more than once, with different parameters.

Parameter names are not case-sensitive. Every mandatory parameter of the class needs a value:

- `trm publish` asks again for the missing ones, or fails when it runs without prompts.
- `trm install` skips a post activity with a missing mandatory parameter and reports it as failed.

A failed post activity doesn't fail or roll back the install: the package stays installed, the next
post activities still run, and the install summary lists the failed ones so you can complete them by hand.

---

## The `&LANDSCAPE_TRANSPORT&` placeholder { #the-landscape_transport-placeholder }

Post activities run only on the system where `trm install` runs, not on the systems that import the
[landscape transport](install.md#moving-the-package-through-the-landscape). To carry what a post
activity changes to those systems, pass it the number of the landscape transport, so that it can record
the change there. The number isn't known when you publish: use `&LANDSCAPE_TRANSPORT&` as the parameter
value, and TRM replaces it during the install.

```json
"postActivities": [
  {
    "name": "/ATRM/CL_PA_PUBLISH_OV4_GROUP",
    "parameters": [
      {
        "name": "SERVICE_GROUP",
        "value": "ZMY_SERVICE_GROUP"
      },
      {
        "name": "TRANSPORT",
        "value": "&LANDSCAPE_TRANSPORT&"
      }
    ]
  }
]
```

- The placeholder must be the **whole value**, in upper case. It isn't replaced inside a longer text.
- It works with any parameter of any post activity, [custom ones](#custom-post-activities) included.
  There are no other placeholders.
- TRM releases the landscape transport after the post activities, so they can still add entries to it.

Some installs create [no landscape transport](package_across_landscape.md#when-no-transport-is-generated),
for example those into temporary (`$`) packages. In that case:

| Parameter with the placeholder | What TRM does |
|--------------------------------|---------------|
| Optional                       | Runs the post activity without that parameter |
| Mandatory                      | Skips the post activity with a warning |

---

## Standard Post Activities

`trm-server` ships these post activities, ready to use. The list reflects `trm-server 8.2.0`.

| Class | What it does |
|-------|--------------|
| [`/ATRM/CL_PA_ACTIVATE_SICF_NODE`](#activate-sicf-node) | Activates a SICF node |
| [`/ATRM/CL_PA_ASSIGN_OV2_ALIAS`](#assign-a-system-alias-to-an-odata-v2-service) | Assigns a system alias to an OData V2 service |
| [`/ATRM/CL_PA_PUBLISH_OV4_GROUP`](#publish-an-odata-v4-service-group) | Publishes an OData V4 service group |
| [`/ATRM/CL_PA_FIORI_CACHE_CLEAN`](#clean-the-fiori-caches) | Cleans the Fiori caches |
| [`/ATRM/CL_PA_SAP_ALL_REGEN`](#regenerate-sap_all) | Regenerates the `SAP_ALL` profile |

The two OData post activities were added in `trm-server 8.2.0`. If your package uses them, require that
version in the manifest with the [`trm` engine](engines.md): `"trm": { "trm-server": ">=8.2.0" }`.

### Activate SICF Node

The `/ATRM/CL_PA_ACTIVATE_SICF_NODE` post activity activates a SICF service node
if it is not already active. The activation isn't recorded in a transport: it applies only to the system
of the install.

#### Expected Parameters

| Parameter  | Required | Description |
|------------|----------|-------------|
| `URL`      | **Yes**  | Path of the node below its host, starting with `/sap/`, for example `/sap/bc/ui5_ui5/sap/zmy_app`. It must not include the host |
| `HOSTNAME` | **Yes**  | Virtual host of the node, usually `DEFAULT_HOST` |

---

### Assign a system alias to an OData V2 service

The `/ATRM/CL_PA_ASSIGN_OV2_ALIAS` post activity assigns a registered OData V2 service to a Gateway
system alias, as **Add System Alias** does in `/IWFND/MAINT_SERVICE`. The service can't be called without one.

#### Expected Parameters

| Parameter      | Required | Description |
|----------------|----------|-------------|
| `SERVICE_ID`   | **Yes**  | Technical service name with its version, as shown in `/IWFND/MAINT_SERVICE`, for example `ZMY_SERVICE_0001` |
| `SYSTEM_ALIAS` | No       | Gateway system alias. Default: the alias of the client flagged **Local SAP GW**, or `LOCAL` when several are flagged |
| `TRANSPORT`    | No       | Request that records the assignment for the next systems: use [`&LANDSCAPE_TRANSPORT&`](#the-landscape_transport-placeholder) |

- A service that already has a system alias keeps it: the existing assignment is only recorded in
  `TRANSPORT`, when passed.
- The service must already be registered in the Gateway. The registration is a repository object, so
  ship it in the package.
- The assignment is client-dependent customizing.
- The activity fails, and tells you to make the assignment in `/IWFND/MAINT_SERVICE`, when the service
  isn't registered, the client allows no customizing changes, or the SAP release has no API for it.

---

### Publish an OData V4 service group

The `/ATRM/CL_PA_PUBLISH_OV4_GROUP` post activity publishes an OData V4 service group on a Gateway system
alias, as `/IWFND/V4_ADMIN` does. The services of the group can't be called until it is published.

#### Expected Parameters

| Parameter       | Required | Description |
|-----------------|----------|-------------|
| `SERVICE_GROUP` | **Yes**  | OData V4 service group, usually the name of the service binding |
| `SYSTEM_ALIAS`  | No       | Gateway system alias. Default: the alias of the client flagged **Local SAP GW**, or `LOCAL` when several are flagged |
| `TRANSPORT`     | No       | Request that records the publication for the next systems: use [`&LANDSCAPE_TRANSPORT&`](#the-landscape_transport-placeholder) |

- A group that is already published isn't published again: the existing publication is only recorded in
  `TRANSPORT`, when passed.
- The service group is a repository object: ship it in the package.
- The publication is client-dependent customizing.
- The activity fails, and tells you to publish the group in `/IWFND/V4_ADMIN`, when the client allows no
  customizing changes or the SAP release has no API for it.

---

### Clean the Fiori caches

The `/ATRM/CL_PA_FIORI_CACHE_CLEAN` post activity deletes the UI2 cache in all clients, invalidates the
client caches, recalculates the UI5 application index, and cleans the OData metadata caches. Use it when
the package includes a UI5 application (BSP) or an OData service, so that users get the new version.

The system needs the UI2, UI5 and Gateway components: without them, the activity fails at the first
missing step.

#### Expected Parameters

| Parameter        | Required | Description |
|------------------|----------|-------------|
| `UI5_REPOSITORY` | No       | UI5 repository (BSP application) whose application index is recalculated. When empty, the whole index is recalculated, which can take long |

---

### Regenerate SAP_ALL

The `/ATRM/CL_PA_SAP_ALL_REGEN` post activity regenerates the `SAP_ALL` profile, so that it contains the
authorization objects installed with the package. It works only in the client of the TRM connection and
doesn't require any parameters.

---

## Custom Post Activities

You can define **custom post activities** in your TRM package. It's the publisher's responsibility to:

- Include the ABAP class definition within the package, or
- Declare it as a dependency in the manifest.

> ⚠️ TRM does not validate the content of custom post activities - end users must ensure they are safe.

### Requirements for a Custom Post Activity Class

- A constant flag `TRM_PA` must be defined in the public section:

```abap
CONSTANTS trm_pa TYPE flag VALUE 'X' ##NO_TEXT.
```

- A static method `EXECUTE` is required. If it includes `EXPORTING messages TYPE /atrm/symsg_tab`, those messages will be shown to the user after execution. The type must be exactly `/ATRM/SYMSG_TAB`: messages of another type, such as `SYMSG_TAB`, are lost.

- Every manifest parameter is an `IMPORTING` parameter with the same name and an elementary type.
  Structures, tables and references are rejected. Use type `TRKORR` for a parameter that receives
  [`&LANDSCAPE_TRANSPORT&`](#the-landscape_transport-placeholder), and make it `OPTIONAL` if the post
  activity can also run without a landscape transport.

- To report a failure, raise a class-based exception, such as `/ATRM/CX_EXCEPTION`. A message of type
  `E` alone doesn't make the post activity fail.

- The class runs in an RFC session, without SAP GUI: popups, screens and lists end in a dump.

- An optional static method `PRE` can check whether the post activity needs to
  run. It must return `execute TYPE flag`; TRM calls `EXECUTE` only when this is
  set to `'X'`. If `PRE` is not defined, the post activity runs by default. The
  method can accept the same manifest parameters as `EXECUTE` and can optionally
  return messages.

```abap
CLASS-METHODS pre
  IMPORTING
    !arg      TYPE string OPTIONAL
  EXPORTING
    !execute  TYPE flag
    !messages TYPE /atrm/symsg_tab.
```

### Sample Implementation

```abap
CLASS zcl_my_custom_trm_pa DEFINITION
  PUBLIC
  FINAL
  CREATE PUBLIC.

  PUBLIC SECTION.

    CONSTANTS trm_pa TYPE flag VALUE 'X' ##NO_TEXT.

    CLASS-METHODS execute
      IMPORTING
        !arg      TYPE string OPTIONAL
      EXPORTING
        !messages TYPE /atrm/symsg_tab.

  PROTECTED SECTION.
  PRIVATE SECTION.
ENDCLASS.

CLASS zcl_my_custom_trm_pa IMPLEMENTATION.

  METHOD execute.
    DATA: lv_message TYPE string,
          ls_message LIKE LINE OF messages.

    lv_message = 'Executed custom post activity!'.
    cl_message_helper=>set_msg_vars_for_clike( lv_message ).
    MOVE-CORRESPONDING sy TO ls_message.
    ls_message-msgty = 'S'.
    APPEND ls_message TO messages.
  ENDMETHOD.

ENDCLASS.
```

---

For reusable actions, consider creating a library of post activities shared across packages.
