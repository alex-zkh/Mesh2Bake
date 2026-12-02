# Mesh2Bake

Blender add-on by **Alexzkh** for managing Low/High meshes and preparing Marmoset Toolbag 5 bake projects.

## Install

1. Download `mesh2bake.py`.
2. In Blender, open Preferences → Add-ons → Install from Disk and select the file.
3. Enable Mesh2Bake. Open the 3D View sidebar with **N**, then choose **Mesh2Bake**.

## Features

- Show Low, High, both groups, or all meshes. Supports low/high and LP/HP naming, choosing the more common system.
- Isolate a matching pair or meshes in the selected mesh's collection.
- Build Finish collections by part: `Finish / Part / Part_Low, Part_High`. Meshes are moved, with a backup saved before the operation.
- Export parts for Marmoset Toolbag 5 and set up a bake scene.
- Update all parts or the selected part in an existing export. Enable Auto-Reload in Toolbag to see mesh changes.
- View or change the export folder using Project Path.

## Workflow

Save your .blend → check Low/High names and Low UVs → Build Finish → Export for Marmoset → review cage and output maps → bake.

For mesh corrections: edit in Blender → Update Marmoset or Update Selected Part → return to Toolbag with Auto-Reload enabled. Review Offset and Skew maps after UV changes.

Before each Finish build, the add-on refreshes one `ProjectName_before_Finish.blend` backup. A failed backup prevents meshes from being moved.

## Requirements

The add-on declares Blender 3.6+ compatibility. Tested workflow: Blender 5.3 and Marmoset Toolbag 5.03. Other versions have not been fully verified.

## Troubleshooting

- **UV outside the UDIM grid:** check the active UV map and island positions.
- **A UV face crosses a UDIM boundary:** place each face within one tile.
- **Low mesh has no UV faces:** check the UV map and mesh faces.
- **Save this blend file first:** save the working project.
- **Missing High meshes / Missing Low meshes:** check the part's matching mesh groups.
- **No manifest.json:** choose the Mesh2Bake export folder through Project Path.
- **Part list changed:** restore part names or make a new export.
- **Backup failed:** check free disk space and folder permissions.

## Feedback

Please include your Blender/Toolbag versions, reproduction steps, and the full error message when reporting an issue. Remove personal paths and private project data from screenshots or logs.

Version: **2.1.3**.
