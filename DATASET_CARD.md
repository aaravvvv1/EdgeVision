# MOT17 training subset

Use the [official MOTChallenge listing and license](https://motchallenge.net/data/MOT17/) and [benchmark paper, Appendix C, Tables 8–9](https://arxiv.org/pdf/2010.07548). Credit P. Dendorfer et al., *MOTChallenge: A Benchmark for Single-Camera Multiple Target Tracking*, IJCV 129, 2021 and the source contributors credited in the listing, including Ess et al. for 05. [CC BY-NC-SA 3.0](https://creativecommons.org/licenses/by-nc-sa/3.0/) requires attribution, noncommercial use and share-alike terms on distributed adaptations. Keep imagery, labels, adapted examples and generated results local. No identity inference. Review dataset and Ultralytics terms before any distribution.

The official [ZIP](https://motchallenge.net/data/MOT17.zip) is 5,860,214,001 bytes. Range requests read the index and selected members only. The retained subset is 65,990,831 bytes, 384 source JPEGs, six seqinfo files and six sequence GT files. CRC checked on acquisition. SHA-256 per member and exact block IDs are in ignored data/splits/mot.json. Its digest is locked in [the protocol](EXPERIMENT_PROTOCOL.md). One FRCNN-named copy per source. Public detector outputs are unused. No hidden benchmark data.

| Source | Split | View | FPS | Context IDs | GT | Small / medium / large | Visibility below 0.5 | Ignore boxes |
| --- | --- | --- | ---: | --- | ---: | --- | ---: | ---: |
| 02 | Validation | static | 30 | 1,151,301,451 | 1799 | 121 / 1259 / 419 | 1093 | 810 |
| 10 | Validation | moving | 30 | 1,164,328,491 | 1208 | 20 / 838 / 350 | 342 | 165 |
| 04 | Held | static | 30 | 1,263,526,788 | 2672 | 18 / 1443 / 1211 | 1065 | 270 |
| 05 | Held | moving | 14 | 1,210,419,628 | 429 | 21 / 191 / 217 | 130 | 31 |
| 09 | Held | static | 30 | 1,132,263,394 | 557 | 0 / 30 / 527 | 233 | 381 |
| 11 | Held | moving | 30 | 1,226,451,676 | 687 | 0 / 178 / 509 | 277 | 54 |

Each context ID precedes 15 consecutive evaluation-eligible frames. At each quarter start reset motion and prime with that context. Source 05 is 640 × 480. Others are 1920 × 1080. The 120-frame validation pool contains 3,007 pedestrian instances. Only 32 distinct validation frames were used for the two-bundle selection. The pilot reuses four. The held-out matrix uses all 240 distinct held frames with 4,345 evaluable instances. Additional probes reuse data and do not increase the independent sample. Object counts are frame instances, not unique people. Visibility is the annotation fraction, including truncation effects. Areas below 1,024 pixels are small and those at least 9,216 are large. See [matching rules](EVALUATION_METHODS.md).

The six sets of brief windows do not represent the complete benchmark. Occlusions, unsupported classes and strong scene differences limit transfer. Splitting sources removes exact sequence reuse. Pretraining overlap with public footage cannot be excluded.
