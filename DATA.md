# Data sources

| Data | In this package? | Where it comes from |
|---|---|---|
| 23 KEEL benchmark datasets | no (bundled with a pip package) | `pip install --no-deps keel-ds==0.2.5`. `pilot.py` reads them from the installed package. The list is in `datasets.txt`. |
| NHANES 2017 to March 2020 (10 `.xpt` files, 22 MB) | yes, in `nhanes/` | US CDC, public. `https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2017/DataFiles/<NAME>.xpt` for NAME in P_DEMO, P_BMX, P_BPXO, P_DIQ, P_GHB, P_SMQ, P_ALQ, P_PAQ, P_MCQ, P_BPQ. Codebook pages: the same URL with `.htm`. |
| CIC-UNSW-NB15 (`Data.csv` 196 MB, `Label.csv`) | no (size; check the dataset terms) | Canadian Institute for Cybersecurity, https://www.unb.ca/cic/datasets/cic-unsw-nb15.html . Put the two files in `dataset/` next to `pilot.py`. `Label.csv` holds one class code per row; code 0 is benign and any other code is an attack. `CICFlowMeter_out.csv` (raw flows with IPs and timestamps) is not used. |
| TabPFN v2 weights (29 MB) | no | `pilot.py` downloads `tabpfn-v2-classifier.ckpt` into the working folder on first import. |
| TabICLv2 weights | no | Downloaded by the `tabicl` package from Hugging Face on first use (`tabicl-classifier-v2-20260212.ckpt`). |

Licence notes: check the TabPFN and TabICLv2 weight licences before redistributing results that depend on them. NHANES is US government public data. The UNSW data carries the dataset authors' citation requirement.
