# Preserved Boiler & Chimney Reference Models

These 4 assets (`DEMO-PAN-BLR-WT`, `DEMO-GUJ-BLR-FT`, `DEMO-PAR-STK-120`, `DEMO-DIG-STK-030`)
retain their `configVersion: 3` (`physical-v3`) models and `physical-v2` layers as reference fixtures
for future Boiler and Chimney authoring templates in Visualize Twin Studio.

- `DEMO-PAN-BLR-WT` (insp 4) & `DEMO-GUJ-BLR-FT` (insp 12): carry **model-less `.vtwin`** (`model: null`) packages delivering Studio zone statistics (`statistics_state='current'`) and Studio galleries (`gallery_state='current'`).
- `DEMO-PAR-STK-120` (insp 8): exercises `statistics_state='legacy'` and `gallery_state='legacy'` backward compatibility.
- `DEMO-DIG-STK-030` (insp 16): exercises `statistics_state='off'` and `gallery_state='off'`.
