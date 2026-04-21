# Customer Data Requirements

## Minimum POC Package

- 300-1000 OK images per product/station.
- 20-30 NG images if available.
- Existing hardware information: camera, lens, lighting, trigger, station.
- `metadata.csv` with required manifest fields.
- Human reviewer who can label `OK / NG / uncertain / capture_error`.

## Required Manifest Fields

```text
image_id,path,label_status,product,line,station,batch,capture_time,source,review_status
```

## Directory Layout

```text
data/raw/customer_x/
  line_01/
    station_01/
      product_a/
        ok/
        ng/
        unknown/
        metadata.csv
```

## Review Outputs

The POC generates a review queue containing:

- original image path
- ROI crop path
- bbox or mask
- anomaly score
- YOLO confidence
- risk score
- review status
- review result

