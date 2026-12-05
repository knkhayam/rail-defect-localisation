# Pipeline

Six stages on one Peartree–Derby corridor. The live site implements the first two; later stages will add graph topology, a simple decision twin, ultrasonic peak picking, and rail-image model adaptation.

| Stage | Status | Question |
| --- | --- | --- |
| 1 GPS → chainage | Live | Where on the track is this GPS point? |
| 2 Fuse GPS, image, signal | Live | Do position, picture, and sensor sample refer to the same place? |
| 3 Track topology graph | Planned | Which network edge contains that place? |
| 4 Defect decision twin | Planned | Given the located defect, what should happen next? |
| 5 Ultrasonic peak detection | Planned | Where in a raw trace is the defect? |
| 6 Fine-tune rail surface model | Planned | Can a pretrained vision model adapt to rail images? |